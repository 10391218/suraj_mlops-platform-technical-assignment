from datetime import datetime
from typing import Optional, Dict, List, Any
from pydantic import BaseModel, Field
from app.models.entities import LifecycleStage, DeploymentStatus


class ModelCreate(BaseModel):
    id: str
    name: str
    owner: str
    framework: str
    description: Optional[str] = None


class ModelVersionCreate(BaseModel):
    version: str
    artifact_uri: str
    training_data_uri: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None


class ModelVersionApprove(BaseModel):
    approved_by: str


class ModelVersionUpdate(BaseModel):
    stage: str
    approved_by: Optional[str] = None


class DeploymentRequest(BaseModel):
    model_id: str
    version: str
    environment: str
    metadata: Optional[Dict[str, Any]] = None


class DeploymentRetry(BaseModel):
    metadata: Optional[Dict[str, Any]] = None


class DeploymentRollback(BaseModel):
    rollback_to_version: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class MonitoringMetricsUpdate(BaseModel):
    latency_ms: Optional[float] = None
    throughput: Optional[float] = None
    error_rate: Optional[float] = None
    quality_score: Optional[float] = None
    drift_score: Optional[float] = None
    availability: Optional[float] = None
    last_inference: Optional[datetime] = None
    monitoring_status: Optional[str] = None
