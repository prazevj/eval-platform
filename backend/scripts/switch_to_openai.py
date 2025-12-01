"""Switch to OpenAI Embeddings and Re-ingest Data"""
# Add parent directory to path to import backend modules
import sys
import json
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import chromadb
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
# Import settings service to reload config after update
from services.settings_service import settings_service

CONFIG_FILE = "model_config.json"

def update_config(api_key):
    """Update model_config.json to use OpenAI for embeddings"""
    print(f"Updating {CONFIG_FILE}...")
    
    with open(CONFIG_FILE, 'r') as f:
        config = json.load(f)
    
    # Update active provider
    config["active_embedding_provider"] = "openai"
    
    # Update API key
    if "embedding_providers" not in config:
        config["embedding_providers"] = {}
    
    if "openai" not in config["embedding_providers"]:
        config["embedding_providers"]["openai"] = {}
        
    config["embedding_providers"]["openai"]["api_key"] = api_key
    config["embedding_providers"]["openai"]["model_name"] = "text-embedding-3-small"
    
    # Also update the main provider key if missing, just in case
    if "providers" in config and "openai" in config["providers"]:
        if not config["providers"]["openai"].get("api_key"):
            config["providers"]["openai"]["api_key"] = api_key
            
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)
        
    print("✓ Configuration updated")

def reingest_all_collections(api_key):
    """Re-ingest all collections using OpenAI embeddings"""
    print("\nInitializing OpenAI Embeddings...")
    
    try:
        from langchain_openai import OpenAIEmbeddings
        embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=api_key
        )
        print("✓ OpenAI Embeddings initialized")
    except Exception as e:
        print(f"❌ Failed to initialize OpenAI embeddings: {e}")
        return

    # Connect to Chroma
    client = chromadb.HttpClient(host="chromadb", port=8000)
    collections = client.list_collections()
    
    print(f"\nFound {len(collections)} collections to re-ingest:")
    
    for coll in collections:
        name = coll.name
        print(f"\nProcessing '{name}'...")
        
        try:
            # Get existing docs
            old_coll = client.get_collection(name)
            data = old_coll.get()
            docs = data['documents']
            metadatas = data['metadatas']
            
            if not docs:
                print(f"  ⚠️  Empty collection, skipping")
                continue
                
            print(f"  Found {len(docs)} documents")
            
            # Delete old collection
            client.delete_collection(name)
            print(f"  Deleted old collection")
            
            # Create new vector store
            vector_store = Chroma(
                client=client,
                collection_name=name,
                embedding_function=embeddings
            )
            
            # Re-add documents
            # Note: We should preserve metadata if possible
            langchain_docs = []
            for i, text in enumerate(docs):
                meta = metadatas[i] if metadatas and i < len(metadatas) else {}
                langchain_docs.append(Document(page_content=text, metadata=meta))
                
            vector_store.add_documents(documents=langchain_docs)
            print(f"  ✓ Re-ingested {len(docs)} documents with OpenAI embeddings")
            
        except Exception as e:
            print(f"  ❌ Error processing {name}: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 switch_to_openai.py <openai_api_key>")
        sys.exit(1)
        
    api_key = sys.argv[1]
    
    # 1. Update Config
    update_config(api_key)
    
    # 2. Re-ingest
    reingest_all_collections(api_key)
    
    print("\n===========================================")
    print("🎉 Switch to OpenAI Embeddings Complete!")
    print("===========================================")
