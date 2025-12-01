import requests
import time
import random

import os

API_URL = os.getenv("API_URL", "http://localhost:8000/evaluate")

samples = [
    {
        "query": "What is the capital of France?",
        "context": ["Paris is the capital and most populous city of France."],
        "response": "The capital of France is Paris.",
        "ground_truth": "Paris"
    },
    {
        "query": "Who wrote Romeo and Juliet?",
        "context": ["Romeo and Juliet is a tragedy written by William Shakespeare early in his career."],
        "response": "William Shakespeare wrote Romeo and Juliet.",
        "ground_truth": "William Shakespeare"
    },
    {
        "query": "What is the speed of light?",
        "context": ["The speed of light in vacuum, commonly denoted c, is a universal physical constant exactly equal to 299,792,458 metres per second."],
        "response": "The speed of light is about 300,000 km/s.",
        "ground_truth": "299,792,458 m/s"
    },
    {
        "query": "What is the boiling point of water?",
        "context": ["Water boils at 100 degrees Celsius at sea level."],
        "response": "Water boils at 212 degrees Fahrenheit.",
        "ground_truth": "100 degrees Celsius"
    }
]

def run_sample_evaluations():
    print("Waiting for backend to be ready...")
    # Simple wait loop to ensure backend is up (though docker depends_on helps)
    time.sleep(5) 
    
    print("Starting sample evaluations...")
    for sample in samples:
        # Use RAGAS framework only
        framework = "ragas"
        
        payload = {
            "query": sample["query"],
            "context": sample["context"],
            "response": sample["response"],
            "ground_truth": sample["ground_truth"],
            "framework": framework,
            "application_name": "Sample RAG App"
        }
        
        max_retries = 5
        for attempt in range(max_retries):
            try:
                print(f"Evaluating: {sample['query']} using {framework} (Attempt {attempt+1}/{max_retries})...")
                response = requests.post(API_URL, json=payload, timeout=30)
                response.raise_for_status()
                print(f"Success! Result ID: {response.json().get('id')}")
                break # Success, move to next sample
            except Exception as e:
                print(f"Error evaluating sample: {e}")
                if attempt < max_retries - 1:
                    print("Retrying in 5 seconds...")
                    time.sleep(5)
                else:
                    print("Max retries reached. Moving to next sample.")
        
        time.sleep(2)

if __name__ == "__main__":
    run_sample_evaluations()
