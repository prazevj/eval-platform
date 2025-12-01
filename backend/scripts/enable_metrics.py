"""Enable evaluation metrics in the database"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import chromadb

import db

db.init_db()
session = next(db.get_db())

# Enable key RAGAS metrics
metrics_to_enable = ["faithfulness", "answer_relevancy", "context_recall"]

for metric_name in metrics_to_enable:
    metric = session.query(db.MetricConfig).filter(db.MetricConfig.name == metric_name).first()
    if metric:
        metric.enabled = True
        print(f"Enabled metric: {metric_name}")
    else:
        print(f"Metric not found: {metric_name}")

session.commit()

print("\n=== Current Metric Status ===")
all_metrics = db.get_metric_configs(session)
for metric in all_metrics:
    status = "✓ Enabled" if metric.enabled else "✗ Disabled"
    print(f"{status}: {metric.name} ({metric.type})")
