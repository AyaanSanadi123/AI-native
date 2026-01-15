from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.services.docker_service import DockerService

app = FastAPI()
docker_service = DockerService()

class ExecutionRequest(BaseModel):
    code: str
    language: str
    driver_code: str  # <--- NEW FIELD: The hidden test code

@app.get("/")
def health_check():
    return {"status": "Online", "engine": "Polyglot v2"}

@app.post("/execute")
def execute_code(request: ExecutionRequest):
    """
    Unified endpoint for running C++, Python, or Java.
    """
    if not request.code:
        raise HTTPException(status_code=400, detail="Code cannot be empty")
    
    # We now pass the driver_code to the service
    result = docker_service.run_code(
        user_code=request.code, 
        language=request.language,
        driver_code=request.driver_code
    )
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)