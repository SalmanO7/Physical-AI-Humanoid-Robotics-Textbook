from typing import List, Dict
from config.settings import settings
from services.vector_store import vector_store
from services.document_processor import document_processor
from sqlalchemy.orm import Session
from models.db_models import DocumentChunk
import logging

logger = logging.getLogger(__name__)


class SimilaritySearchService:
    def __init__(self):
        self.embedding_model = document_processor.embedding_model

    def search_similar_chunks(
        self,
        db: Session,
        query: str,
        top_k: int = 5,
        min_score: float = 0.3
    ) -> List[Dict]:
        """
        Search for similar document chunks to the query
        """
        try:
            # Generate embedding for the query
            query_embedding = self.embedding_model.encode(query).tolist()

            # Search in vector store
            similar_results = vector_store.search_similar(
                query_embedding=query_embedding,
                limit=top_k * 2  # Get more results to filter by score
            )

            # Filter results by minimum score
            filtered_results = [
                result for result in similar_results
                if result['score'] >= min_score
            ][:top_k]

            logger.debug(f"Found {len(filtered_results)} similar chunks for query: {query[:50]}...")

            return filtered_results

        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            raise

    def get_context_from_chunks(self, chunks: List[Dict], max_tokens: int = 2000) -> str:
        """
        Combine chunks into a context string, respecting token limits
        """
        context_parts = []
        total_tokens = 0

        for chunk in chunks:
            chunk_text = chunk['content']
            # Rough estimation: 1 token ~ 4 characters for English text
            chunk_tokens = len(chunk_text) // 4

            if total_tokens + chunk_tokens > max_tokens:
                break

            context_parts.append(f"Source: {chunk.get('payload', {}).get('source', 'Unknown')}")
            context_parts.append(chunk_text)
            context_parts.append("---")  # Separator between chunks

            total_tokens += chunk_tokens

        return "\n".join(context_parts)

    def search_and_rank(
        self,
        db: Session,
        query: str,
        top_k: int = 5,
        min_score: float = 0.3,
        max_context_tokens: int = 2000
    ) -> Dict:
        """
        Complete search and ranking process for RAG
        """
        try:
            # Search for similar chunks
            similar_chunks = self.search_similar_chunks(
                db=db,
                query=query,
                top_k=top_k,
                min_score=min_score
            )

            # Get context from chunks
            context = self.get_context_from_chunks(
                chunks=similar_chunks,
                max_tokens=max_context_tokens
            )

            # Extract source information
            sources = []
            for chunk in similar_chunks:
                source = chunk.get('payload', {}).get('source', 'Unknown')
                if source not in sources:
                    sources.append(source)

            result = {
                'context': context,
                'similar_chunks': similar_chunks,
                'sources': sources,
                'query': query
            }

            logger.info(f"Search completed for query: {query[:50]}... Found {len(similar_chunks)} relevant chunks")

            return result

        except Exception as e:
            logger.error(f"Error in search and rank: {e}")
            raise


# Global instance
similarity_search = SimilaritySearchService()