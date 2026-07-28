from datetime import datetime
from typing import Optional, List
from uuid import uuid4
from sqlalchemy.orm import Session
from app.models.entities import MonitoringMetrics, Model, ModelVersion
from app.schemas.requests import MonitoringMetricsUpdate


class MonitoringService:
    
    @staticmethod
    def update_metrics(db: Session, model_id: str, version_id: str, environment: str, metrics_update: MonitoringMetricsUpdate) -> MonitoringMetrics:
        model = db.query(Model).filter(Model.id == model_id).first()
        if not model:
            raise ValueError(f"Model {model_id} not found")
        
        version = db.query(ModelVersion).filter(ModelVersion.id == version_id).first()
        if not version:
            raise ValueError(f"Version {version_id} not found")
        
        existing_metrics = db.query(MonitoringMetrics).filter(
            MonitoringMetrics.model_id == model_id,
            MonitoringMetrics.version_id == version_id,
            MonitoringMetrics.environment == environment
        ).order_by(MonitoringMetrics.recorded_at.desc()).first()
        
        if existing_metrics:
            if metrics_update.latency_ms is not None:
                existing_metrics.latency_ms = metrics_update.latency_ms
            if metrics_update.throughput is not None:
                existing_metrics.throughput = metrics_update.throughput
            if metrics_update.error_rate is not None:
                existing_metrics.error_rate = metrics_update.error_rate
            if metrics_update.quality_score is not None:
                existing_metrics.quality_score = metrics_update.quality_score
            if metrics_update.drift_score is not None:
                existing_metrics.drift_score = metrics_update.drift_score
            if metrics_update.availability is not None:
                existing_metrics.availability = metrics_update.availability
            if metrics_update.last_inference is not None:
                existing_metrics.last_inference = metrics_update.last_inference
            if metrics_update.monitoring_status is not None:
                existing_metrics.monitoring_status = metrics_update.monitoring_status
            
            existing_metrics.recorded_at = datetime.utcnow()
            db.commit()
            db.refresh(existing_metrics)
            return existing_metrics
        
        new_metrics = MonitoringMetrics(
            id=f"metrics-{uuid4().hex[:12]}",
            model_id=model_id,
            version_id=version_id,
            environment=environment,
            latency_ms=metrics_update.latency_ms,
            throughput=metrics_update.throughput,
            error_rate=metrics_update.error_rate,
            quality_score=metrics_update.quality_score,
            drift_score=metrics_update.drift_score,
            availability=metrics_update.availability,
            last_inference=metrics_update.last_inference,
            monitoring_status=metrics_update.monitoring_status or "healthy"
        )
        
        db.add(new_metrics)
        db.commit()
        db.refresh(new_metrics)
        return new_metrics
    
    @staticmethod
    def get_metrics(db: Session, model_id: str, version_id: str, environment: str) -> Optional[MonitoringMetrics]:
        return db.query(MonitoringMetrics).filter(
            MonitoringMetrics.model_id == model_id,
            MonitoringMetrics.version_id == version_id,
            MonitoringMetrics.environment == environment
        ).order_by(MonitoringMetrics.recorded_at.desc()).first()
    
    @staticmethod
    def get_model_metrics(db: Session, model_id: str) -> List[MonitoringMetrics]:
        return db.query(MonitoringMetrics).filter(
            MonitoringMetrics.model_id == model_id
        ).order_by(MonitoringMetrics.recorded_at.desc()).all()
