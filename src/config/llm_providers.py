"""
LLM provider clients initialization and management.
Supports Azure OpenAI, Google Gemini, and Cohere.
"""

from typing import Optional, Any
from openai import AzureOpenAI
import google.generativeai as genai
import cohere
import logging

from ..config.settings import get_settings

logger = logging.getLogger(__name__)


class LLMProviderManager:
    """Manages initialization and access to different LLM providers."""
    
    def __init__(self):
        self.settings = get_settings()
        self._azure_client: Optional[AzureOpenAI] = None
        self._gemini_client: Optional[Any] = None
        self._cohere_client: Optional[cohere.Client] = None
    
    @property
    def azure_client(self) -> Optional[AzureOpenAI]:
        """Get or create Azure OpenAI client."""
        if self._azure_client is None and self.settings.is_azure_configured:
            try:
                self._azure_client = AzureOpenAI(
                    api_key=self.settings.azure_openai_api_key,
                    api_version=self.settings.azure_openai_api_version,
                    azure_endpoint=self.settings.azure_openai_endpoint
                )
                logger.info("Azure OpenAI client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Azure OpenAI client: {e}")
        return self._azure_client
    
    @property
    def gemini_client(self) -> Optional[Any]:
        """Get or create Google Gemini client."""
        if self._gemini_client is None and self.settings.is_gemini_configured:
            try:
                genai.configure(api_key=self.settings.google_api_key)
                self._gemini_client = genai.GenerativeModel(self.settings.gemini_model)
                logger.info("Google Gemini client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Google Gemini client: {e}")
        return self._gemini_client
    
    @property
    def cohere_client(self) -> Optional[cohere.Client]:
        """Get or create Cohere client."""
        if self._cohere_client is None and self.settings.is_cohere_configured:
            try:
                self._cohere_client = cohere.Client(api_key=self.settings.cohere_api_key)
                logger.info("Cohere client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Cohere client: {e}")
        return self._cohere_client
    
    def get_chat_client(self, provider: Optional[str] = None):
        """
        Get the appropriate chat client based on provider.
        
        Args:
            provider: 'azure', 'gemini', or 'cohere'. Uses default if None.
        
        Returns:
            Appropriate LLM client instance
        """
        provider = provider or self.settings.default_llm_provider
        
        if provider == 'azure':
            return self.azure_client
        elif provider == 'gemini':
            return self.gemini_client
        elif provider == 'cohere':
            return self.cohere_client
        else:
            logger.error(f"Unknown provider: {provider}")
            return None
    
    def test_connection(self, provider: str) -> tuple[bool, str]:
        """
        Test connection to a specific LLM provider.
        
        Args:
            provider: 'azure', 'gemini', or 'cohere'
        
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            if provider == 'azure':
                if not self.settings.is_azure_configured:
                    return False, "Azure OpenAI credentials not configured"
                client = self.azure_client
                if client is None:
                    return False, "Failed to initialize Azure OpenAI client"
                # Simple test call
                response = client.chat.completions.create(
                    model=self.settings.azure_openai_chat_deployment,
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=5
                )
                return True, "Azure OpenAI connection successful"
            
            elif provider == 'gemini':
                if not self.settings.is_gemini_configured:
                    return False, "Google Gemini API key not configured"
                client = self.gemini_client
                if client is None:
                    return False, "Failed to initialize Gemini client"
                # Simple test call
                response = client.generate_content("test")
                return True, "Google Gemini connection successful"
            
            elif provider == 'cohere':
                if not self.settings.is_cohere_configured:
                    return False, "Cohere API key not configured"
                client = self.cohere_client
                if client is None:
                    return False, "Failed to initialize Cohere client"
                # Simple test call
                response = client.chat(message="test", max_tokens=5)
                return True, "Cohere connection successful"
            
            else:
                return False, f"Unknown provider: {provider}"
        
        except Exception as e:
            return False, f"Connection failed: {str(e)}"


# Global instance
_llm_manager: Optional[LLMProviderManager] = None


def get_llm_manager() -> LLMProviderManager:
    """Get the global LLM provider manager instance."""
    global _llm_manager
    if _llm_manager is None:
        _llm_manager = LLMProviderManager()
    return _llm_manager
