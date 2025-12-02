"""Settings page for configuring API keys and providers."""

import streamlit as st
import os
from pathlib import Path

from ...config.settings import get_settings, reload_settings
from ...config.llm_providers import get_llm_manager
from ...integrations.langfuse_client import get_langfuse_client


def render_settings_page():
    """Render the settings/configuration page."""
    st.title("⚙️ Settings & Configuration")
    st.write("Configure your API keys and application settings")
    
    settings = get_settings()
    
    # Create tabs for different settings
    tabs = st.tabs(["🔑 API Keys", "🤖 LLM Providers", "🔍 Langfuse", "💾 Vector DB", "🔌 MCP"])
    
    # Tab 1: API Keys Overview
    with tabs[0]:
        st.header("API Keys Configuration")
        st.write("Configure your API keys for different services. Your keys are stored in the `.env` file.")
        
        # Check which services are configured
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Configured Services")
            if settings.is_azure_configured:
                st.success("✅ Azure OpenAI")
            else:
                st.warning("⚠️ Azure OpenAI not configured")
            
            if settings.is_gemini_configured:
                st.success("✅ Google Gemini")
            else:
                st.info("ℹ️ Google Gemini not configured (optional)")
            
            if settings.is_cohere_configured:
                st.success("✅ Cohere")
            else:
                st.info("ℹ️ Cohere not configured (optional)")
        
        with col2:
            st.subheader("Observability")
            if settings.is_langfuse_configured:
                st.success("✅ Langfuse configured")
            else:
                st.warning("⚠️ Langfuse not configured")
        
        st.info("💡 Use the tabs above to configure each service")
    
    # Tab 2: LLM Providers
    with tabs[1]:
        st.header("LLM Provider Configuration")
        
        # Azure OpenAI
        st.subheader("🔷 Azure OpenAI (Primary)")
        azure_endpoint = st.text_input(
            "Azure OpenAI Endpoint",
            value=settings.azure_openai_endpoint or "",
            type="default",
            help="Your Azure OpenAI resource endpoint"
        )
        azure_key = st.text_input(
            "Azure OpenAI API Key",
            value=settings.azure_openai_api_key or "",
            type="password"
        )
        azure_deployment = st.text_input(
            "Chat Deployment Name",
            value=settings.azure_openai_chat_deployment,
            help="Name of your GPT model deployment"
        )
        
        if st.button("Test Azure OpenAI Connection"):
            if azure_endpoint and azure_key:
                llm_manager = get_llm_manager()
                success, message = llm_manager.test_connection('azure')
                if success:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.warning("Please configure Azure OpenAI credentials first")
        
        st.divider()
        
        # Google Gemini
        st.subheader("🌟 Google Gemini (Optional)")
        gemini_key = st.text_input(
            "Google Gemini API Key",
            value=settings.google_api_key or "",
            type="password"
        )
        
        if st.button("Test Gemini Connection"):
            if gemini_key:
                llm_manager = get_llm_manager()
                success, message = llm_manager.test_connection('gemini')
                if success:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.warning("Please configure Gemini API key first")
        
        st.divider()
        
        # Cohere
        st.subheader("🔮 Cohere (Optional)")
        cohere_key = st.text_input(
            "Cohere API Key",
            value=settings.cohere_api_key or "",
            type="password"
        )
        
        if st.button("Test Cohere Connection"):
            if cohere_key:
                llm_manager = get_llm_manager()
                success, message = llm_manager.test_connection('cohere')
                if success:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.warning("Please configure Cohere API key first")
        
        st.divider()
        
        # Default provider selection
        st.subheader("Default LLM Provider")
        default_provider = st.selectbox(
            "Select default provider",
            options=['azure', 'gemini', 'cohere'],
            index=['azure', 'gemini', 'cohere'].index(settings.default_llm_provider)
        )
    
    # Tab 3: Langfuse
    with tabs[2]:
        st.header("🔍 Langfuse Observability")
        st.write("Configure Langfuse for tracing and monitoring your agents")
        
        langfuse_public = st.text_input(
            "Langfuse Public Key",
            value=settings.langfuse_public_key or "",
            type="default"
        )
        langfuse_secret = st.text_input(
            "Langfuse Secret Key",
            value=settings.langfuse_secret_key or "",
            type="password"
        )
        langfuse_host = st.text_input(
            "Langfuse Host",
            value=settings.langfuse_host,
            help="Usually https://cloud.langfuse.com"
        )
        
        if st.button("Test Langfuse Connection"):
            if langfuse_public and langfuse_secret:
                client = get_langfuse_client()
                if client.is_enabled:
                    st.success("✅ Langfuse is configured and connected!")
                    st.info(f"Traces will be sent to: {langfuse_host}")
                else:
                    st.error("Failed to connect to Langfuse")
            else:
                st.warning("Please configure Langfuse credentials first")
        
        st.info("💡 Get your Langfuse keys at: https://cloud.langfuse.com")
    
    # Tab 4: Vector DB
    with tabs[3]:
        st.header("💾 Vector Database (ChromaDB)")
        st.write("Configure vector database settings for RAG")
        
        st.info(f"**Storage Location:** `{settings.chroma_persist_directory}`")
        st.info(f"**Collection Name:** `{settings.chroma_collection_name}`")
        
        from ...integrations.vectordb import get_vectordb_manager
        vectordb = get_vectordb_manager()
        stats = vectordb.get_collection_stats()
        
        if 'error' not in stats:
            st.success(f"✅ Vector DB initialized - {stats.get('count', 0)} documents stored")
        else:
            st.warning("⚠️ Vector DB not initialized")
        
        if st.button("Clear Vector Database"):
            if st.session_state.get('confirm_clear_db', False):
                vectordb.delete_collection()
                st.success("Vector database cleared!")
                st.session_state.confirm_clear_db = False
                st.rerun()
            else:
                st.session_state.confirm_clear_db = True
                st.warning("Click again to confirm deletion of all documents")
    
    # Tab 5: MCP
    with tabs[4]:
        st.header("🔌 MCP Integration")
        st.write("Configure Model Context Protocol servers")
        
        mcp_servers = st.text_area(
            "MCP Server URLs (comma-separated)",
            value=settings.mcp_server_urls,
            help="Enter MCP server URLs, separated by commas"
        )
        
        st.info("💡 MCP allows agents to connect to external tools and data sources")
        
        if mcp_servers:
            server_list = [s.strip() for s in mcp_servers.split(',') if s.strip()]
            st.write(f"**Configured Servers ({len(server_list)}):**")
            for server in server_list:
                st.code(server)
    
    # Save button at the bottom
    st.divider()
    if st.button("💾 Save Configuration", type="primary", use_container_width=True):
        # Save to .env file
        env_path = Path('.env')
        env_content = f"""# Langfuse Configuration
LANGFUSE_PUBLIC_KEY={langfuse_public or ''}
LANGFUSE_SECRET_KEY={langfuse_secret or ''}
LANGFUSE_HOST={langfuse_host}

# Azure OpenAI
AZURE_OPENAI_ENDPOINT={azure_endpoint or ''}
AZURE_OPENAI_API_KEY={azure_key or ''}
AZURE_OPENAI_CHAT_DEPLOYMENT={azure_deployment}

# Google Gemini
GOOGLE_API_KEY={gemini_key or ''}

# Cohere
COHERE_API_KEY={cohere_key or ''}

# Application Settings
DEFAULT_LLM_PROVIDER={default_provider}
CHROMA_PERSIST_DIRECTORY={settings.chroma_persist_directory}
CHROMA_COLLECTION_NAME={settings.chroma_collection_name}
MCP_SERVER_URLS={mcp_servers}
"""
        
        env_path.write_text(env_content)
        reload_settings()
        st.success("✅ Configuration saved successfully!")
        st.info("Settings have been updated. Some changes may require app restart.")
