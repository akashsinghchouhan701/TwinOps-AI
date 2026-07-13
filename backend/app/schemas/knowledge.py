import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# --- Knowledge Document (upload/ingestion pipeline itself is Milestone 3 RAG
# work; this is the metadata record CRUD for Milestone 2) ---
class KnowledgeDocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    doc_type: str
    source_path: str


class KnowledgeDocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    uploaded_by: uuid.UUID | None
    title: str
    doc_type: str
    source_path: str
    chroma_collection: str
    chunk_count: int
    ingested_at: datetime | None
    created_at: datetime


# --- Report ---
class ReportCreate(BaseModel):
    simulation_id: uuid.UUID | None = None
    title: str = Field(min_length=1, max_length=255)
    format: str = Field(default="pdf")


class ReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    simulation_id: uuid.UUID | None
    generated_by: uuid.UUID | None
    title: str
    file_path: str | None
    format: str
    created_at: datetime
