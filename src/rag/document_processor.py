"""
PDF document processing for RAG application.
Handles PDF extraction, chunking, and metadata extraction.
"""

import PyPDF2
import pdfplumber
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging
import uuid

from ..config.settings import get_settings

logger = logging.getLogger(__name__)


class DocumentChunk:
    """Represents a chunk of a document."""
    
    def __init__(
        self,
        text: str,
        metadata: Dict[str, Any],
        chunk_id: Optional[str] = None
    ):
        self.text = text
        self.metadata = metadata
        self.chunk_id = chunk_id or str(uuid.uuid4())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.chunk_id,
            "text": self.text,
            "metadata": self.metadata
        }


class PDFProcessor:
    """Process PDF documents for RAG."""
    
    def __init__(self):
        self.settings = get_settings()
        self.chunk_size = self.settings.rag_chunk_size
        self.chunk_overlap = self.settings.rag_chunk_overlap
    
    def extract_text_from_pdf(self, pdf_path: str) -> List[Dict[str, Any]]:
        """
        Extract text from PDF file with page numbers.
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            List of dicts with page text and metadata
        """
        pages = []
        
        try:
            # Try pdfplumber first (better formatting)
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text()
                    if text:
                        pages.append({
                            "page_number": page_num,
                            "text": text,
                            "source": Path(pdf_path).name
                        })
            logger.info(f"Extracted {len(pages)} pages from {pdf_path} using pdfplumber")
            
        except Exception as e:
            logger.warning(f"pdfplumber failed, trying PyPDF2: {e}")
            
            # Fallback to PyPDF2
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num, page in enumerate(pdf_reader.pages, start=1):
                        text = page.extract_text()
                        if text:
                            pages.append({
                                "page_number": page_num,
                                "text": text,
                                "source": Path(pdf_path).name
                            })
                logger.info(f"Extracted {len(pages)} pages from {pdf_path} using PyPDF2")
                
            except Exception as e2:
                logger.error(f"Failed to extract text from PDF: {e2}")
                return []
        
        return pages
    
    def chunk_text(
        self,
        text: str,
        metadata: Dict[str, Any]
    ) -> List[DocumentChunk]:
        """
        Chunk text into smaller pieces with overlap.
        
        Args:
            text: Text to chunk
            metadata: Metadata to attach to chunks
        
        Returns:
            List of DocumentChunk objects
        """
        chunks = []
        text = text.strip()
        
        if not text:
            return chunks
        
        # Simple character-based chunking with overlap
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            # Try to break at sentence boundary if possible
            if end < len(text):
                # Look for sentence endings
                for punct in ['. ', '! ', '? ', '\n\n']:
                    last_punct = chunk_text.rfind(punct)
                    if last_punct > self.chunk_size * 0.7:  # At least 70% of chunk size
                        chunk_text = chunk_text[:last_punct + len(punct)]
                        end = start + len(chunk_text)
                        break
            
            chunk = DocumentChunk(
                text=chunk_text.strip(),
                metadata={
                    **metadata,
                    "chunk_start": start,
                    "chunk_end": end
                }
            )
            chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        
        return chunks
    
    def process_pdf(self, pdf_path: str) -> List[DocumentChunk]:
        """
        Process a PDF file into document chunks.
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            List of DocumentChunk objects
        """
        all_chunks = []
        
        # Extract pages
        pages = self.extract_text_from_pdf(pdf_path)
        
        # Chunk each page
        for page_data in pages:
            page_chunks = self.chunk_text(
                text=page_data["text"],
                metadata={
                    "source": page_data["source"],
                    "page_number": page_data["page_number"]
                }
            )
            all_chunks.extend(page_chunks)
        
        logger.info(f"Created {len(all_chunks)} chunks from {Path(pdf_path).name}")
        return all_chunks


def get_pdf_processor() -> PDFProcessor:
    """Get a PDF processor instance."""
    return PDFProcessor()
