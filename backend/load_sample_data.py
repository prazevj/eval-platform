import os
import asyncio
from datetime import datetime
import db
from services.rag_app_service import ingest_file_from_path
from services.settings_service import settings_service

async def load_data():
    print("Checking Sample Data...")
    
    # 1. Load Knowledge Base
    # Check if we need to load
    # We can't easily check collection count without client, but ingest_file_from_path is safe enough
    # or we can check if collection exists.
    
    collection_name = "platform_docs"
    file_path = "sample_data/platform_overview.txt"
    
    if os.path.exists(file_path):
        try:
            # We'll just try to ingest. If it's already there, it might duplicate if we don't check.
            # But Chroma doesn't have unique constraint on content unless we provide IDs.
            # Let's check if collection is empty.
            import chromadb
            client = chromadb.HttpClient(host="chromadb", port=8000)
            try:
                coll = client.get_collection(collection_name)
                if coll.count() > 0:
                    print(f"Collection '{collection_name}' already has data. Skipping ingestion.")
                else:
                    raise Exception("Empty")
            except:
                print(f"Ingesting {file_path} into '{collection_name}'...")
                await ingest_file_from_path(file_path, collection_name)
                print("Ingestion complete.")
        except Exception as e:
            print(f"Error checking/ingesting sample docs: {e}")
    else:
        print(f"Sample file not found: {file_path}")

    # 2. Load Sample Evaluation Results
    # We will insert pre-calculated results to avoid running expensive RAGAS on startup
    
    db.init_db()
    session = next(db.get_db())
    
    try:
        existing_count = session.query(db.EvaluationResult).count()
        if existing_count > 0:
            print("Evaluation results already exist. Skipping sample load.")
            return
            
        print("Loading sample evaluation results...")
        
        samples = [
            {
                "query": "What are the key features?",
                "response": "Key features include RAGAS Integration, LLM-as-a-Judge, and Knowledge Base Management.",
                "context": ["The platform features RAGAS Integration, LLM-as-a-Judge, and Knowledge Base Management."],
                "ground_truth": "RAGAS, LLM-as-a-Judge, Knowledge Base.",
                "framework": "ragas",
                "metrics": {
                    "faithfulness": 0.9,
                    "answer_relevancy": 0.85,
                    "context_precision": 0.8,
                    "context_recall": 0.9
                }
            },
            {
                "query": "How does ingestion work?",
                "response": "Users upload PDF/DOCX files which are embedded using ChromaDB.",
                "context": ["Users can upload and manage document collections. The platform uses ChromaDB."],
                "ground_truth": "Upload PDF/DOCX, stored in ChromaDB.",
                "framework": "ragas",
                "metrics": {
                    "faithfulness": 0.95,
                    "answer_relevancy": 0.9,
                    "context_precision": 0.85,
                    "context_recall": 0.8
                }
            }
        ]
        
        for s in samples:
            result = db.EvaluationResult(
                application_name="Sample App",
                query=s["query"],
                context=s["context"],
                response=s["response"],
                ground_truth=s["ground_truth"],
                metrics=s["metrics"],
                framework=s["framework"],
                timestamp=datetime.utcnow(),
                latency_ms=150,
                generation_tokens=50,
                evaluation_tokens=100,
                token_usage={"total": 150}
            )
            session.add(result)
        
        session.commit()
        print("Sample evaluation results loaded.")
        
    except Exception as e:
        print(f"Error loading sample evaluations: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    asyncio.run(load_data())
