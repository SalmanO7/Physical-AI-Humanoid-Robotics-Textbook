from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []
    context_window: Optional[int] = 3  # Number of previous messages to include
    max_tokens: Optional[int] = 500
    temperature: Optional[float] = 0.7


class ChatResponse(BaseModel):
    response: str
    sources: List[str] = []
    tokens_used: int = 0


class Document(BaseModel):
    id: str
    title: str
    content: str
    source: str  # URL or file path
    embedding: Optional[List[float]] = None
    metadata: dict = {}


class DocumentChunk(BaseModel):
    id: str
    document_id: str
    content: str
    embedding: Optional[List[float]] = None
    chunk_index: int


class DocumentIndexRequest(BaseModel):
    source: str  # URL or file path
    title: Optional[str] = None
    content: Optional[str] = None  # If content is provided directly