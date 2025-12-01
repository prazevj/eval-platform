import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from db import SessionLocal, EvaluationResult, init_db
from datetime import datetime, timedelta
import random

init_db()
session = SessionLocal()

# Clear existing
session.query(EvaluationResult).delete()
session.commit()

# Add mock data with realistic distributed values
mock_data = [
    {
        'query': 'What is the capital of France?',
        'response': 'The capital of France is Paris.',
        'context': ['Paris is the capital and most populous city of France.'],
        'ground_truth': 'Paris',
        'metrics': {'faithfulness': 0.98, 'answer_relevancy': 0.95, 'answer_correctness': 0.97, 'context_precision': 0.92},
        'latency_ms': 234.7,
    },
    {
        'query': 'Explain quantum entanglement.',
        'response': 'Quantum entanglement is a phenomenon where particles become correlated in ways that cannot be explained by classical physics.',
        'context': ['Quantum entanglement is a physical phenomenon that occurs when particles interact in ways such that the quantum state of each particle cannot be described independently.'],
        'ground_truth': 'A phenomenon where particles interact and share states.',
        'metrics': {'faithfulness': 0.82, 'answer_relevancy': 0.88, 'context_precision': 0.79, 'context_recall': 0.85},
        'latency_ms': 1156.3,
    },
    {
        'query': 'How do I reset my password?',
        'response': 'Go to settings and click reset.',
        'context': ['To reset your password, navigate to the user settings page, select the Security tab, and click on the Reset Password button.'],
        'ground_truth': 'Navigate to settings > Security > Reset Password.',
        'metrics': {'faithfulness': 0.65, 'answer_relevancy': 0.71, 'context_recall': 0.45, 'answer_correctness': 0.58},
        'latency_ms': 182.5,
    },
    {
        'query': 'What are the benefits of microservices architecture?',
        'response': 'Microservices offer scalability, independent deployment, technology diversity, fault isolation, and easier maintenance through modular design.',
        'context': ['Microservices architecture structures an application as a collection of loosely coupled services, which implement business capabilities.'],
        'ground_truth': 'Scalability, modularity, independent deployment, fault isolation.',
        'metrics': {'faithfulness': 0.91, 'answer_relevancy': 0.94, 'context_precision': 0.88, 'answer_correctness': 0.89},
        'latency_ms': 567.2,
    },
    {
        'query': 'How does HTTPS encryption work?',
        'response': 'HTTPS uses SSL/TLS protocols to encrypt data transmitted between client and server.',
        'context': ['HTTPS (Hypertext Transfer Protocol Secure) is an extension of HTTP that uses encryption for secure communication over a computer network.'],
        'ground_truth': 'Uses SSL/TLS for encrypted client-server communication.',
        'metrics': {'faithfulness': 0.87, 'answer_relevancy': 0.92, 'context_recall': 0.81, 'answer_correctness': 0.85},
        'latency_ms': 389.1,
    },
    {
        'query': 'What is the difference between AI and ML?',
        'response': 'AI is the broader concept of machines being able to carry out tasks in a way that we would consider smart, while ML is a subset of AI that focuses on the ability of machines to learn from data.',
        'context': ['Artificial Intelligence (AI) is the simulation of human intelligence by machines. Machine Learning (ML) is a subset of AI that enables systems to learn and improve from experience without being explicitly programmed.'],
        'ground_truth': 'AI is the broader field; ML is a subset focused on learning from data.',
        'metrics': {'faithfulness': 0.95, 'answer_relevancy': 0.97, 'context_precision': 0.93, 'context_recall': 0.91, 'answer_correctness': 0.96},
        'latency_ms': 723.8,
    },
    {
        'query': 'How to optimize database queries?',
        'response': 'Use indexes and caching.',
        'context': ['Database query optimization involves creating proper indexes, using query caching, avoiding N+1 queries, normalizing tables, using EXPLAIN PLAN, and optimizing JOIN operations.'],
        'ground_truth': 'Use indexes, caching, avoid N+1 queries, normalize tables, optimize JOINs.',
        'metrics': {'faithfulness': 0.58, 'answer_relevancy': 0.61, 'context_recall': 0.42, 'answer_correctness': 0.53},
        'latency_ms': 145.9,
    },
    {
        'query': 'What are REST API best practices?',
        'response': 'Use proper HTTP methods, versioning, stateless design, consistent naming, proper status codes, and comprehensive documentation.',
        'context': ['REST API best practices include using standard HTTP methods, implementing versioning, maintaining stateless communication, using consistent resource naming, returning appropriate status codes, and providing clear documentation.'],
        'ground_truth': 'HTTP methods, versioning, stateless, naming conventions, status codes, documentation.',
        'metrics': {'faithfulness': 0.94, 'answer_relevancy': 0.96, 'context_precision': 0.90, 'context_recall': 0.92, 'answer_correctness': 0.93},
        'latency_ms': 412.6,
    },
]

for data in mock_data:
    query_tokens = len(data['query'].split()) * 4
    response_tokens = len(data['response'].split()) * 4
    context_tokens = sum(len(ctx.split()) for ctx in data['context']) * 4
    
    generation_tokens = {
        'prompt_tokens': query_tokens + context_tokens,
        'completion_tokens': response_tokens,
        'total_cost': (query_tokens + context_tokens) * 0.000001 + response_tokens * 0.000002
    }
    
    eval_prompt_tokens = context_tokens + response_tokens + 100
    eval_completion_tokens = 50
    evaluation_tokens = {
        'prompt_tokens': eval_prompt_tokens,
        'completion_tokens': eval_completion_tokens,
        'total_cost': eval_prompt_tokens * 0.000001 + eval_completion_tokens * 0.000002
    }
    
    result = EvaluationResult(
        application_name='Mock App',
        query=data['query'],
        context=data['context'],
        response=data['response'],
        ground_truth=data.get('ground_truth', ''),
        metrics=data.get('metrics', {}),
        framework='ragas',
        timestamp=datetime.utcnow() - timedelta(hours=random.randint(0, 48)),
        latency_ms=data.get('latency_ms', random.uniform(100, 500)),
        generation_tokens=generation_tokens,
        evaluation_tokens=evaluation_tokens,
        token_usage=generation_tokens
    )
    session.add(result)

session.commit()
print(f'Successfully added {len(mock_data)} mock evaluation records!')
session.close()
