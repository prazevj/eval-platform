"""
Embedding generation and document storage for RAG.
"""

from typing import List, Optional
import logging
from langchain.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

from ..config.settings import get_settings
from ..integrations.vectordb import get_vectordb_manager
from .document_processor import DocumentChunk

logger = logging.getLogger(__name__)


class EmbeddingsManager:
    """Manages document embeddings and storage in vector DB."""
    
    def __init__(self):
        self.settings = get_settings()
        self.vectordb = get_vectordb_manager()
        self._embedding_model = None
    
    @property
    def embedding_model(self):
        """Get or create embedding model."""
        if self._embedding_model is None:
            # Initialize HuggingFace embeddings (free, runs locally)
            try:
                self._embedding_model = HuggingFaceEmbeddings(
                    model_name="all-MiniLM-L6-v2",  # Fast and efficient
                    model_kwargs={'device': 'cpu'},
                    encode_kwargs={'normalize_embeddings': True}
                )
                logger.info("Initialized HuggingFace embeddings model")
            except Exception as e:
                logger.error(f"Failed to initialize embedding model: {e}")
        return self._embedding_model
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts.
        
        Args:
            texts: List of text strings
        
        Returns:
            List of embedding vectors
        """
        if not self.embedding_model:
            logger.error("Embedding model not initialized")
            return []
        
        try:
            embeddings = self.embedding_model.embed_documents(texts)
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {e}")
            return []
    
    def store_chunks(self, chunks: List[DocumentChunk]) -> bool:
        """
        Store document chunks with embeddings in vector DB.
        
        Args:
            chunks: List of DocumentChunk objects
        
        Returns:
            Success status
        """
        if not chunks:
            logger.warning("No chunks to store")
            return False
        
        try:
            # Extract texts and metadata
            texts = [chunk.text for chunk in chunks]
            metadatas = [chunk.metadata for chunk in chunks]
            ids = [chunk.chunk_id for chunk in chunks]
            
            # Generate embeddings
            embeddings = self.generate_embeddings(texts)
            
            if not embeddings:
                logger.error("Failed to generate embeddings")
                return False
            
            # Store in vector DB
            success = self.vectordb.add_documents(
                documents=texts,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            if success:
                logger.info(f"Successfully stored {len(chunks)} chunks")
            
            return success
            
        except Exception as e:
            logger.error(f"Error storing chunks: {e}")
            return False
    
    def search_similar(
        self,
        query: str,
        top_k: Optional[int] = None
    ) -> List[dict]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            top_k: Number of results (uses config default if None)
        
        Returns:
            List of similar documents with metadata
        """
        if top_k is None:
            top_k = self.settings.rag_top_k_results
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.embed_query(query)
            
            # Search vector DB
            results = self.vectordb.query(
                query_texts=[query],
                n_results=top_k
            )
            
            # Format results
            formatted_results = []
            if results and 'documents' in results:
                docs = results['documents'][0] if results['documents'] else []
                metadatas = results.get('metadatas', [[]])[0]
                distances = results.get('distances', [[]])[0]
                
                for i, doc in enumerate(docs):
                    formatted_results.append({
                        "text": doc,
                        "metadata": metadatas[i] if i < len(metadatas) else {},
                        "score": 1 - distances[i] if i < len(distances) else 0
                    })
            
            logger.info(f"Found {len(formatted_results)} similar documents for query")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching similar documents: {e}")
            return []
    
    def get_collection_info(self) -> dict:
        """Get information about the current document collection."""
        try:
            stats = self.vectordb.get_collection_stats()
            return stats
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return {"error": str(e)}


def get_embeddings_manager() -> EmbeddingsManager:
    """Get an embeddings manager instance."""
    return EmbeddingsManager()
