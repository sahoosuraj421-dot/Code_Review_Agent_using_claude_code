import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from agent.agent import run_agent, review_code
from agent.tools import list_files, clear_sandbox


class TaskRequest(BaseModel):
    task: str


class RunResponse(BaseModel):
    status: str
    task: str
    execution_result: str | None = None
    final_output: str | None = None
    files: list[str] = Field(default_factory=list)


class ReviewRequest(BaseModel):
    code: str
    instructions: str | None = None


class ReviewResponse(BaseModel):
    review: str


app = FastAPI(
    title="Autonomous Coding Agent API",
    description="FastAPI backend for the autonomous coding agent and code review chatbot.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    clear_sandbox()


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Backend is running."}


@app.post("/api/run-task", response_model=RunResponse)
def run_task(payload: TaskRequest):
    try:
        result = run_agent(payload.task)
        return {
            "status": result["status"],
            "task": payload.task,
            "execution_result": result.get("execution_result"),
            "final_output": result.get("final_output"),
            "files": list_files(),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/review-code", response_model=ReviewResponse)
def review_code_endpoint(payload: ReviewRequest):
    if not payload.code.strip():
        raise HTTPException(status_code=400, detail="Code must not be empty.")

    try:
        review = review_code(
            code=payload.code,
            instructions=payload.instructions or "Review the pasted code and provide actionable feedback, bug fixes, and style improvements."
        )
        return {"review": review}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


frontend_dist = ROOT_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount(
        "/",
        StaticFiles(directory=str(frontend_dist), html=True),
        name="frontend",
    )


@app.get("/{full_path:path}")
def serve_frontend(full_path: str):
    if frontend_dist.exists():
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
    raise HTTPException(status_code=404, detail="Frontend assets not found.")
