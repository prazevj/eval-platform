import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from db import SessionLocal, EvaluationResult

s = SessionLocal()
results = s.query(EvaluationResult).all()
print(f'Total entries: {len(results)}')
for r in results:
    print(f'  ID: {r.id}, App: {r.application_name}, Query: {r.query[:50]}...')
s.close()
