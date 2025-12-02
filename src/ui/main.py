"""Main Streamlit application."""

import streamlit as st
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import get_settings
from integrations.langfuse_client import get_langfuse_client
from utils.logger import setup_logging

# Configure page
st.set_page_config(
    page_title="Agentic Workflow App",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize logging
setup_logging()

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.ui_logs = []


def main():
    """Main application entry point."""
    
    # Sidebar navigation
    with st.sidebar:
        st.title("🤖 Agentic Workflow")
        st.write("Multi-Agent AI Application")
        
        st.divider()
        
        # Navigation
        page = st.radio(
            "Navigate",
            options=[
                "⚙️ Settings",
                "🔄 LangGraph Workflows",
                "👥 CrewAI Workflows",
                "📚 RAG Application"
            ],
            label_visibility="collapsed"
        )
        
        st.divider()
        
        # Status indicators
        st.subheader("🔌 System Status")
        settings = get_settings()
        
        # Langfuse status
        langfuse_client = get_langfuse_client()
        if langfuse_client.is_enabled:
            st.success("✅ Langfuse Connected")
        else:
            st.warning("⚠️ Langfuse Not Configured")
        
        # LLM provider status
        if settings.is_azure_configured:
            st.success(f"✅ {settings.default_llm_provider.upper()} Ready")
        else:
            st.error("❌ No LLM Configured")
        
        st.divider()
        
        # Info
        with st.expander("ℹ️ About"):
            st.write("""
            **Agentic Workflow Application**
            
            Features:
            - 🔄 LangGraph multi-step workflows
            - 👥 CrewAI collaborative agents
            - 📚 RAG with PDF upload
            - 🔍 Langfuse observability
            - 🤖 Multiple LLM providers
            """)
            st.caption("Version 1.0.0")
    
    # Main content area
    if page == "⚙️ Settings":
        from pages.settings import render_settings_page
        render_settings_page()
    
    elif page == "🔄 LangGraph Workflows":
        from pages.langgraph_page import render_langgraph_page
        render_langgraph_page()
    
    elif page == "👥 CrewAI Workflows":
        from pages.crew_page import render_crew_page
        render_crew_page()
    
    elif page == "📚 RAG Application":
        from pages.rag_page import render_rag_page
        render_rag_page()


if __name__ == "__main__":
    main()
