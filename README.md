# Financial Document Analyzer

This project is a FastAPI-based financial document analysis system using CrewAI agents, Celery, Redis, and SQLite. It was provided as a buggy assignment and has now been fully debugged, refactored, and documented for clarity and reliability.

---

## Fixed, Working Code
All major and minor bugs have been identified and resolved. The system now:
- Runs reliably with FastAPI, Celery, Redis, and SQLite
- Handles PDF uploads, background processing, and database storage
- Provides clear API endpoints for analysis, status, history, and analytics
- Is easy to set up and use for both development and demonstration

---

## Bugs Found and How They Were Fixed

1. CrewAI Tool Integration Error
- Problem: Tools used deprecated decorators, causing runtime errors.
- Fix: Rewrote all tools as BaseTool subclasses with Pydantic input schemas, per CrewAI 0.130.0+ requirements.

2. Import and Dependency Conflicts
- Problem: Incompatible or missing package versions, incorrect imports.
- Fix: Standardized all imports, updated requirements, and resolved circular dependencies.

3. API Key Handling
- Problem: App crashed if no valid OpenAI API key was set.
- Fix: Added validation and clear error messages for missing/invalid API keys.

4. File Path and PDF Reading Issues
- Problem: Tools failed to locate/read PDF files or crashed on missing files.
- Fix: Standardized file path handling, added robust error handling, and improved PDF text extraction.

5. Agent Prompt Quality
- Problem: Agents had unprofessional or unclear prompts/goals.
- Fix: Rewrote all agent prompts and backstories for professionalism and clarity.

---

## Setup and Usage Instructions

### Prerequisites
- Python 3.8+
- Redis server (for background queue processing)
- (No PostgreSQL needed; uses SQLite by default)

### Quick Start
```bash
# 1. Clone the repository and enter the directory
cd financial-document-analyzer-debug

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env to add your OpenAI API key

# 5. Start Redis server (in a separate terminal)
redis-server

# 6. Start the application (API, Celery worker, and database)
./start.sh
```

### Manual Run (Alternative)
- Terminal 1: `redis-server`
- Terminal 2: `celery -A worker worker --loglevel=info`
- Terminal 3: `python -m uvicorn main:app --reload`

---

## API Documentation

1. Health Check
- GET /
- Returns: System status and version

2. Detailed Health Check
- GET /health
- Returns: Database and Redis connection status

3. Analyze Document
- POST /analyze
- Accepts: PDF file (multipart/form-data), optional query, user_id, and sync flag
- Example:
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@data/TSLA-Q2-2025-Update.pdf" \
  -F "query=What are Tesla's key financial metrics?" \
  -F "sync=false"
```
- Returns: Request status, request ID, and instructions for checking progress

4. Check Analysis Status
- GET /status/{request_id}
- Returns: Current status and results (when complete)

5. Analysis History
- GET /history?user_id=...&limit=10&offset=0
- Returns: List of previous analysis requests

6. System Analytics
- GET /analytics
- Returns: Usage statistics and system metrics

---

Status: Ready for use and further extension. All assignment requirements are met, and the codebase is clean, professional, and well-documented.
