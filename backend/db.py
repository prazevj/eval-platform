from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from pydantic import BaseModel
from typing import List, Dict, Optional, Any

import os

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./eval_platform.db")

engine = create_engine(
    SQLALCHEMY_DATABASE_URL
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    application_name = Column(String, index=True)
    query = Column(String)
    context = Column(JSON) # List of strings
    response = Column(String)
    ground_truth = Column(String, nullable=True)
    metrics = Column(JSON) # Dictionary of metric name -> score
    framework = Column(String) # "ragas" or "deepeval"
    latency_ms = Column(Float, nullable=True)
    generation_tokens = Column(JSON, nullable=True) # {prompt_tokens, completion_tokens, total_cost} for LLM generation
    evaluation_tokens = Column(JSON, nullable=True) # {prompt_tokens, completion_tokens, total_cost} for evaluation metrics
    token_usage = Column(JSON, nullable=True) # DEPRECATED: kept for backward compatibility

class MetricConfig(Base):
    __tablename__ = "metric_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    type = Column(String, default="builtin") # "builtin" or "custom"
    definition = Column(String, nullable=True) # For custom metrics
    grading_criteria = Column(String, nullable=True) # For custom metrics
    enabled = Column(Boolean, default=True)
    framework = Column(String) # "ragas" or "deepeval"
    description = Column(String, nullable=True)

class Testset(Base):
    __tablename__ = "testsets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    samples = Column(JSON) # List of {question, context, ground_truth, ...}

class EvaluationResultCreate(BaseModel):
    application_name: str
    query: str
    context: List[str]
    response: str
    ground_truth: Optional[str] = None
    metrics: Dict[str, float]
    framework: str
    latency_ms: Optional[float] = None
    generation_tokens: Optional[Dict[str, float]] = None
    evaluation_tokens: Optional[Dict[str, float]] = None
    token_usage: Optional[Dict[str, float]] = None  # DEPRECATED

class MetricConfigCreate(BaseModel):
    name: str
    type: str = "custom"
    definition: str
    grading_criteria: str
    framework: str = "ragas"
    description: Optional[str] = None

class TestsetCreate(BaseModel):
    name: str
    samples: List[Dict[str, Any]]

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_evaluation_result(db: Session, result: EvaluationResultCreate):
    db_result = EvaluationResult(
        application_name=result.application_name,
        query=result.query,
        context=result.context,
        response=result.response,
        ground_truth=result.ground_truth,
        metrics=result.metrics,
        framework=result.framework,
        timestamp=datetime.utcnow(),
        latency_ms=result.latency_ms,
        generation_tokens=result.generation_tokens,
        evaluation_tokens=result.evaluation_tokens,
        token_usage=result.token_usage  # Keep for backward compatibility
    )
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    return db_result

def create_metric_config(db: Session, metric: MetricConfigCreate):
    db_metric = MetricConfig(
        name=metric.name,
        type=metric.type,
        definition=metric.definition,
        grading_criteria=metric.grading_criteria,
        framework=metric.framework,
        description=metric.description,
        enabled=True
    )
    db.add(db_metric)
    db.commit()
    db.refresh(db_metric)
    return db_metric

def get_metric_configs(db: Session):
    return db.query(MetricConfig).all()

def delete_metric_config(db: Session, metric_id: int):
    metric = db.query(MetricConfig).filter(MetricConfig.id == metric_id).first()
    if metric:
        db.delete(metric)
        db.commit()
        return True
    return False

def create_testset(db: Session, testset: TestsetCreate):
    db_testset = Testset(
        name=testset.name,
        samples=testset.samples,
        created_at=datetime.utcnow()
    )
    db.add(db_testset)
    db.commit()
    db.refresh(db_testset)
    return db_testset

def get_testsets(db: Session):
    return db.query(Testset).all()
