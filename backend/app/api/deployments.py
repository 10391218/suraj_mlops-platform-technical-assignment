from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.requests import DeploymentRequest, DeploymentRetry, DeploymentRollback, MonitoringMetricsUpdate
from app.schemas.responses import DeploymentResponse, MonitoringMetricsResponse
from app.services.deployment_service import DeploymentService
from app.services.monitoring_service import MonitoringService

router = APIRouter(prefix="/deployments", tags=["deployments"])


@router.post("", response_model=DeploymentResponse)
def create_deployment(deployment_req: DeploymentRequest, db: Session = Depends(get_db)):
    try:
        deployment, is_duplicate = DeploymentService.create_deployment(db, deployment_req)
        return deployment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("", response_model=List[DeploymentResponse])
def list_deployments(
    model_id: str = Query(None),
    environment: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    deployments = DeploymentService.get_deployments(db, model_id=model_id, environment=environment, skip=skip, limit=limit)
    return deployments


@router.get("/{deployment_id}", response_model=DeploymentResponse)
def get_deployment(deployment_id: str, db: Session = Depends(get_db)):
    deployment = DeploymentService.get_deployment(db, deployment_id)
    if not deployment:
        raise HTTPException(status_code=404, detail=f"Deployment {deployment_id} not found")
    return deployment


@router.post("/{deployment_id}/retry", response_model=DeploymentResponse)
def retry_deployment(deployment_id: str, retry_data: DeploymentRetry, db: Session = Depends(get_db)):
    try:
        deployment = DeploymentService.retry_deployment(db, deployment_id, retry_data)
        return deployment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{deployment_id}/rollback", response_model=DeploymentResponse)
def rollback_deployment(deployment_id: str, rollback_data: DeploymentRollback, db: Session = Depends(get_db)):
    try:
        new_deployment = DeploymentService.rollback_deployment(db, deployment_id, rollback_data)
        return new_deployment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/{deployment_id}/simulate")
def simulate_deployment(deployment_id: str, should_fail: bool = Query(False), db: Session = Depends(get_db)):
    try:
        deployment = DeploymentService.simulate_deployment(db, deployment_id, should_fail=should_fail)
        return deployment
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/metrics/{model_id}/{version_id}", response_model=MonitoringMetricsResponse)
def update_metrics(
    model_id: str,
    version_id: str,
    environment: str = Query("production"),
    metrics_update: MonitoringMetricsUpdate = None,
    db: Session = Depends(get_db)
):
    try:
        if metrics_update is None:
            metrics_update = MonitoringMetricsUpdate()
        metrics = MonitoringService.update_metrics(db, model_id, version_id, environment, metrics_update)
        return metrics
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/metrics/{model_id}/{version_id}", response_model=MonitoringMetricsResponse)
def get_metrics(
    model_id: str,
    version_id: str,
    environment: str = Query("production"),
    db: Session = Depends(get_db)
):
    try:
        metrics = MonitoringService.get_metrics(db, model_id, version_id, environment)
        if not metrics:
            raise HTTPException(status_code=404, detail="Metrics not found")
        return metrics
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")
