from fastapi import FastAPI, File, UploadFile, Form, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
import os
import uuid
from typing import Optional
from sqlalchemy.orm import Session

# Database imports
from database import get_db, create_tables
from models import AnalysisRequest, User, DocumentMetadata

# Worker imports
try:
    from worker import analyze_financial_document_task
    QUEUE_AVAILABLE = True
    print("🔄 Queue system available")
except ImportError as e:
    print(f"⚠️  Queue system not available: {e}")
    print("   Running in synchronous mode only")
    QUEUE_AVAILABLE = False

app = FastAPI(
    title="Financial Document Analyzer", 
    description="AI-powered financial document analysis with queue processing and database storage",
    version="2.0.0"
)

# Create tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

def run_crew_analysis(query: str, file_path: str):
    """Legacy synchronous analysis function (kept for backward compatibility)"""
    from crewai import Crew, Process
    from agents import financial_analyst
    from task import analyze_financial_document
    
    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_financial_document],
        process=Process.sequential,
    )
    
    result = financial_crew.kickoff({'query': query})
    return result

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Financial Document Analyzer API is running",
        "version": "2.0.0",
        "features": ["Queue Processing", "Database Storage", "Concurrent Requests"]
    }

@app.get("/health")
async def health_check():
    """Detailed health check with system status"""
    try:
        # Check Redis connection only if queue is available
        if QUEUE_AVAILABLE:
            from worker import celery_app
            redis_status = "connected" if celery_app.control.ping() else "disconnected"
        else:
            redis_status = "not_configured"
    except:
        redis_status = "disconnected"
    
    return {
        "status": "healthy",
        "database": "connected",
        "redis_queue": redis_status,
        "queue_processing": QUEUE_AVAILABLE,
        "timestamp": "2025-09-20T12:00:00Z"
    }

@app.post("/analyze")
async def analyze_financial_document_async(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights"),
    user_id: Optional[str] = Form(default=None),
    sync: bool = Form(default=False),
    db: Session = Depends(get_db)
):
    """
    Analyze financial document with queue processing and database storage
    
    - **file**: PDF file to analyze
    - **query**: Analysis question (optional)
    - **user_id**: User identifier (optional) 
    - **sync**: If True, process synchronously; if False, use queue (default)
    """
    
    request_id = str(uuid.uuid4())
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Save uploaded file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Validate query
        if query == "" or query is None:
            query = "Analyze this financial document for investment insights"
        
        # Store analysis request in database
        analysis_request = AnalysisRequest(
            request_id=request_id,
            user_id=user_id,
            filename=file.filename,
            query=query,
            status="pending"
        )
        db.add(analysis_request)
        db.commit()
        
        if sync:
            # Process synchronously (legacy mode)
            try:
                response = run_crew_analysis(query=query.strip(), file_path=file_path)
                
                # Update database with results
                analysis_request.status = "completed"
                analysis_request.result = str(response)
                db.commit()
                
                return {
                    "status": "success",
                    "request_id": request_id,
                    "query": query,
                    "analysis": str(response),
                    "file_processed": file.filename,
                    "processing_mode": "synchronous"
                }
            except Exception as e:
                analysis_request.status = "failed"
                analysis_request.error_message = str(e)
                db.commit()
                raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
        else:
            # Process asynchronously with Celery (only if available)
            if QUEUE_AVAILABLE:
                task = analyze_financial_document_task.delay(
                    request_id=request_id,
                    file_path=file_path,
                    query=query.strip(),
                    user_id=user_id
                )
                
                return {
                    "status": "accepted",
                    "request_id": request_id,
                    "task_id": task.id,
                    "query": query,
                    "file_processed": file.filename,
                    "processing_mode": "asynchronous",
                    "message": "Analysis started. Use /status/{request_id} to check progress.",
                    "estimated_time": "2-5 minutes"
                }
            else:
                # Fallback to synchronous processing if queue not available
                print("⚠️  Queue not available, falling back to synchronous processing")
                try:
                    response = run_crew_analysis(query=query.strip(), file_path=file_path)
                    
                    # Update database with results
                    analysis_request.status = "completed"
                    analysis_request.result = str(response)
                    db.commit()
                    
                    return {
                        "status": "success",
                        "request_id": request_id,
                        "query": query,
                        "analysis": str(response),
                        "file_processed": file.filename,
                        "processing_mode": "synchronous_fallback",
                        "message": "Processed synchronously (queue not available)"
                    }
                except Exception as e:
                    analysis_request.status = "failed"
                    analysis_request.error_message = str(e)
                    db.commit()
                    raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
        
    except Exception as e:
        # Clean up file if it exists
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.get("/status/{request_id}")
async def get_analysis_status(request_id: str, db: Session = Depends(get_db)):
    """Get the status of an analysis request"""
    
    analysis_request = db.query(AnalysisRequest).filter(
        AnalysisRequest.request_id == request_id
    ).first()
    
    if not analysis_request:
        raise HTTPException(status_code=404, detail="Analysis request not found")
    
    response = {
        "request_id": request_id,
        "status": analysis_request.status,
        "query": analysis_request.query,
        "filename": analysis_request.filename,
        "created_at": analysis_request.created_at.isoformat(),
    }
    
    if analysis_request.status == "completed":
        response.update({
            "result": analysis_request.result,
            "processing_time": analysis_request.processing_time,
            "completed_at": analysis_request.completed_at.isoformat() if analysis_request.completed_at else None
        })
    elif analysis_request.status == "failed":
        response.update({
            "error_message": analysis_request.error_message,
            "processing_time": analysis_request.processing_time
        })
    
    return response

@app.get("/history")
async def get_analysis_history(
    user_id: Optional[str] = None,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """Get analysis history for a user or all requests"""
    
    query = db.query(AnalysisRequest)
    
    if user_id:
        query = query.filter(AnalysisRequest.user_id == user_id)
    
    requests = query.order_by(AnalysisRequest.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "requests": [
            {
                "request_id": req.request_id,
                "filename": req.filename,
                "query": req.query,
                "status": req.status,
                "created_at": req.created_at.isoformat(),
                "processing_time": req.processing_time
            }
            for req in requests
        ],
        "total": query.count(),
        "limit": limit,
        "offset": offset
    }

@app.get("/analytics")
async def get_analytics(db: Session = Depends(get_db)):
    """Get system analytics and usage statistics"""
    
    total_requests = db.query(AnalysisRequest).count()
    completed_requests = db.query(AnalysisRequest).filter(AnalysisRequest.status == "completed").count()
    failed_requests = db.query(AnalysisRequest).filter(AnalysisRequest.status == "failed").count()
    pending_requests = db.query(AnalysisRequest).filter(AnalysisRequest.status.in_(["pending", "processing"])).count()
    
    return {
        "total_requests": total_requests,
        "completed_requests": completed_requests,
        "failed_requests": failed_requests,
        "pending_requests": pending_requests,
        "success_rate": f"{(completed_requests/total_requests*100):.1f}%" if total_requests > 0 else "0%"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)