from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Optional
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class VectorStoreService:
    def __init__(self):
        # Initialize Qdrant client
        if settings.QDRANT_API_KEY:
            self.client = QdrantClient(
                url=settings.QDRANT_URL,
                api_key=settings.QDRANT_API_KEY,
                prefer_grpc=True
            )
        else:
            self.client = QdrantClient(
                url=settings.QDRANT_URL,
                prefer_grpc=True
            )

        self.collection_name = settings.QDRANT_COLLECTION_NAME
        self._create_collection_if_not_exists()

    def _create_collection_if_not_exists(self):
        """
        Create Qdrant collection if it doesn't exist
        """
        try:
            # Check if collection exists
            self.client.get_collection(self.collection_name)
            logger.info(f"Collection '{self.collection_name}' already exists")
        except:
            # Create collection if it doesn't exist
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=settings.EMBEDDING_DIMENSION,
                    distance=models.Distance.COSINE
                ),
            )
            logger.info(f"Created collection '{self.collection_name}'")

    def store_embeddings(self, chunk_id: str, embedding: List[float], metadata: Dict = None):
        """
        Store a single embedding in Qdrant
        """
        try:
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    models.PointStruct(
                        id=chunk_id,
                        vector=embedding,
                        payload=metadata or {}
                    )
                ]
            )
            logger.debug(f"Stored embedding for chunk {chunk_id}")
        except Exception as e:
            logger.error(f"Error storing embedding for chunk {chunk_id}: {e}")
            raise

    def batch_store_embeddings(self, chunk_ids: List[str], embeddings: List[List[float]], metadatas: List[Dict]):
        """
        Store multiple embeddings in Qdrant
        """
        try:
            points = [
                models.PointStruct(
                    id=chunk_id,
                    vector=embedding,
                    payload=metadata
                )
                for chunk_id, embedding, metadata in zip(chunk_ids, embeddings, metadatas)
            ]

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            logger.debug(f"Stored {len(points)} embeddings in batch")
        except Exception as e:
            logger.error(f"Error storing embeddings in batch: {e}")
            raise

    def search_similar(self, query_embedding: List[float], limit: int = 5) -> List[Dict]:
        """
        Search for similar embeddings to the query
        """
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                with_payload=True
            )

            # Format results
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'id': result.id,
                    'score': result.score,
                    'payload': result.payload,
                    'content': result.payload.get('content', ''),
                    'document_id': result.payload.get('document_id', ''),
                    'chunk_index': result.payload.get('chunk_index', 0)
                })

            logger.debug(f"Found {len(formatted_results)} similar results")
            return formatted_results
        except Exception as e:
            logger.error(f"Error searching for similar embeddings: {e}")
            raise

    def delete_by_document_id(self, document_id: str):
        """
        Delete all embeddings associated with a document
        """
        try:
            # Find all points with the document_id in payload
            results = self.client.scroll(
                collection_name=self.collection_name,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(value=document_id)
                        )
                    ]
                ),
                limit=10000  # Adjust based on expected max chunks per document
            )

            # Extract point IDs
            point_ids = [point.id for point in results[0]]

            if point_ids:
                # Delete the points
                self.client.delete(
                    collection_name=self.collection_name,
                    points_selector=models.PointIdsList(
                        points=point_ids
                    )
                )
                logger.info(f"Deleted {len(point_ids)} embeddings for document {document_id}")
        except Exception as e:
            logger.error(f"Error deleting embeddings for document {document_id}: {e}")
            raise

    def get_embedding_count(self) -> int:
        """
        Get the total number of embeddings in the collection
        """
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return collection_info.points_count
        except Exception as e:
            logger.error(f"Error getting embedding count: {e}")
            return 0


# Global instance
vector_store = VectorStoreService()