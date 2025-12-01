import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from db import SessionLocal, MetricConfig

session = SessionLocal()

# Add LLM Judge metrics to database
llm_judge_metrics = [
    {
        "name": "accuracy",
        "type": "builtin",
        "framework": "llm_judge",
        "description": "Does the response correctly answer the query using the context?",
        "enabled": False
    },
    {
        "name": "coherence",
        "type": "builtin",
        "framework": "llm_judge",
        "description": "Is the response well-structured, clear, and easy to understand?",
        "enabled": False
    },
    {
        "name": "relevance",
        "type": "builtin",
        "framework": "llm_judge",
        "description": "Is the response directly relevant to the user's query?",
        "enabled": False
    },
    {
        "name": "judge_score",
        "type": "builtin",
        "framework": "llm_judge",
        "description": "Average score of accuracy, coherence, and relevance",
        "enabled": False
    }
]

for metric_data in llm_judge_metrics:
    # Check if metric already exists
    existing = session.query(MetricConfig).filter(MetricConfig.name == metric_data["name"]).first()
    if not existing:
        metric = MetricConfig(**metric_data)
        session.add(metric)
        print(f"Added metric: {metric_data['name']}")
    else:
        print(f"Metric {metric_data['name']} already exists")

session.commit()
print("LLM Judge metrics added to database!")
session.close()
