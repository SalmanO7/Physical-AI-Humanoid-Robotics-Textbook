from typing import List, Dict, Optional
import hashlib
from pathlib import Path
import re
from config.settings import settings
from models.db_models import Document, DocumentChunk
from services.vector_store import vector_store
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
import logging

logger = logging.getLogger(__name__)


class DocumentProcessor:
    def __init__(self):
        # Initialize embedding model
        self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)

    def chunk_text(self, text: str, chunk_size: int = 512, overlap: int = 50) -> List[str]:
        """
        Split text into overlapping chunks
        """
        sentences = re.split(r'[.!?]+\s+', text)
        chunks = []
        current_chunk = ""

        for sentence in sentences:
            # If adding this sentence would exceed chunk size, start a new chunk
            if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                # Start new chunk with some overlap
                current_chunk = current_chunk[-overlap:] + " " + sentence
            else:
                current_chunk += " " + sentence if current_chunk else sentence

            # If current chunk is getting too large, force split
            if len(current_chunk) > chunk_size:
                chunks.append(current_chunk[:chunk_size].strip())
                current_chunk = current_chunk[chunk_size-overlap:]

        # Add the last chunk if it has content
        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return [chunk for chunk in chunks if len(chunk.strip()) > 10]  # Filter out very short chunks

    def compute_content_hash(self, content: str) -> str:
        """
        Compute SHA-256 hash of content for deduplication
        """
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def process_document(
        self,
        db: Session,
        source: str,
        title: str,
        content: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Process a document: split into chunks, generate embeddings, store in DB and Qdrant
        """
        try:
            # Check if document already exists (based on content hash)
            content_hash = self.compute_content_hash(content)

            existing_doc = db.query(Document).filter(Document.content_hash == content_hash).first()
            if existing_doc:
                logger.info(f"Document with hash {content_hash} already exists, skipping")
                return str(existing_doc.id)

            # Create document record
            document = Document(
                title=title,
                source=source,
                content=content,
                content_hash=content_hash,
                metadata=metadata or {}
            )
            db.add(document)
            db.flush()  # Get the ID without committing

            # Split content into chunks
            chunks = self.chunk_text(content)
            logger.info(f"Split document into {len(chunks)} chunks")

            chunk_ids = []
            embeddings = []
            metadatas = []

            for i, chunk_content in enumerate(chunks):
                # Generate embedding for the chunk
                embedding = self.embedding_model.encode(chunk_content).tolist()

                # Create chunk record in DB
                chunk = DocumentChunk(
                    document_id=document.id,
                    chunk_index=i,
                    content=chunk_content,
                    content_hash=self.compute_content_hash(chunk_content),
                    embedding_id=f"{document.id}_{i}"  # This will be the Qdrant point ID
                )
                db.add(chunk)

                # Prepare for vector storage
                chunk_ids.append(f"{document.id}_{i}")
                embeddings.append(embedding)
                metadatas.append({
                    'content': chunk_content,
                    'document_id': str(document.id),
                    'chunk_index': i,
                    'title': title,
                    'source': source
                })

            # Store embeddings in Qdrant
            if chunk_ids:
                vector_store.batch_store_embeddings(chunk_ids, embeddings, metadatas)

            db.commit()
            logger.info(f"Successfully processed document '{title}' with {len(chunks)} chunks")

            return str(document.id)

        except Exception as e:
            db.rollback()
            logger.error(f"Error processing document {source}: {e}")
            raise

    def load_document_from_file(self, file_path: str) -> str:
        """
        Load content from a file (supports .md, .txt)
        """
        path = Path(file_path)

        if path.suffix.lower() in ['.md', '.txt']:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        else:
            raise ValueError(f"Unsupported file type: {path.suffix}")

    def index_book_content(self, db: Session):
        """
        Index the existing book content from the Docusaurus docs directory
        """
        docs_dir = Path("docs")
        if not docs_dir.exists():
            logger.warning("Docs directory not found, skipping book content indexing")
            return

        indexed_count = 0

        # Walk through all markdown files in the docs directory
        for md_file in docs_dir.rglob("*.md"):
            try:
                relative_path = md_file.relative_to(Path.cwd())
                title = md_file.stem.replace('-', ' ').replace('_', ' ').title()

                content = self.load_document_from_file(str(md_file))

                # Process the document
                doc_id = self.process_document(
                    db=db,
                    source=str(relative_path),
                    title=title,
                    content=content,
                    metadata={
                        'file_path': str(relative_path),
                        'file_type': 'markdown',
                        'indexed_at': str(self)
                    }
                )

                indexed_count += 1
                logger.info(f"Indexed document {title} with ID {doc_id}")

            except Exception as e:
                logger.error(f"Error indexing file {md_file}: {e}")
                continue

        logger.info(f"Successfully indexed {indexed_count} documents from book content")
        return indexed_count


# Global instance
document_processor = DocumentProcessor()