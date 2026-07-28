from datetime import datetime
from typing import Optional, Dict, List, Any
from pydantic import BaseModel


class ModelVersionResponse(BaseModel):
    id: str
    model_id: str
    version: str
    stage: str
    approved: bool
    artifact_uri: str
    training_data_uri: Optional[str] = None
    tags: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    approved_at: Optional[datetime] = None
    approved_by: Optional[str] = None
    
    class Config:
        from_attributes = True


class ModelResponse(BaseModel):
    id: str
    name: str
    owner: str
    framework: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    versions: List[ModelVersionResponse] = []
    
    class Config:
        from_attributes = True


class DeploymentResponse(BaseModel):
    id: str
    model_id: str
    version_id: str
    environment: str
    status: str
    requested_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    retry_count: int
    previous_version_id: Optional[str] = None
    rollback_from_deployment_id: Optional[str] = None
    
    class Config:
        from_attributes = True


class MonitoringMetricsResponse(BaseModel):
    id: str
    model_id: str
    version_id: str
    environment: str
    latency_ms: Optional[float] = None
    throughput: Optional[float] = None
    error_rate: Optional[float] = None
    quality_score: Optional[float] = None
    drift_score: Optional[float] = None
    availability: Optional[float] = None
    last_inference: Optional[datetime] = None
    monitoring_status: str
    recorded_at: datetime
    
    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
