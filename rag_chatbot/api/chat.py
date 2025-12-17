from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.chat_models import ChatRequest, ChatResponse, DocumentIndexRequest
from services.chat_service import chat_service
from services.document_processor import document_processor
from config.database import get_db
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/query", response_model=ChatResponse)
async def chat_query(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """
    Main chat endpoint - process user query and return RAG-enhanced response
    """
    try:
        response = chat_service.generate_response(db, request)
        return response
    except Exception as e:
        logger.error(f"Error processing chat query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index-document")
async def index_document(
    request: DocumentIndexRequest,
    db: Session = Depends(get_db)
):
    """
    Index a document for use in the RAG system
    """
    try:
        if request.content:
            # Content provided directly
            doc_id = document_processor.process_document(
                db=db,
                source=request.source,
                title=request.title or "Untitled Document",
                content=request.content
            )
        else:
            # Load content from source (file path or URL)
            content = document_processor.load_document_from_file(request.source)
            doc_id = document_processor.process_document(
                db=db,
                source=request.source,
                title=request.title or "Untitled Document",
                content=content
            )

        return {
            "message": "Document indexed successfully",
            "document_id": doc_id
        }
    except Exception as e:
        logger.error(f"Error indexing document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index-book-content")
async def index_book_content(
    db: Session = Depends(get_db)
):
    """
    Index all book content from the Docusaurus docs directory
    """
    try:
        indexed_count = document_processor.index_book_content(db)
        return {
            "message": f"Successfully indexed {indexed_count} documents from book content",
            "indexed_count": indexed_count
        }
    except Exception as e:
        logger.error(f"Error indexing book content: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_stats(
    db: Session = Depends(get_db)
):
    """
    Get statistics about the RAG system
    """
    from services.vector_store import vector_store
    from sqlalchemy import func
    from models.db_models import Document, DocumentChunk

    try:
        # Get document count from database
        doc_count = db.query(func.count(Document.id)).scalar()

        # Get chunk count from database
        chunk_count = db.query(func.count(DocumentChunk.id)).scalar()

        # Get embedding count from vector store
        embedding_count = vector_store.get_embedding_count()

        return {
            "documents_count": doc_count,
            "chunks_count": chunk_count,
            "embeddings_count": embedding_count,
            "system_status": "ready"
        }
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))