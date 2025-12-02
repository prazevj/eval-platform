"""Vector database integration using ChromaDB."""

import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path

from ..config.settings import get_settings

logger = logging.getLogger(__name__)


class VectorDBManager:
    """Manages ChromaDB vector database operations."""
    
    def __init__(self):
        self.settings = get_settings()
        self._client: Optional[chromadb.Client] = None
        self._collection = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize ChromaDB client."""
        try:
            # Ensure persist directory exists
            persist_dir = Path(self.settings.chroma_persist_directory)
            persist_dir.mkdir(parents=True, exist_ok=True)
            
            # Initialize persistent client
            self._client = chromadb.PersistentClient(
                path=str(persist_dir),
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            logger.info(f"ChromaDB initialized at {persist_dir}")
            
            # Get or create default collection
            self._collection = self._client.get_or_create_collection(
                name=self.settings.chroma_collection_name,
                metadata={"description": "Agentic workflow documents"}
            )
            logger.info(f"Collection '{self.settings.chroma_collection_name}' ready")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {e}")
            self._client = None
    
    @property
    def client(self) -> Optional[chromadb.Client]:
        """Get ChromaDB client."""
        return self._client
    
    @property
    def collection(self):
        """Get the default collection."""
        return self._collection
    
    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None,
        embeddings: Optional[List[List[float]]] = None
    ) -> bool:
        """
        Add documents to the vector database.
        
        Args:
            documents: List of document texts
            metadatas: Optional metadata for each document
            ids: Optional IDs for each document
            embeddings: Optional pre-computed embeddings
        
        Returns:
            Success status
        """
        if self._collection is None:
            logger.error("Collection not initialized")
            return False
        
        try:
            # Generate IDs if not provided
            if ids is None:
                import uuid
                ids = [str(uuid.uuid4()) for _ in documents]
            
            # Add to collection
            if embeddings:
                self._collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids,
                    embeddings=embeddings
                )
            else:
                # ChromaDB will auto-generate embeddings
                self._collection.add(
                    documents=documents,
                    metadatas=metadatas,
                    ids=ids
                )
            
            logger.info(f"Added {len(documents)} documents to collection")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            return False
    
    def query(
        self,
        query_texts: List[str],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Query the vector database for similar documents.
        
        Args:
            query_texts: List of query texts
            n_results: Number of results to return
            where: Optional metadata filter
        
        Returns:
            Query results
        """
        if self._collection is None:
            logger.error("Collection not initialized")
            return {}
        
        try:
            results = self._collection.query(
                query_texts=query_texts,
                n_results=n_results,
                where=where
            )
            return results
        except Exception as e:
            logger.error(f"Error querying documents: {e}")
            return {}
    
    def delete_collection(self, collection_name: Optional[str] = None):
        """Delete a collection."""
        if self._client is None:
            return
        
        name = collection_name or self.settings.chroma_collection_name
        try:
            self._client.delete_collection(name=name)
            logger.info(f"Deleted collection: {name}")
            
            # Reinitialize default collection if it was deleted
            if name == self.settings.chroma_collection_name:
                self._collection = self._client.get_or_create_collection(
                    name=self.settings.chroma_collection_name
                )
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the current collection."""
        if self._collection is None:
            return {"error": "Collection not initialized"}
        
        try:
            count = self._collection.count()
            return {
                "name": self.settings.chroma_collection_name,
                "count": count,
                "persist_directory": self.settings.chroma_persist_directory
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {"error": str(e)}


# Global instance
_vectordb_manager: Optional[VectorDBManager] = None


def get_vectordb_manager() -> VectorDBManager:
    """Get the global vector database manager instance."""
    global _vectordb_manager
    if _vectordb_manager is None:
        _vectordb_manager = VectorDBManager()
    return _vectordb_manager
