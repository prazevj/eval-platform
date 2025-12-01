import json
import os
from typing import Dict, Optional, Any
from langchain_google_genai import ChatGoogleGenerativeAI
# Will add other imports as needed for other providers

CONFIG_FILE = "model_config.json"

class SettingsService:
    def __init__(self):
        self.config_file = CONFIG_FILE
        self._ensure_config_exists()

    def _ensure_config_exists(self):
        if not os.path.exists(self.config_file):
            default_config = {
                "active_provider": "google",
                "active_embedding_provider": "google",
                "providers": {
                    "google": {"api_key": "", "model_name": "gemini-1.5-flash"},
                    "azure": {"api_key": "", "endpoint": "", "deployment_name": "", "api_version": "2023-05-15"},
                    "groq": {"api_key": "", "model_name": "llama3-70b-8192"},
                    "openai": {"api_key": "", "model_name": "gpt-4-turbo"},
                    "aws": {"aws_access_key_id": "", "aws_secret_access_key": "", "region_name": "us-east-1", "model_id": "anthropic.claude-3-sonnet-20240229-v1:0"}
                },
                "embedding_providers": {
                    "google": {"api_key": "", "model_name": "models/embedding-001"},
                    "openai": {"api_key": "", "model_name": "text-embedding-3-small"},
                    "huggingface": {"model_name": "all-MiniLM-L6-v2"},
                    "aws": {"aws_access_key_id": "", "aws_secret_access_key": "", "region_name": "us-east-1", "model_id": "amazon.titan-embed-text-v1"}
                }
            }
            self.save_settings(default_config)

    def load_settings(self) -> Dict[str, Any]:
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading settings: {e}")
            return {}

    def save_settings(self, config: Dict[str, Any]):
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving settings: {e}")
            raise e

    def get_masked_settings(self) -> Dict[str, Any]:
        config = self.load_settings()
        # Create a deep copy to avoid modifying the original
        import copy
        masked_config = copy.deepcopy(config)
        
        # Mask API keys for LLM providers
        for provider in masked_config.get("providers", {}).values():
            if "api_key" in provider and provider["api_key"]:
                key = provider["api_key"]
                if len(key) > 8:
                    provider["api_key"] = f"{key[:4]}...{key[-4:]}"
                else:
                    provider["api_key"] = "****"
        
        # Mask API keys for Embedding providers
        for provider in masked_config.get("embedding_providers", {}).values():
            if "api_key" in provider and provider["api_key"]:
                key = provider["api_key"]
                if len(key) > 8:
                    provider["api_key"] = f"{key[:4]}...{key[-4:]}"
                else:
                    provider["api_key"] = "****"
                    
        return masked_config
    
    def get_google_api_key(self) -> Optional[str]:
        """Get Google API key from settings"""
        config = self.load_settings()
        return config.get("providers", {}).get("google", {}).get("api_key")

    def get_llm_client(self):
        config = self.load_settings()
        active_provider = config.get("active_provider", "google")
        provider_config = config.get("providers", {}).get(active_provider, {})

        if active_provider == "google":
            api_key = provider_config.get("api_key") or os.getenv("GOOGLE_API_KEY")
            if not api_key:
                raise ValueError("Google API Key not found in settings or environment")
            
            return ChatGoogleGenerativeAI(
                model=provider_config.get("model_name", "gemini-1.5-flash"),
                google_api_key=api_key,
                temperature=0.7
            )
        
        elif active_provider == "groq":
            api_key = provider_config.get("api_key")
            if not api_key:
                raise ValueError("Groq API Key not found in settings")
            
            from langchain_groq import ChatGroq
            return ChatGroq(
                model_name=provider_config.get("model_name", "llama3-70b-8192"),
                groq_api_key=api_key,
                temperature=0.7
            )
        
        elif active_provider == "openai":
            api_key = provider_config.get("api_key")
            if not api_key:
                raise ValueError("OpenAI API Key not found in settings")
            
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=provider_config.get("model_name", "gpt-4-turbo"),
                api_key=api_key,
                temperature=0.7
            )
        
        elif active_provider == "aws":
            aws_access_key_id = provider_config.get("aws_access_key_id")
            aws_secret_access_key = provider_config.get("aws_secret_access_key")
            region_name = provider_config.get("region_name", "us-east-1")
            
            if not aws_access_key_id or not aws_secret_access_key:
                raise ValueError("AWS credentials not found in settings")
            
            from langchain_aws import ChatBedrock
            return ChatBedrock(
                model_id=provider_config.get("model_id", "anthropic.claude-3-sonnet-20240229-v1:0"),
                credentials_profile_name=None,
                region_name=region_name,
                model_kwargs={"temperature": 0.7}
            )
            
        else:
            raise ValueError(f"Unsupported provider: {active_provider}")

    def get_embeddings(self):
        config = self.load_settings()
        active_provider = config.get("active_embedding_provider", "google")
        provider_config = config.get("embedding_providers", {}).get(active_provider, {})

        if active_provider == "google":
            api_key = provider_config.get("api_key") or self.get_google_api_key() or os.getenv("GOOGLE_API_KEY")
            if not api_key:
                # Fallback to LLM key if specific embedding key not set
                llm_config = config.get("providers", {}).get("google", {})
                api_key = llm_config.get("api_key")
            
            if not api_key:
                 # Last resort fallback to local if no key
                 print("No Google API key found for embeddings, falling back to local.")
                 from langchain_huggingface import HuggingFaceEmbeddings
                 return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

            from langchain_google_genai import GoogleGenerativeAIEmbeddings
            return GoogleGenerativeAIEmbeddings(
                model=provider_config.get("model_name", "models/embedding-001"),
                google_api_key=api_key
            )

        elif active_provider == "openai":
            api_key = provider_config.get("api_key")
            if not api_key:
                 # Fallback to LLM key
                llm_config = config.get("providers", {}).get("openai", {})
                api_key = llm_config.get("api_key")
            
            if not api_key:
                raise ValueError("OpenAI API Key not found for embeddings")

            from langchain_openai import OpenAIEmbeddings
            return OpenAIEmbeddings(
                model=provider_config.get("model_name", "text-embedding-3-small"),
                api_key=api_key
            )
            
        elif active_provider == "huggingface":
            from langchain_huggingface import HuggingFaceEmbeddings
            return HuggingFaceEmbeddings(
                model_name=provider_config.get("model_name", "all-MiniLM-L6-v2")
            )
        
        elif active_provider == "aws":
            aws_access_key_id = provider_config.get("aws_access_key_id")
            aws_secret_access_key = provider_config.get("aws_secret_access_key")
            region_name = provider_config.get("region_name", "us-east-1")
            
            if not aws_access_key_id or not aws_secret_access_key:
                raise ValueError("AWS credentials not found for embeddings")
            
            from langchain_aws import BedrockEmbeddings
            return BedrockEmbeddings(
                model_id=provider_config.get("model_id", "amazon.titan-embed-text-v1"),
                credentials_profile_name=None,
                region_name=region_name
            )
            
        else:
            # Default fallback
            from langchain_huggingface import HuggingFaceEmbeddings
            return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

settings_service = SettingsService()
