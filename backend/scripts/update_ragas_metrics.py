import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from db import SessionLocal, MetricConfig

session = SessionLocal()

ragas_metrics = {
    "faithfulness": "Measures factual consistency of the answer with the context",
    "answer_relevancy": "Measures how relevant the answer is to the question",
    "context_precision": "Measures signal-to-noise ratio of retrieved context",
    "context_recall": "Measures if all relevant information was retrieved",
    "answer_correctness": "Measures accuracy of answer compared to ground truth"
}

for name, desc in ragas_metrics.items():
    metric = session.query(MetricConfig).filter(MetricConfig.name == name).first()
    if metric:
        metric.framework = "ragas"
        metric.description = desc
        session.add(metric)
        print(f"Updated {name}")
    else:
        metric = MetricConfig(name=name, type="builtin", framework="ragas", description=desc, enabled=False)
        session.add(metric)
        print(f"Created {name}")

session.commit()
print("RAGAS metrics updated!")
session.close()
