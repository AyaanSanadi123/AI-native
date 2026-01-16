import sqlite3
import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.services.docker_service import DockerService

app = FastAPI()
docker_service = DockerService()

# Config: reliable path to the database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "problems.db")

# NEW MODEL: We removed 'driver_code' and added 'problem_id'
class ExecutionRequest(BaseModel):
    problem_id: str   # e.g., "two-sum"
    code: str         # The user's solution
    language: str     # "python" or "cpp"

def get_problem_from_db(problem_id: str):
    """Fetches the hidden driver code dictionary from the DB."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT driver_code FROM problems WHERE id=?", (problem_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return json.loads(row[0]) # Returns {'python': '...', 'cpp': '...'}
        return None
    except Exception as e:
        print(f"Database Error: {e}")
        return None

@app.get("/")
def health_check():
    return {"status": "Online", "engine": "Polyglot v2 DB-Integrated"}

@app.post("/execute")
def execute_code(request: ExecutionRequest):
    """
    1. Receives 'two-sum' + User Code.
    2. Fetches hidden Test Code from DB.
    3. Sends both to Docker.
    """
    # Step 1: Get the hidden drivers
    drivers = get_problem_from_db(request.problem_id)
    
    if not drivers:
        raise HTTPException(status_code=404, detail=f"Problem '{request.problem_id}' not found.")
        
    # Step 2: Select the correct language driver
    driver_code = drivers.get(request.language)
    if not driver_code or driver_code == "// DRIVER_MISSING" or driver_code == "# DRIVER_MISSING":
        raise HTTPException(status_code=400, detail=f"Tests for {request.language} are not available yet.")

    # Step 3: Run in Docker
    result = docker_service.run_code(
        user_code=request.code, 
        language=request.language,
        driver_code=driver_code
    )
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)