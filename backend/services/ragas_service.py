from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
    answer_correctness,
)
from datasets import Dataset
import os

# Ensure OpenAI key is set in environment for RAGAS to work
# os.environ["OPENAI_API_KEY"] = "..." 

import nest_asyncio
nest_asyncio.apply()

from services.settings_service import settings_service
from services.rag_app_service import get_embeddings

def run_ragas_evaluation(query: str, contexts: list[str], answer: str, ground_truth: str = None, requested_ragas_metrics: list[str] = None):
    import asyncio
    from functools import wraps
    
    print(f"[RAGAS] Starting evaluation for query: {query[:50]}...")
    print(f"[RAGAS] Requested metrics: {requested_ragas_metrics}")
    
    # Initialize Models based on Active Provider
    try:
        # Use the active LLM from settings (Groq, Google, etc.)
        eval_llm = settings_service.get_llm_client()
        
        # Use the shared embeddings (with fallback)
        eval_embeddings = get_embeddings()
        
        print(f"[RAGAS] Models initialized. LLM: {type(eval_llm).__name__}, Embeddings: {type(eval_embeddings).__name__}")
    except Exception as e:
        print(f"[RAGAS] ERROR initializing models: {e}")
        return {
            'faithfulness': 0.0,
            'answer_relevancy': 0.0,
            'error': str(e)
        }
    except Exception as e:
        print(f"[RAGAS] ERROR initializing models: {e}")
        raise
    
    data = {
        'question': [query],
        'contexts': [contexts],
        'answer': [answer],
    }
    
    # Build metrics list based on requested metrics
    metrics = []
    metric_map = {
        'faithfulness': faithfulness,
        'answer_relevancy': answer_relevancy,
        'context_precision': context_precision,
        'context_recall': context_recall,
        'answer_correctness': answer_correctness
    }
    
    # Only include ground-truth-dependent metrics if we have meaningful ground truth
    has_valid_ground_truth = ground_truth and ground_truth.strip() and ground_truth.strip().upper() not in ["N/A", "NA", "NONE", ""]
    
    # If no metrics requested, use defaults
    if not requested_ragas_metrics:
        requested_ragas_metrics = ['faithfulness', 'answer_relevancy']
    
    # Add requested metrics to list
    for metric_name in requested_ragas_metrics:
        if metric_name in metric_map:
            # Check if this metric needs ground truth
            if metric_name in ['context_precision', 'context_recall', 'answer_correctness']:
                if has_valid_ground_truth:
                    metrics.append(metric_map[metric_name])
                else:
                    print(f"[RAGAS] Skipping {metric_name} - requires valid ground truth")
            else:
                metrics.append(metric_map[metric_name])
    
    # Add ground truth to data if we have it
    if has_valid_ground_truth:
        data['ground_truth'] = [ground_truth]
    
    print(f"[RAGAS] Using {len(metrics)} metrics: {[m.name for m in metrics]}")

    dataset = Dataset.from_dict(data)
    
    try:
        print("[RAGAS] Starting evaluation...")
        results = evaluate(
            dataset=dataset,
            metrics=metrics,
            llm=eval_llm,
            embeddings=eval_embeddings,
            raise_exceptions=False  # Don't crash on individual metric failures
        )
        print(f"[RAGAS] Evaluation complete! Raw results type: {type(results)}")
        
        # Convert RAGAS EvaluationResult to dict
        if hasattr(results, 'to_pandas'):
            # Convert to pandas then extract first row as dict
            df = results.to_pandas()
            results_dict = df.iloc[0].to_dict()
            print(f"[RAGAS] Converted to dict: {results_dict}")
            return results_dict
        elif hasattr(results, '__dict__'):
            # Direct attribute access
            results_dict = {k: v for k, v in results.__dict__.items() if not k.startswith('_')}
            print(f"[RAGAS] Extracted from object: {results_dict}")
            return results_dict
        else:
            print(f"[RAGAS] WARNING: Unexpected result type, returning as-is")
            return results
            
    except Exception as e:
        print(f"[RAGAS] Evaluation failed: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        # Return default scores instead of crashing  
        return {
            'faithfulness': 0.0,
            'answer_relevancy': 0.0,
            'context_precision': 0.0 if ground_truth else None,
            'context_recall': 0.0 if ground_truth else None,
            'answer_correctness': 0.0 if ground_truth else None
        }

def evaluate_custom_metric(query: str, response: str, context: list[str], metric_name: str, definition: str, grading_criteria: str):
    """
    Evaluates a custom metric using LLM-as-a-Judge with user-defined criteria.
    """
    try:
        llm = settings_service.get_llm_client()
        
        prompt = f"""
        You are an expert evaluator. Your task is to evaluate the quality of a response based on a specific metric.
        
        Metric Name: {metric_name}
        Definition: {definition}
        Grading Criteria: {grading_criteria}
        
        Query: {query}
        Response: {response}
        Context: {context}
        
        Evaluate the response based ONLY on the above criteria.
        Return a score between 0.0 and 1.0, and a brief reason.
        
        Format your response as JSON:
        {{
            "score": 0.8,
            "reason": "The response meets..."
        }}
        """
        
        result = llm.invoke(prompt)
        content = result.content
        
        # Parse JSON from content (handle potential markdown blocks)
        import json
        import re
        
        # Extract JSON block if present
        json_match = re.search(r'\{.*\}', content, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            return json.loads(json_str)
        else:
            # Fallback parsing
            return {"score": 0.0, "reason": "Failed to parse LLM response"}
            
    except Exception as e:
        print(f"Error evaluating custom metric: {e}")
        return {"score": 0.0, "reason": str(e)}

def generate_testset(documents: list[str], test_size: int = 5):
    """
    Generates a synthetic testset from documents using RAGAS TestsetGenerator.
    Compatible with ragas 0.3.x API.
    """
    try:
        # ragas 0.3.x imports
        from ragas.testset import TestsetGenerator
        from langchain.docstore.document import Document
        
        print(f"[TESTSET] Starting generation with {len(documents)} documents, size={test_size}")
        
        # Convert strings to LangChain Documents
        docs = [Document(page_content=d) for d in documents]
        print(f"[TESTSET] Converted to {len(docs)} LangChain documents")
        
        # Get LLM and embeddings
        llm = settings_service.get_llm_client()
        embeddings = get_embeddings()
        print(f"[TESTSET] LLM: {type(llm).__name__}, Embeddings: {type(embeddings).__name__}")
        
        # Initialize generator with ragas 0.3.x API
        print("[TESTSET] Initializing TestsetGenerator (ragas 0.3.x)...")
        generator = TestsetGenerator(
            llm=llm,
            embedding_model=embeddings
        )
        
        # Generate testset (ragas 0.3.x uses default_query_distribution internally)
        print("[TESTSET] Generating samples...")
        testset = generator.generate_with_langchain_docs(
            docs,
            testset_size=test_size  # Note: parameter is 'testset_size' in ragas 0.3.x
        )
        print("[TESTSET] Generation complete!")
        
        # Convert to dict
        result = testset.to_pandas().to_dict(orient="records")
        print(f"[TESTSET] Generated {len(result)} samples")
        return result
        
    except Exception as e:
        print(f"[TESTSET] Error generating testset: {e}")
        import traceback
        traceback.print_exc()
        raise e
