from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.requests import ModelCreate, ModelVersionCreate, ModelVersionApprove, ModelVersionUpdate
from app.schemas.responses import ModelResponse, ModelVersionResponse, ErrorResponse
from app.services.model_service import ModelService

router = APIRouter(prefix="/models", tags=["models"])


@router.post("", response_model=ModelResponse)
def create_model(model_create: ModelCreate, db: Session = Depends(get_db)):
    try:
        model = ModelService.create_model(db, model_create)
        return model
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("", response_model=List[ModelResponse])
def list_models(skip: int = Query(0, ge=0), limit: int = Query(100, ge=1, le=1000), db: Session = Depends(get_db)):
    models = ModelService.get_all_models(db, skip=skip, limit=limit)
    return models


@router.get("/{model_id}", response_model=ModelResponse)
def get_model(model_id: str, db: Session = Depends(get_db)):
    model = ModelService.get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    return model


@router.post("/{model_id}/versions", response_model=ModelVersionResponse)
def create_version(model_id: str, version_create: ModelVersionCreate, db: Session = Depends(get_db)):
    try:
        version = ModelService.create_version(db, model_id, version_create)
        return version
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{model_id}/versions", response_model=List[ModelVersionResponse])
def list_versions(model_id: str, db: Session = Depends(get_db)):
    model = ModelService.get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
    
    versions = ModelService.get_versions_by_model(db, model_id)
    return versions


@router.post("/{model_id}/versions/{version_id}/approve", response_model=ModelVersionResponse)
def approve_version(model_id: str, version_id: str, approve_data: ModelVersionApprove, db: Session = Depends(get_db)):
    try:
        version = ModelService.approve_version(db, version_id, approve_data)
        return version
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.patch("/{model_id}/versions/{version_id}", response_model=ModelVersionResponse)
def update_version_stage(model_id: str, version_id: str, update_data: ModelVersionUpdate, db: Session = Depends(get_db)):
    try:
        version = ModelService.update_version_stage(db, version_id, update_data)
        return version
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")
