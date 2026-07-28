from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from sqlalchemy.orm import Session
from app.models.entities import Model, ModelVersion, LifecycleStage
from app.schemas.requests import ModelCreate, ModelVersionCreate, ModelVersionApprove, ModelVersionUpdate


class ModelService:
    
    @staticmethod
    def create_model(db: Session, model_create: ModelCreate) -> Model:
        db_model = Model(
            id=model_create.id,
            name=model_create.name,
            owner=model_create.owner,
            framework=model_create.framework,
            description=model_create.description,
        )
        db.add(db_model)
        db.commit()
        db.refresh(db_model)
        return db_model
    
    @staticmethod
    def get_model(db: Session, model_id: str) -> Optional[Model]:
        return db.query(Model).filter(Model.id == model_id).first()
    
    @staticmethod
    def get_all_models(db: Session, skip: int = 0, limit: int = 100) -> List[Model]:
        return db.query(Model).offset(skip).limit(limit).all()
    
    @staticmethod
    def create_version(db: Session, model_id: str, version_create: ModelVersionCreate) -> ModelVersion:
        model = ModelService.get_model(db, model_id)
        if not model:
            raise ValueError(f"Model {model_id} not found")
        
        version_id = f"{model_id}-{version_create.version}"
        
        existing = db.query(ModelVersion).filter(
            ModelVersion.model_id == model_id,
            ModelVersion.version == version_create.version
        ).first()
        
        if existing:
            raise ValueError(f"Version {version_create.version} already exists for model {model_id}")
        
        db_version = ModelVersion(
            id=version_id,
            model_id=model_id,
            version=version_create.version,
            artifact_uri=version_create.artifact_uri,
            training_data_uri=version_create.training_data_uri,
            tags=version_create.tags or {},
            stage=LifecycleStage.DRAFT,
        )
        db.add(db_version)
        db.commit()
        db.refresh(db_version)
        return db_version
    
    @staticmethod
    def get_version(db: Session, version_id: str) -> Optional[ModelVersion]:
        return db.query(ModelVersion).filter(ModelVersion.id == version_id).first()
    
    @staticmethod
    def get_versions_by_model(db: Session, model_id: str) -> List[ModelVersion]:
        return db.query(ModelVersion).filter(ModelVersion.model_id == model_id).all()
    
    @staticmethod
    def approve_version(db: Session, version_id: str, approve_data: ModelVersionApprove) -> ModelVersion:
        version = ModelService.get_version(db, version_id)
        if not version:
            raise ValueError(f"Version {version_id} not found")
        
        if version.approved:
            raise ValueError(f"Version {version_id} is already approved")
        
        version.approved = True
        version.approved_by = approve_data.approved_by
        version.approved_at = datetime.utcnow()
        version.stage = LifecycleStage.VALIDATED
        
        db.commit()
        db.refresh(version)
        return version
    
    @staticmethod
    def update_version_stage(db: Session, version_id: str, update_data: ModelVersionUpdate) -> ModelVersion:
        version = ModelService.get_version(db, version_id)
        if not version:
            raise ValueError(f"Version {version_id} not found")
        
        current_stage = LifecycleStage[version.stage]
        new_stage = LifecycleStage[update_data.stage]
        
        valid_transitions = {
            LifecycleStage.DRAFT: [LifecycleStage.VALIDATED, LifecycleStage.ARCHIVED],
            LifecycleStage.VALIDATED: [LifecycleStage.APPROVED, LifecycleStage.ARCHIVED, LifecycleStage.DRAFT],
            LifecycleStage.APPROVED: [LifecycleStage.STAGING, LifecycleStage.ARCHIVED],
            LifecycleStage.STAGING: [LifecycleStage.PRODUCTION, LifecycleStage.APPROVED, LifecycleStage.ARCHIVED],
            LifecycleStage.PRODUCTION: [LifecycleStage.ARCHIVED],
            LifecycleStage.ARCHIVED: [],
        }
        
        if new_stage not in valid_transitions.get(current_stage, []):
            raise ValueError(f"Invalid transition from {current_stage} to {new_stage}")
        
        version.stage = new_stage.value
        db.commit()
        db.refresh(version)
        return version
