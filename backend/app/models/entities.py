from datetime import datetime
from enum import Enum
from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Float, Integer, JSON
from sqlalchemy.orm import relationship
from app.db.database import Base


class LifecycleStage(str, Enum):
    DRAFT = "DRAFT"
    VALIDATED = "VALIDATED"
    APPROVED = "APPROVED"
    STAGING = "STAGING"
    PRODUCTION = "PRODUCTION"
    ARCHIVED = "ARCHIVED"


class DeploymentStatus(str, Enum):
    REQUESTED = "REQUESTED"
    VALIDATING = "VALIDATING"
    DEPLOYING = "DEPLOYING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


class Model(Base):
    __tablename__ = "models"
    
    id = Column(String, primary_key=True, index=True)
    name = Column(String, index=True)
    owner = Column(String)
    framework = Column(String)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    versions = relationship("ModelVersion", back_populates="model", cascade="all, delete-orphan")
    deployments = relationship("Deployment", back_populates="model", cascade="all, delete-orphan")


class ModelVersion(Base):
    __tablename__ = "model_versions"
    
    id = Column(String, primary_key=True, index=True)
    model_id = Column(String, ForeignKey("models.id"), index=True)
    version = Column(String, index=True)
    stage = Column(String, default=LifecycleStage.DRAFT)
    approved = Column(Boolean, default=False)
    artifact_uri = Column(String)
    training_data_uri = Column(String, nullable=True)
    metrics = Column(JSON, nullable=True)
    tags = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    approved_at = Column(DateTime, nullable=True)
    approved_by = Column(String, nullable=True)
    
    model = relationship("Model", back_populates="versions")
    deployments = relationship("Deployment", back_populates="version")


class Deployment(Base):
    __tablename__ = "deployments"
    
    id = Column(String, primary_key=True, index=True)
    model_id = Column(String, ForeignKey("models.id"), index=True)
    version_id = Column(String, ForeignKey("model_versions.id"), index=True)
    environment = Column(String, index=True)
    status = Column(String, default=DeploymentStatus.REQUESTED)
    requested_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(String, nullable=True)
    retry_count = Column(Integer, default=0)
    previous_version_id = Column(String, nullable=True)
    rollback_from_deployment_id = Column(String, nullable=True)
    metadata = Column(JSON, default=dict)
    
    model = relationship("Model", back_populates="deployments")
    version = relationship("ModelVersion", back_populates="deployments")


class MonitoringMetrics(Base):
    __tablename__ = "monitoring_metrics"
    
    id = Column(String, primary_key=True, index=True)
    model_id = Column(String, ForeignKey("models.id"), index=True)
    version_id = Column(String, ForeignKey("model_versions.id"), index=True)
    environment = Column(String, index=True)
    latency_ms = Column(Float, nullable=True)
    throughput = Column(Float, nullable=True)
    error_rate = Column(Float, nullable=True)
    quality_score = Column(Float, nullable=True)
    drift_score = Column(Float, nullable=True)
    availability = Column(Float, nullable=True)
    last_inference = Column(DateTime, nullable=True)
    monitoring_status = Column(String, default="healthy")
    recorded_at = Column(DateTime, default=datetime.utcnow)
