"""
QA chain implementation for RAG with Langfuse tracing.
"""

from typing import Optional, List, Dict, Any
import logging
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_community.llms import AzureOpenAI
from langchain.schema import Document

from ..config.settings import get_settings
from ..config.llm_providers import get_llm_manager
from ..integrations.langfuse_client import trace_operation, get_langfuse_client
from .embeddings import get_embeddings_manager

logger = logging.getLogger(__name__)


class QAChain:
    """Question-answering chain with retrieval-augmented generation."""
    
    def __init__(self):
        self.settings = get_settings()
        self.llm_manager = get_llm_manager()
        self.embeddings_manager = get_embeddings_manager()
        self.langfuse_client = get_langfuse_client()
    
    def _create_prompt_template(self) -> PromptTemplate:
        """Create prompt template for QA."""
        template = """You are a helpful assistant that answers questions based on the provided context.

Context:
{context}

Question: {question}

Please provide a detailed answer based on the context above. If the context doesn't contain enough information to answer the question, say so clearly.

Answer:"""
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    @trace_operation(name="rag_query")
    async def ask_question(
        self,
        question: str,
        provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Ask a question using RAG.
        
        Args:
            question: User question
            provider: LLM provider to use (default from settings)
        
        Returns:
            Dict with answer, sources, and metadata
        """
        try:
            # Retrieve relevant documents
            relevant_docs = await self._retrieve_documents(question)
            
            if not relevant_docs:
                return {
                    "answer": "I don't have enough information to answer this question. Please upload relevant documents first.",
                    "sources": [],
                    "success": False
                }
            
            # Generate answer
            answer = await self._generate_answer(question, relevant_docs, provider)
            
            # Format sources
            sources = self._format_sources(relevant_docs)
            
            return {
                "answer": answer,
                "sources": sources,
                "success": True,
                "num_sources": len(relevant_docs)
            }
            
        except Exception as e:
            logger.error(f"Error in QA chain: {e}")
            return {
                "answer": f"Error processing question: {str(e)}",
                "sources": [],
                "success": False
            }
    
    @trace_operation(name="retrieve_documents")
    async def _retrieve_documents(self, question: str) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for the question."""
        try:
            results = self.embeddings_manager.search_similar(
                query=question,
                top_k=self.settings.rag_top_k_results
            )
            return results
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            return []
    
    @trace_operation(name="generate_answer")
    async def _generate_answer(
        self,
        question: str,
        documents: List[Dict[str, Any]],
        provider: Optional[str] = None
    ) -> str:
        """Generate answer using LLM."""
        try:
            # Prepare context from documents
            context = "\n\n".join([
                f"[Source: {doc['metadata'].get('source', 'Unknown')}, "
                f"Page: {doc['metadata'].get('page_number', 'Unknown')}]\n{doc['text']}"
                for doc in documents
            ])
            
            # Format prompt
            prompt = self._create_prompt_template().format(
                context=context,
                question=question
            )
            
            # Get LLM client
            provider = provider or self.settings.default_llm_provider
            
            if provider == 'azure':
                answer = await self._call_azure_llm(prompt)
            elif provider == 'gemini':
                answer = await self._call_gemini_llm(prompt)
            elif provider == 'cohere':
                answer = await self._call_cohere_llm(prompt)
            else:
                answer = "Unsupported LLM provider."
            
            return answer
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return f"Error generating answer: {str(e)}"
    
    async def _call_azure_llm(self, prompt: str) -> str:
        """Call Azure OpenAI for answer generation."""
        try:
            client = self.llm_manager.azure_client
            if not client:
                return "Azure OpenAI not configured."
            
            response = client.chat.completions.create(
                model=self.settings.azure_openai_chat_deployment,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error calling Azure OpenAI: {e}")
            return f"Error: {str(e)}"
    
    async def _call_gemini_llm(self, prompt: str) -> str:
        """Call Google Gemini for answer generation."""
        try:
            client = self.llm_manager.gemini_client
            if not client:
                return "Google Gemini not configured."
            
            response = client.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"Error calling Gemini: {e}")
            return f"Error: {str(e)}"
    
    async def _call_cohere_llm(self, prompt: str) -> str:
        """Call Cohere for answer generation."""
        try:
            client = self.llm_manager.cohere_client
            if not client:
                return "Cohere not configured."
            
            response = client.chat(
                message=prompt,
                max_tokens=500,
                temperature=0.7
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Error calling Cohere: {e}")
            return f"Error: {str(e)}"
    
    def _format_sources(self, documents: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Format source information for display."""
        sources = []
        seen_sources = set()
        
        for doc in documents:
            metadata = doc.get('metadata', {})
            source = metadata.get('source', 'Unknown')
            page = metadata.get('page_number', 'Unknown')
            
            source_key = f"{source}_{page}"
            if source_key not in seen_sources:
                sources.append({
                    "source": source,
                    "page": str(page),
                    "score": f"{doc.get('score', 0):.2f}"
                })
                seen_sources.add(source_key)
        
        return sources


def get_qa_chain() -> QAChain:
    """Get a QA chain instance."""
    return QAChain()
