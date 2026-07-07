from typing import Optional

from pydantic import BaseModel


class SourceFile(BaseModel):
    path: str
    content: str
    language: Optional[str] = None


class FixRequest(BaseModel):
    source_files: Optional[list[SourceFile]] = None
    project_path: Optional[str] = None
    logs: str = ""
    query: str
    persist_directory: Optional[str] = "chroma_db"


class IngestRequest(BaseModel):
    source_files: Optional[list[SourceFile]] = None
    project_path: Optional[str] = None
    logs: str = ""
    persist_directory: Optional[str] = "chroma_db"


class QueryRequest(BaseModel):
    query: str
    persist_directory: Optional[str] = "chroma_db"
