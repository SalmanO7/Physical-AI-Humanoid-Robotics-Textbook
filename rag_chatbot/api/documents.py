from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.chat_models import DocumentIndexRequest
from services.document_processor import document_processor
from config.database import get_db
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/")
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    List all indexed documents
    """
    try:
        from models.db_models import Document
        from sqlalchemy import desc

        documents = db.query(Document)\
            .order_by(desc(Document.created_at))\
            .offset(skip)\
            .limit(limit)\
            .all()

        return {
            "documents": [
                {
                    "id": str(doc.id),
                    "title": doc.title,
                    "source": doc.source,
                    "created_at": doc.created_at,
                    "metadata": doc.metadata
                }
                for doc in documents
            ],
            "total": len(documents)
        }
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{document_id}")
async def get_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    Get details of a specific document
    """
    try:
        from models.db_models import Document

        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        return {
            "id": str(document.id),
            "title": document.title,
            "source": document.source,
            "content_hash": document.content_hash,
            "content_preview": document.content[:500] + "..." if document.content and len(document.content) > 500 else document.content,
            "metadata": document.metadata,
            "created_at": document.created_at,
            "updated_at": document.updated_at
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document {document_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    Delete a document and its associated chunks and embeddings
    """
    try:
        from models.db_models import Document
        from services.vector_store import vector_store

        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        # Delete embeddings from vector store
        vector_store.delete_by_document_id(document_id)

        # Delete from database (cascading should handle chunks)
        db.delete(document)
        db.commit()

        return {
            "message": "Document and its associated data deleted successfully",
            "deleted_document_id": document_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document {document_id}: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index")
async def index_document_endpoint(
    request: DocumentIndexRequest,
    db: Session = Depends(get_db)
):
    """
    Index a new document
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