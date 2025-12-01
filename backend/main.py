from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import db
from services.rag_app_service import ingest_document, query_rag, list_collections, delete_collection
from services.ragas_service import run_ragas_evaluation, evaluate_custom_metric, generate_testset
from services.llm_judge_service import evaluate_with_llm_judge
import load_sample_data
import os


# Initialize DB
db.init_db()

app = FastAPI(title="LLM Evaluation Platform")

@app.on_event("startup")
async def startup_event():
    if os.getenv("LOAD_SAMPLE_DATA", "false").lower() == "true":
        print("LOAD_SAMPLE_DATA is true. Loading sample data...")
        await load_sample_data.load_data()
    else:
        print("LOAD_SAMPLE_DATA is not true. Skipping sample data load.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class EvaluateRequest(BaseModel):
    query: str
    context: List[str]
    response: str
    ground_truth: Optional[str] = None
    framework: str = "ragas" # or "deepeval"
    application_name: str = "default"
    custom_metrics: Optional[List[str]] = None # List of custom metric names
    latency_ms: Optional[float] = None
    generation_tokens: Optional[Dict[str, float]] = None
    evaluation_tokens: Optional[Dict[str, float]] = None
    token_usage: Optional[Dict[str, float]] = None
    evaluation_id: Optional[int] = None  # ID of existing record to update

@app.post("/evaluate")
async def evaluate_endpoint(request: EvaluateRequest, session: Session = Depends(db.get_db)):
    try:
        import asyncio
        
        if request.framework not in ["ragas", "llm_judge", "all"]:
             raise HTTPException(status_code=400, detail="Invalid framework. Only 'ragas', 'llm_judge', or 'all' are supported.")

        # Query all ENABLED metrics from database (builtin + custom + any in custom_metrics)
        enabled_metrics = session.query(db.MetricConfig).filter(db.MetricConfig.enabled == True).all()
        
        # Also include metrics explicitly requested in custom_metrics
        requested_metric_names = set(request.custom_metrics) if request.custom_metrics else set()
        for metric_name in requested_metric_names:
            metric = session.query(db.MetricConfig).filter(db.MetricConfig.name == metric_name).first()
            if metric and metric not in enabled_metrics:
                enabled_metrics.append(metric)
        
        # Separate metrics by type
        ragas_metric_names = []
        llm_judge_metric_names = []
        custom_metric_configs = []
        
        for metric in enabled_metrics:
            if metric.type == "builtin":
                # Check if it's a RAGAS metric
                if metric.name in ["faithfulness", "answer_relevancy", "context_precision", "context_recall", "answer_correctness"]:
                    ragas_metric_names.append(metric.name)
                # Check if it's an LLM Judge metric
                elif metric.name in ["accuracy", "coherence", "relevance", "judge_score"]:
                    llm_judge_metric_names.append(metric.name)
            elif metric.type == "custom":
                custom_metric_configs.append(metric)
        
        print(f"[EVALUATION] Enabled RAGAS metrics: {ragas_metric_names}")
        print(f"[EVALUATION] Enabled LLM Judge metrics: {llm_judge_metric_names}")
        print(f"[EVALUATION] Enabled Custom metrics: {[m.name for m in custom_metric_configs]}")

        # Prepare all evaluation tasks to run in parallel
        tasks = []
        task_labels = []
        
        # Add RAGAS evaluation task (only if RAGAS metrics are enabled AND framework allows it)
        if ragas_metric_names and (request.framework == "ragas" or request.framework == "all"):
            print(f"Scheduling RAGAS evaluation with metrics: {ragas_metric_names}")
            # Wrap sync function in to_thread for parallel execution
            tasks.append(
                asyncio.to_thread(
                    run_ragas_evaluation,
                    request.query,
                    request.context,
                    request.response,
                    request.ground_truth,
                    ragas_metric_names  # Pass selected metrics
                )
            )
            task_labels.append("ragas")
            
        # Add LLM Judge evaluation task (only if LLM Judge metrics are enabled AND framework allows it)
        if llm_judge_metric_names and (request.framework == "llm_judge" or request.framework == "all"):
            print(f"Scheduling LLM Judge evaluation with metrics: {llm_judge_metric_names}")
            tasks.append(
                evaluate_with_llm_judge(
                    query=request.query,
                    response=request.response,
                    context=request.context[0] if request.context else "",
                    requested_metrics=llm_judge_metric_names  # Pass selected metrics
                )
            )
            task_labels.append("llm_judge")
            
        # Add Custom Metrics tasks
        if custom_metric_configs:
            print(f"Scheduling Custom Metrics: {[m.name for m in custom_metric_configs]}")
            for metric_config in custom_metric_configs:
                # Wrap sync function in to_thread for parallel execution
                tasks.append(
                    asyncio.to_thread(
                        evaluate_custom_metric,
                        request.query,
                        request.response,
                        request.context,
                        metric_config.name,
                        metric_config.definition,
                        metric_config.grading_criteria
                    )
                )
                task_labels.append(f"custom_{metric_config.name}")
        
        # Run all evaluations in parallel
        print(f"Running {len(tasks)} evaluation tasks in parallel...")
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        ragas_results = {}
        judge_results = {}
        custom_results = {}
        
        for i, (result, label) in enumerate(zip(results, task_labels)):
            if isinstance(result, Exception):
                print(f"Error in {label} evaluation: {result}")
                continue
                
            if label == "ragas":
                ragas_results = result
            elif label == "llm_judge":
                judge_results = result
            elif label.startswith("custom_"):
                metric_name = label.replace("custom_", "")
                custom_results[metric_name] = result.get("score", 0.0)
        
        # Merge results
        combined_metrics = {**ragas_results, **judge_results, **custom_results}

        # Convert NaN values to 0.0 for JSON serialization
        import math
        clean_results = {}
        for key, value in combined_metrics.items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                if math.isnan(value) or math.isinf(value):
                    print(f"Warning: Metric {key} returned invalid value ({value}), setting to 0.0")
                    clean_results[key] = 0.0
                else:
                    clean_results[key] = float(value)
            else:
                print(f"Warning: Metric {key} is not a number ({type(value)}), skipping.")
        
        # Update existing record or create new one
        if request.evaluation_id:
            # Update existing
            db_result = session.query(db.EvaluationResult).filter(db.EvaluationResult.id == request.evaluation_id).first()
            if db_result:
                db_result.metrics = clean_results
                db_result.evaluation_tokens = request.evaluation_tokens
                # Update total token usage if needed
                if request.evaluation_tokens and db_result.generation_tokens:
                     total_cost = (db_result.generation_tokens.get("total_cost", 0) + 
                                  request.evaluation_tokens.get("total_cost", 0))
                     # We don't strictly need to update a combined field if we store them separately,
                     # but we can update the deprecated token_usage for backward compatibility
                     db_result.token_usage = {
                         "prompt_tokens": db_result.generation_tokens.get("prompt_tokens", 0) + request.evaluation_tokens.get("prompt_tokens", 0),
                         "completion_tokens": db_result.generation_tokens.get("completion_tokens", 0) + request.evaluation_tokens.get("completion_tokens", 0),
                         "total_cost": total_cost
                     }
                session.commit()
                session.refresh(db_result)
                return {"status": "success", "results": clean_results, "id": db_result.id}
        
        # Create new if no ID or ID not found
        db_result = db.create_evaluation_result(session, db.EvaluationResultCreate(
            application_name=request.application_name,
            query=request.query,
            context=request.context,
            response=request.response,
            ground_truth=request.ground_truth,
            metrics=clean_results,
            framework=request.framework,
            latency_ms=request.latency_ms,
            generation_tokens=request.generation_tokens,
            evaluation_tokens=request.evaluation_tokens,
            token_usage=request.token_usage
        ))
        
        return {"status": "success", "results": clean_results, "id": db_result.id}
    except Exception as e:
        import traceback
        print(f"ERROR in evaluation: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

@app.get("/results")
def get_results(session: Session = Depends(db.get_db)):
    results = session.query(db.EvaluationResult).order_by(db.EvaluationResult.timestamp.desc()).all()
    return results

# --- Custom Metrics Endpoints ---

@app.post("/metrics")
def create_metric(metric: db.MetricConfigCreate, session: Session = Depends(db.get_db)):
    try:
        return db.create_metric_config(session, metric)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/metrics")
def get_metrics(session: Session = Depends(db.get_db)):
    return db.get_metric_configs(session)

@app.delete("/metrics/{metric_id}")
def delete_metric(metric_id: int, session: Session = Depends(db.get_db)):
    success = db.delete_metric_config(session, metric_id)
    if not success:
        raise HTTPException(status_code=404, detail="Metric not found")
    return {"status": "success"}

# --- Testset Generation Endpoints ---

class GenerateTestsetRequest(BaseModel):
    collection_name: str
    count: int = 5

@app.post("/testset/generate")
def generate_testset_endpoint(request: GenerateTestsetRequest, session: Session = Depends(db.get_db)):
    try:
        # 1. Get documents from collection
        import chromadb
        client = chromadb.HttpClient(host="chromadb", port=8000)
        collection = client.get_collection(request.collection_name)
        docs = collection.get()['documents']
        
        if not docs:
            raise HTTPException(status_code=400, detail="Collection is empty")
            
        # 2. Generate Testset
        samples = generate_testset(docs, test_size=request.count)
        
        # 3. Save Testset
        testset = db.create_testset(session, db.TestsetCreate(
            name=f"Testset from {request.collection_name}",
            samples=samples
        ))
        
        return {"status": "success", "testset": testset}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/testsets")
def get_testsets_endpoint(session: Session = Depends(db.get_db)):
    return db.get_testsets(session)


@app.get("/config")
def get_config(session: Session = Depends(db.get_db)):
    configs = session.query(db.MetricConfig).all()
    return configs

@app.post("/config")
def update_config(name: str, enabled: bool, session: Session = Depends(db.get_db)):
    config = session.query(db.MetricConfig).filter(db.MetricConfig.name == name).first()
    if not config:
        config = db.MetricConfig(name=name, enabled=enabled)
        session.add(config)
    else:
        config.enabled = enabled
    session.commit()
    return {"status": "success"}

@app.get("/")
def read_root():
    return {"message": "Welcome to the LLM Evaluation Platform API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Settings Endpoints
from services.settings_service import settings_service

@app.get("/settings")
def get_settings():
    return settings_service.get_masked_settings()

@app.post("/settings")
def update_settings(config: Dict[str, Any]):
    settings_service.save_settings(config)
    return {"status": "success"}

# RAG App Endpoints
from services.rag_app_service import ingest_document, query_rag, list_collections, delete_collection

@app.post("/rag/upload")
async def upload_document(
    file: UploadFile = File(...), 
    collection_name: str = Form(None)
):
    try:
        # Default to "demo" if not provided or empty
        target_collection = collection_name if collection_name and collection_name.strip() else "demo"
        
        # Ingest document directly
        result = await ingest_document(file, target_collection)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

class QueryRequest(BaseModel):
    query: str
    collection_name: str = "default"

@app.post("/rag/query")
async def query_document(request: QueryRequest, session: Session = Depends(db.get_db)):
    try:
        import time
        import random
        
        start_time = time.time()
        # 1. Run RAG Query
        rag_result = query_rag(request.query, request.collection_name)
        end_time = time.time()
        latency_ms = (end_time - start_time) * 1000
        
        # Mock token usage for generation (LLM response)
        generation_tokens = {
            "prompt_tokens": len(request.query.split()) + sum(len(c.split()) for c in rag_result["contexts"]),
            "completion_tokens": len(rag_result["answer"].split()),
            "total_cost": 0.0001 * (len(request.query) + len(rag_result["answer"]))
        }
        
        # 2. Store in DB (Unevaluated initially) - Synchronous to get ID
        db_result = db.create_evaluation_result(session, db.EvaluationResultCreate(
            application_name="RAG Playground",
            query=request.query,
            response=rag_result["answer"],
            context=rag_result["contexts"],
            ground_truth=None,
            framework="ragas",
            metrics={},
            latency_ms=latency_ms,
            generation_tokens=generation_tokens,
            evaluation_tokens=None,
            token_usage=generation_tokens
        ))
        
        # 3. Return result with ID so frontend can link to it
        return {
            "answer": rag_result["answer"],
            "contexts": rag_result["contexts"],
            "evaluation_id": db_result.id
        }
    except Exception as e:
        print(f"Error in /rag/query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/rag/collections")
async def get_collections():
    try:
        collections = list_collections()
        return {"collections": collections}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/rag/collections/{name}")
async def remove_collection(name: str):
    try:
        success = delete_collection(name)
        if success:
            return {"status": "success", "message": f"Collection '{name}' deleted"}
        else:
            raise HTTPException(status_code=404, detail=f"Collection '{name}' not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
