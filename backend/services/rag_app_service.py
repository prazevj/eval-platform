import os
import shutil
from fastapi import UploadFile, File, HTTPException
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader
from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
import chromadb

# Directory to store uploaded files
UPLOAD_DIR = "uploads"
VECTOR_DB_DIR = "chroma_db"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(VECTOR_DB_DIR, exist_ok=True)

from services.settings_service import settings_service

# ... imports ...

# ... directories ...

def get_chroma_client():
    # Connect to the ChromaDB container
    return chromadb.HttpClient(host="chromadb", port=8000)

def get_embeddings():
    return settings_service.get_embeddings()

def get_llm():
    return settings_service.get_llm_client()

def list_collections():
    client = get_chroma_client()
    return [c.name for c in client.list_collections()]

def delete_collection(name: str):
    client = get_chroma_client()
    try:
        client.delete_collection(name)
        return True
    except ValueError:
        return False

async def ingest_file_from_path(file_path: str, collection_name: str = "default"):
    try:
        # Determine loader based on extension
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            loader = PyPDFLoader(file_path)
        elif ext == ".docx":
            loader = Docx2txtLoader(file_path)
        elif ext in [".txt", ".md"]:
            loader = TextLoader(file_path)
        else:
            raise ValueError(f"Unsupported file format: {ext}")

        documents = loader.load()
        
        # Split text
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)
        
        client = get_chroma_client()
        embeddings = get_embeddings()
        
        # If collection is "demo", overwrite it (delete existing first)
        if collection_name == "demo":
            try:
                # Check if exists first to avoid error
                existing_collections = [c.name for c in client.list_collections()]
                if collection_name in existing_collections:
                    client.delete_collection(collection_name)
                    print(f"Deleted existing '{collection_name}' collection for overwrite.")
            except Exception as e:
                print(f"Warning: Failed to delete collection {collection_name}: {e}")
        
        vector_store = Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=embeddings
        )
        
        # Add documents
        vector_store.add_documents(documents=chunks)
        
        return {
            "status": "success", 
            "filename": os.path.basename(file_path), 
            "chunks": len(chunks),
            "collection": collection_name,
            "message": f"Document processed and stored in '{collection_name}'"
        }
    except Exception as e:
        print(f"Error ingesting document: {e}")
        raise e

async def ingest_document(file: UploadFile, collection_name: str = "default"):
    try:
        # Save file locally
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return await ingest_file_from_path(file_path, collection_name)

    except Exception as e:
        print(f"Error ingesting document: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")

def query_rag(query: str, collection_name: str = "default"):
    try:
        client = get_chroma_client()
        embeddings = get_embeddings()
        
        vector_store = Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=embeddings
        )
        
        llm = get_llm()
        
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        
        # Create chain
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=True
        )
        
        result = qa_chain.invoke({"query": query})
        
        # Extract context for evaluation
        contexts = [doc.page_content for doc in result["source_documents"]]
        
        return {
            "answer": result["result"],
            "contexts": contexts
        }
    except Exception as e:
        print(f"Error querying RAG: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to query RAG: {str(e)}")
