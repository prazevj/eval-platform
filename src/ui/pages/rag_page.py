"""RAG application page with PDF upload and QA."""

import streamlit as st
import asyncio
from pathlib import Path
import shutil

from ...rag.document_processor import get_pdf_processor
from ...rag.embeddings import get_embeddings_manager
from ...rag.qa_chain import get_qa_chain
from ..components.logger import get_ui_logger
from ..components.status_display import get_status_display


def render_rag_page():
    """Render the RAG application page."""
    st.title("📚 RAG Application")
    st.write("Upload PDF documents and ask questions")
    
    # Initialize components
    pdf_processor = get_pdf_processor()
    embeddings_manager = get_embeddings_manager()
    qa_chain = get_qa_chain()
    
    # Create layout
    col1, col2 = st.columns([1, 1])
    
    # Left column: Document upload
    with col1:
        st.subheader("📤 Upload Documents")
        
        uploaded_files = st.file_uploader(
            "Choose PDF files",
            type=['pdf'],
            accept_multiple_files=True,
            help="Upload one or more PDF files to create a knowledge base"
        )
        
        if uploaded_files:
            if st.button("Process Documents", type="primary"):
                with st.spinner("Processing PDFs..."):
                    # Create uploads directory
                    upload_dir = Path("data/uploads")
                    upload_dir.mkdir(parents=True, exist_ok=True)
                    
                    all_chunks = []
                    
                    # Process each file
                    progress_bar = st.progress(0)
                    for i, uploaded_file in enumerate(uploaded_files):
                        st.write(f"Processing: {uploaded_file.name}")
                        
                        # Save file temporarily
                        file_path = upload_dir / uploaded_file.name
                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        # Process PDF
                        chunks = pdf_processor.process_pdf(str(file_path))
                        all_chunks.extend(chunks)
                        
                        # Update progress
                        progress_bar.progress((i + 1) / len(uploaded_files))
                    
                    # Store in vector DB
                    st.write(f"Storing {len(all_chunks)} chunks in vector database...")
                    success = embeddings_manager.store_chunks(all_chunks)
                    
                    if success:
                        st.success(f"✅ Processed {len(uploaded_files)} files ({len(all_chunks)} chunks)")
                    else:
                        st.error("Failed to store documents")
        
        # Show collection stats
        st.divider()
        st.subheader("📊 Document Collection")
        stats = embeddings_manager.get_collection_info()
        if 'error' not in stats:
            st.metric("Total Documents", stats.get('count', 0))
            st.info(f"Collection: {stats.get('name', 'N/A')}")
        else:
            st.warning("No documents in collection")
    
    # Right column: Q&A
    with col2:
        st.subheader("💬 Ask Questions")
        
        question = st.text_area(
            "Enter your question",
            height=100,
            placeholder="What would you like to know about your documents?"
        )
        
        provider = st.selectbox(
            "LLM Provider",
            options=['azure', 'gemini', 'cohere'],
            help="Select which LLM to use for answering"
        )
        
        if st.button("Get Answer", type="primary", disabled=not question):
            with st.spinner("Searching and generating answer..."):
                # Run async function
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(
                    qa_chain.ask_question(question, provider)
                )
                loop.close()
                
                if result['success']:
                    st.success("✅ Answer generated")
                    
                    # Display answer
                    st.markdown("### 📝 Answer")
                    st.write(result['answer'])
                    
                    # Display sources
                    if result['sources']:
                        st.markdown("### 📎 Sources")
                        for source in result['sources']:
                            with st.expander(f"📄 {source['source']} (Page {source['page']})"):
                                st.write(f"Relevance Score: {source['score']}")
                    
                    st.info(f"Retrieved from {result.get('num_sources', 0)} document chunks")
                else:
                    st.error(result['answer'])
    
    # Full-width logs at bottom
    st.divider()
    if st.checkbox("Show Logs", value=False):
        logger = get_ui_logger()
        logger.display()
