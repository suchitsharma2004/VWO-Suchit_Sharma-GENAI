"""
Celery configuration for background task processing
"""
import os
from celery import Celery
import time
from datetime import datetime
from sqlalchemy.orm import Session

# Celery configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Create Celery app
celery_app = Celery(
    "financial_analyzer_worker",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["worker"]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_max_tasks_per_child=50,
)

@celery_app.task(bind=True, name="analyze_financial_document_task")
def analyze_financial_document_task(self, request_id: str, file_path: str, query: str, user_id: str = None):
    """
    Background task for financial document analysis
    """
    from database import SessionLocal
    from models import AnalysisRequest, DocumentMetadata
    from crewai import Crew, Process
    from agents import financial_analyst
    from task import analyze_financial_document as analysis_task
    from tools import read_financial_document
    import json
    
    db = SessionLocal()
    start_time = time.time()
    
    try:
        # Update status to processing
        analysis_request = db.query(AnalysisRequest).filter(
            AnalysisRequest.request_id == request_id
        ).first()
        
        if not analysis_request:
            raise Exception(f"Analysis request {request_id} not found")
        
        analysis_request.status = "processing"
        db.commit()
        
        # Update task progress
        self.update_state(state="PROGRESS", meta={"current": 10, "total": 100, "status": "Starting analysis..."})
        
        # Read document metadata
        try:
            pdf_content = read_financial_document._run(path=file_path)
            word_count = len(pdf_content.split())
            
            # Extract basic financial terms
            financial_terms = ['revenue', 'profit', 'loss', 'earnings', 'cash flow', 'balance sheet', 'income statement', 'assets', 'liabilities', 'equity']
            found_terms = [term for term in financial_terms if term.lower() in pdf_content.lower()]
            
            # Store document metadata
            doc_metadata = DocumentMetadata(
                request_id=request_id,
                document_type="financial_report",
                word_count=word_count,
                financial_terms_found=json.dumps(found_terms)
            )
            db.add(doc_metadata)
            db.commit()
            
        except Exception as e:
            print(f"Error processing document metadata: {e}")
        
        self.update_state(state="PROGRESS", meta={"current": 30, "total": 100, "status": "Running AI analysis..."})
        
        # Run CrewAI analysis
        financial_crew = Crew(
            agents=[financial_analyst],
            tasks=[analysis_task],
            process=Process.sequential,
        )
        
        self.update_state(state="PROGRESS", meta={"current": 60, "total": 100, "status": "Processing with AI agents..."})
        
        result = financial_crew.kickoff({'query': query})
        
        self.update_state(state="PROGRESS", meta={"current": 90, "total": 100, "status": "Finalizing results..."})
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Update analysis request with results
        analysis_request.status = "completed"
        analysis_request.result = str(result)
        analysis_request.processing_time = processing_time
        analysis_request.completed_at = datetime.utcnow()
        db.commit()
        
        return {
            "status": "completed",
            "request_id": request_id,
            "result": str(result),
            "processing_time": processing_time
        }
        
    except Exception as e:
        # Update status to failed
        analysis_request = db.query(AnalysisRequest).filter(
            AnalysisRequest.request_id == request_id
        ).first()
        
        if analysis_request:
            analysis_request.status = "failed"
            analysis_request.error_message = str(e)
            analysis_request.processing_time = time.time() - start_time
            db.commit()
        
        # Re-raise the exception for Celery
        raise self.retry(exc=e, countdown=60, max_retries=3)
        
    finally:
        db.close()

if __name__ == "__main__":
    celery_app.start()
