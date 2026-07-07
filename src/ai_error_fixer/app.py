import os
import time
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from dotenv import load_dotenv

from src.ai_error_fixer.code_loader import load_log_content, load_source_files
from src.ai_error_fixer.logging_config import access_logger, app_logger
from src.ai_error_fixer.models import FixRequest, IngestRequest, QueryRequest
from src.ai_error_fixer.workflow import run_ingest_workflow, run_query_workflow

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

HF_EMBEDDING_MODEL = os.getenv(
    "HF_EMBEDDING_MODEL",
    "sentence-transformers/all-mpnet-base-v2"
)

app = FastAPI(title="AI Error Fixing App")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        access_logger.exception("access_error method=%s path=%s", request.method, request.url.path)
        raise

    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
    access_logger.info(
        "method=%s path=%s status=%s duration_ms=%.2f",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


def normalize_directory(path: Optional[str]) -> str:
    return path or "chroma_db"


@app.post("/fix")
def fix_error(request: FixRequest):
    persist_directory = normalize_directory(request.persist_directory)
    app_logger.info("fix_request persist_directory=%s query=%s", persist_directory, request.query[:80])

    if not request.query.strip():
        app_logger.warning("fix_request rejected: empty query")
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    source_files = [file.dict() for file in request.source_files or []]
    if request.project_path:
        source_files.extend(load_source_files(request.project_path))

    if not source_files and not request.logs.strip():
        app_logger.warning("fix_request rejected: missing source files and logs")
        raise HTTPException(
            status_code=400,
            detail="At least one source file, project path, or log entry is required to build the vector store.",
        )

    resolved_logs = load_log_content(request.logs)
    run_ingest_workflow(
        source_files=source_files,
        logs=resolved_logs,
        persist_directory=persist_directory,
    )

    solution = run_query_workflow(request.query, persist_directory=persist_directory)
    app_logger.info("fix_request completed persist_directory=%s", persist_directory)
    return {
        "solution": solution,
        "persist_directory": persist_directory,
    }


@app.post("/ingest")
def ingest_error(request: IngestRequest):
    persist_directory = normalize_directory(request.persist_directory)
    app_logger.info("ingest_request persist_directory=%s", persist_directory)

    source_files = [file.dict() for file in request.source_files or []]
    if request.project_path:
        source_files.extend(load_source_files(request.project_path))

    if not source_files and not request.logs.strip():
        app_logger.warning("ingest_request rejected: missing source files and logs")
        raise HTTPException(
            status_code=400,
            detail="At least one source file, project path, or log entry is required to build the vector store.",
        )

    resolved_logs = load_log_content(request.logs)
    run_ingest_workflow(
        source_files=source_files,
        logs=resolved_logs,
        persist_directory=persist_directory,
    )
    app_logger.info("ingest_request completed persist_directory=%s", persist_directory)
    return {
        "message": "Vector database built successfully.",
        "persist_directory": persist_directory,
    }


@app.post("/query")
def query_error(request: QueryRequest):
    persist_directory = normalize_directory(request.persist_directory)
    app_logger.info("query_request persist_directory=%s query=%s", persist_directory, request.query[:80])

    if not request.query.strip():
        app_logger.warning("query_request rejected: empty query")
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    try:
        solution = run_query_workflow(request.query, persist_directory=persist_directory)
    except FileNotFoundError as exc:
        app_logger.warning("query_request failed: %s", str(exc))
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    app_logger.info("query_request completed persist_directory=%s", persist_directory)
    return {"solution": solution}


@app.get("/")
def root():
    app_logger.info("root endpoint requested")
    return {
        "message": "AI Error Fixing App is running. POST /ingest to build the vector store and POST /query to reuse it for questions."
    }
