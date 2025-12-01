"""Re-ingest all collections with consistent embeddings"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import chromadb
from services.settings_service import settings_service
from langchain_community.vectorstores import Chroma
from langchain.schema import Document

# Get current embeddings
embeddings = settings_service.get_embeddings()
print(f"Using embeddings: {type(embeddings).__name__}\n")

# Connect to Chroma
client = chromadb.HttpClient(host="chromadb", port=8000)

# Get all collections
collections = client.list_collections()
print(f"Found {len(collections)} collection(s) to process\n")

for coll in collections:
    collection_name = coll.name
    print(f"Processing collection: '{collection_name}'...")
    
    try:
        # Get existing documents
        collection = client.get_collection(collection_name)
        existing_data = collection.get()
        docs = existing_data['documents']
        
        if not docs:
            print(f"  ⚠️  Empty collection, skipping\n")
            continue
        
        print(f"  Found {len(docs)} documents")
        
        # Delete old collection
        client.delete_collection(collection_name)
        print(f"  Deleted old collection")
        
        # Create new vector store with consistent embeddings
        vector_store = Chroma(
            client=client,
            collection_name=collection_name,
            embedding_function=embeddings
        )
        
        # Re-add documents
        langchain_docs = [Document(page_content=doc) for doc in docs]
        vector_store.add_documents(documents=langchain_docs)
        
        print(f"  ✓ Successfully re-ingested with consistent embeddings\n")
        
    except Exception as e:
        print(f"  ❌ Error: {e}\n")
        continue

print("=" * 60)
print("Re-ingestion complete!")
print("All collections now use consistent embeddings")
