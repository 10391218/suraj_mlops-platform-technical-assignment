import hashlib
import json
from datetime import datetime
from typing import List, Optional, Tuple
from uuid import uuid4
from sqlalchemy.orm import Session
from app.models.entities import (
    Deployment, 
    DeploymentStatus, 
    ModelVersion, 
    LifecycleStage,
    Model,
    MonitoringMetrics
)
from app.schemas.requests import (
    DeploymentRequest, 
    DeploymentRetry, 
    DeploymentRollback
)


class DeploymentService:
    
    @staticmethod
    def _generate_idempotency_key(model_id: str, version: str, environment: str) -> str:
        key = f"{model_id}:{version}:{environment}"
        return hashlib.sha256(key.encode()).hexdigest()
    
    @staticmethod
    def create_deployment(db: Session, deployment_req: DeploymentRequest) -> Tuple[Deployment, bool]:
        model = db.query(Model).filter(Model.id == deployment_req.model_id).first()
        if not model:
            raise ValueError(f"Model {deployment_req.model_id} not found")
        
        version = db.query(ModelVersion).filter(
            ModelVersion.model_id == deployment_req.model_id,
            ModelVersion.version == deployment_req.version
        ).first()
        if not version:
            raise ValueError(f"Version {deployment_req.version} not found for model {deployment_req.model_id}")
        
        if not version.approved:
            raise ValueError(f"Version {deployment_req.version} is not approved")
        
        if deployment_req.environment == "production" and version.stage != LifecycleStage.APPROVED:
            raise ValueError(f"Cannot deploy to production - version stage is {version.stage}, must be APPROVED")
        
        idempotency_key = DeploymentService._generate_idempotency_key(
            deployment_req.model_id, 
            deployment_req.version, 
            deployment_req.environment
        )
        
        existing_deployment = db.query(Deployment).filter(
            Deployment.model_id == deployment_req.model_id,
            Deployment.version_id == version.id,
            Deployment.environment == deployment_req.environment,
            Deployment.status.in_([DeploymentStatus.REQUESTED, DeploymentStatus.VALIDATING, DeploymentStatus.DEPLOYING, DeploymentStatus.SUCCEEDED])
        ).order_by(Deployment.requested_at.desc()).first()
        
        if existing_deployment:
            return existing_deployment, True
        
        deployment_id = f"dep-{uuid4().hex[:12]}"
        
        previous_version = db.query(ModelVersion).filter(
            ModelVersion.model_id == deployment_req.model_id,
            ModelVersion.stage == LifecycleStage.PRODUCTION
        ).order_by(ModelVersion.created_at.desc()).first()
        
        new_deployment = Deployment(
            id=deployment_id,
            model_id=deployment_req.model_id,
            version_id=version.id,
            environment=deployment_req.environment,
            status=DeploymentStatus.REQUESTED,
            previous_version_id=previous_version.id if previous_version else None,
            metadata=deployment_req.metadata or {}
        )
        
        db.add(new_deployment)
        db.commit()
        db.refresh(new_deployment)
        
        return new_deployment, False
    
    @staticmethod
    def get_deployment(db: Session, deployment_id: str) -> Optional[Deployment]:
        return db.query(Deployment).filter(Deployment.id == deployment_id).first()
    
    @staticmethod
    def get_deployments(db: Session, model_id: Optional[str] = None, environment: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[Deployment]:
        query = db.query(Deployment)
        
        if model_id:
            query = query.filter(Deployment.model_id == model_id)
        if environment:
            query = query.filter(Deployment.environment == environment)
        
        return query.order_by(Deployment.requested_at.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def update_deployment_status(db: Session, deployment_id: str, new_status: DeploymentStatus, error_message: Optional[str] = None) -> Deployment:
        deployment = DeploymentService.get_deployment(db, deployment_id)
        if not deployment:
            raise ValueError(f"Deployment {deployment_id} not found")
        
        deployment.status = new_status.value
        
        if new_status == DeploymentStatus.DEPLOYING and not deployment.started_at:
            deployment.started_at = datetime.utcnow()
        
        if new_status in [DeploymentStatus.SUCCEEDED, DeploymentStatus.FAILED, DeploymentStatus.ROLLED_BACK]:
            deployment.completed_at = datetime.utcnow()
        
        if error_message:
            deployment.error_message = error_message
        
        db.commit()
        db.refresh(deployment)
        return deployment
    
    @staticmethod
    def retry_deployment(db: Session, deployment_id: str, retry_data: DeploymentRetry) -> Deployment:
        deployment = DeploymentService.get_deployment(db, deployment_id)
        if not deployment:
            raise ValueError(f"Deployment {deployment_id} not found")
        
        if deployment.status != DeploymentStatus.FAILED:
            raise ValueError(f"Cannot retry deployment with status {deployment.status}")
        
        if deployment.retry_count >= 3:
            raise ValueError("Maximum retry attempts reached")
        
        deployment.status = DeploymentStatus.REQUESTED
        deployment.retry_count += 1
        deployment.error_message = None
        deployment.started_at = None
        deployment.completed_at = None
        
        if retry_data.metadata:
            deployment.metadata.update(retry_data.metadata)
        
        db.commit()
        db.refresh(deployment)
        return deployment
    
    @staticmethod
    def rollback_deployment(db: Session, deployment_id: str, rollback_data: DeploymentRollback) -> Deployment:
        deployment = DeploymentService.get_deployment(db, deployment_id)
        if not deployment:
            raise ValueError(f"Deployment {deployment_id} not found")
        
        if deployment.status != DeploymentStatus.SUCCEEDED:
            raise ValueError(f"Can only rollback successful deployments, current status: {deployment.status}")
        
        if deployment.environment != "production":
            raise ValueError(f"Can only rollback production deployments")
        
        if not deployment.previous_version_id:
            raise ValueError("No previous version available for rollback")
        
        new_deployment_id = f"dep-{uuid4().hex[:12]}"
        
        rollback_deployment = Deployment(
            id=new_deployment_id,
            model_id=deployment.model_id,
            version_id=deployment.previous_version_id,
            environment=deployment.environment,
            status=DeploymentStatus.DEPLOYING,
            rollback_from_deployment_id=deployment_id,
            metadata=rollback_data.metadata or {}
        )
        
        db.add(rollback_deployment)
        
        deployment.status = DeploymentStatus.ROLLED_BACK
        deployment.completed_at = datetime.utcnow()
        
        db.commit()
        db.refresh(deployment)
        db.refresh(rollback_deployment)
        
        rollback_deployment.status = DeploymentStatus.SUCCEEDED
        rollback_deployment.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(rollback_deployment)
        
        return rollback_deployment
    
    @staticmethod
    def simulate_deployment(db: Session, deployment_id: str, should_fail: bool = False) -> Deployment:
        deployment = DeploymentService.get_deployment(db, deployment_id)
        if not deployment:
            raise ValueError(f"Deployment {deployment_id} not found")
        
        deployment.status = DeploymentStatus.VALIDATING
        db.commit()
        
        deployment.status = DeploymentStatus.DEPLOYING
        deployment.started_at = datetime.utcnow()
        db.commit()
        
        if should_fail:
            deployment.status = DeploymentStatus.FAILED
            deployment.error_message = "Simulated deployment failure"
            deployment.completed_at = datetime.utcnow()
        else:
            deployment.status = DeploymentStatus.SUCCEEDED
            deployment.completed_at = datetime.utcnow()
            
            version = db.query(ModelVersion).filter(ModelVersion.id == deployment.version_id).first()
            if version:
                version.stage = LifecycleStage.PRODUCTION
        
        db.commit()
        db.refresh(deployment)
        return deployment
