"""
Configuration management using Pydantic Settings.
Loads and validates environment variables.
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, Literal
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore'
    )
    
    # ========== Langfuse Configuration ==========
    langfuse_public_key: Optional[str] = Field(None, alias='LANGFUSE_PUBLIC_KEY')
    langfuse_secret_key: Optional[str] = Field(None, alias='LANGFUSE_SECRET_KEY')
    langfuse_host: str = Field('https://cloud.langfuse.com', alias='LANGFUSE_HOST')
    langfuse_project_name: str = Field('agentic-workflow-app', alias='LANGFUSE_PROJECT_NAME')
    
    # ========== Azure OpenAI Configuration ==========
    azure_openai_endpoint: Optional[str] = Field(None, alias='AZURE_OPENAI_ENDPOINT')
    azure_openai_api_key: Optional[str] = Field(None, alias='AZURE_OPENAI_API_KEY')
    azure_openai_api_version: str = Field('2024-02-15-preview', alias='AZURE_OPENAI_API_VERSION')
    azure_openai_chat_deployment: str = Field('gpt-4', alias='AZURE_OPENAI_CHAT_DEPLOYMENT')
    azure_openai_embedding_deployment: str = Field('text-embedding-ada-002', alias='AZURE_OPENAI_EMBEDDING_DEPLOYMENT')
    
    # ========== Google Gemini Configuration ==========
    google_api_key: Optional[str] = Field(None, alias='GOOGLE_API_KEY')
    gemini_model: str = Field('gemini-pro', alias='GEMINI_MODEL')
    
    # ========== Cohere Configuration ==========
    cohere_api_key: Optional[str] = Field(None, alias='COHERE_API_KEY')
    cohere_model: str = Field('command', alias='COHERE_MODEL')
    
    # ========== Vector Database Configuration ==========
    chroma_persist_directory: str = Field('./data/chromadb', alias='CHROMA_PERSIST_DIRECTORY')
    chroma_collection_name: str = Field('agentic_docs', alias='CHROMA_COLLECTION_NAME')
    
    # ========== MCP Configuration ==========
    mcp_server_urls: str = Field('http://localhost:8080', alias='MCP_SERVER_URLS')
    mcp_timeout: int = Field(30, alias='MCP_TIMEOUT')
    
    # ========== Application Settings ==========
    default_llm_provider: Literal['azure', 'gemini', 'cohere'] = Field('azure', alias='DEFAULT_LLM_PROVIDER')
    
    # ========== RAG Settings ==========
    rag_chunk_size: int = Field(1000, alias='RAG_CHUNK_SIZE')
    rag_chunk_overlap: int = Field(200, alias='RAG_CHUNK_OVERLAP')
    rag_top_k_results: int = Field(5, alias='RAG_TOP_K_RESULTS')
    
    # ========== Logging ==========
    log_level: str = Field('INFO', alias='LOG_LEVEL')
    
    @property
    def is_langfuse_configured(self) -> bool:
        """Check if Langfuse is properly configured."""
        return bool(self.langfuse_public_key and self.langfuse_secret_key)
    
    @property
    def is_azure_configured(self) -> bool:
        """Check if Azure OpenAI is properly configured."""
        return bool(self.azure_openai_endpoint and self.azure_openai_api_key)
    
    @property
    def is_gemini_configured(self) -> bool:
        """Check if Google Gemini is properly configured."""
        return bool(self.google_api_key)
    
    @property
    def is_cohere_configured(self) -> bool:
        """Check if Cohere is properly configured."""
        return bool(self.cohere_api_key)
    
    @property
    def mcp_servers(self) -> list[str]:
        """Get list of MCP server URLs."""
        return [url.strip() for url in self.mcp_server_urls.split(',') if url.strip()]


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create the global settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """Reload settings from environment (useful after updating .env via UI)."""
    global _settings
    _settings = Settings()
    return _settings
