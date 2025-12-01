"""Populate default collection from demo collection"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import chromadb
from services.settings_service import settings_service
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

def populate_default_collection():
    # Get current embeddings
    embeddings = settings_service.get_embeddings()
    print(f"Using embeddings: {type(embeddings).__name__}")

    # Connect to Chroma
    client = chromadb.HttpClient(host="chromadb", port=8000)

    try:
        # Get demo docs
        try:
            demo_coll = client.get_collection("demo")
            data = demo_coll.get()
            docs = data['documents']
            metadatas = data['metadatas']
        except Exception:
            print("Demo collection not found. Skipping default population from demo.")
            return

        if not docs:
            print("Error: Demo collection is empty too!")
            return
            
        print(f"Found {len(docs)} documents in 'demo'")
        
        # Get or create default collection
        # We delete it first to be clean
        try:
            client.delete_collection("default")
            print("Deleted existing 'default' collection")
        except:
            pass
            
        # Create new vector store
        vector_store = Chroma(
            client=client,
            collection_name="default",
            embedding_function=embeddings
        )
        
        # Add documents
        langchain_docs = []
        for i, text in enumerate(docs):
            meta = metadatas[i] if metadatas and i < len(metadatas) else {}
            if meta is None:
                meta = {}
            langchain_docs.append(Document(page_content=text, metadata=meta))
            
        vector_store.add_documents(documents=langchain_docs)
        
        print(f"✓ Successfully populated 'default' collection with {len(docs)} documents")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    populate_default_collection()
