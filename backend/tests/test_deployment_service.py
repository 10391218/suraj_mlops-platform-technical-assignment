import pytest
from app.schemas.requests import (
    ModelCreate, 
    ModelVersionCreate, 
    ModelVersionApprove,
    DeploymentRequest,
    DeploymentRetry,
    DeploymentRollback
)
from app.services.model_service import ModelService
from app.services.deployment_service import DeploymentService
from app.models.entities import DeploymentStatus, LifecycleStage


@pytest.fixture
def approved_model_version(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    approve_data = ModelVersionApprove(approved_by="test_user")
    approved_version = ModelService.approve_version(db, version.id, approve_data)
    
    update_data = {"stage": LifecycleStage.APPROVED}
    ModelService.update_version_stage(db, version.id, type('obj', (object,), update_data)())
    
    return sample_model_data["id"], sample_version_data["version"]


def test_create_deployment(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="staging",
        metadata={"trigger": "test"}
    )
    
    deployment, is_duplicate = DeploymentService.create_deployment(db, deployment_req)
    
    assert deployment.model_id == model_id
    assert deployment.environment == "staging"
    assert deployment.status == DeploymentStatus.REQUESTED
    assert is_duplicate is False


def test_create_deployment_unapproved_model(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    ModelService.create_version(db, sample_model_data["id"], version_create)
    
    deployment_req = DeploymentRequest(
        model_id=sample_model_data["id"],
        version=sample_version_data["version"],
        environment="production",
    )
    
    with pytest.raises(ValueError, match="not approved"):
        DeploymentService.create_deployment(db, deployment_req)


def test_deployment_idempotency(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="staging",
        metadata={"trigger": "test"}
    )
    
    deployment1, is_dup1 = DeploymentService.create_deployment(db, deployment_req)
    deployment2, is_dup2 = DeploymentService.create_deployment(db, deployment_req)
    
    assert deployment1.id == deployment2.id
    assert is_dup1 is False
    assert is_dup2 is True


def test_prevent_unapproved_production_deployment(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    approve_data = ModelVersionApprove(approved_by="test_user")
    ModelService.approve_version(db, version.id, approve_data)
    
    deployment_req = DeploymentRequest(
        model_id=sample_model_data["id"],
        version=sample_version_data["version"],
        environment="production",
    )
    
    with pytest.raises(ValueError):
        DeploymentService.create_deployment(db, deployment_req)


def test_retry_failed_deployment(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="staging",
    )
    
    deployment, _ = DeploymentService.create_deployment(db, deployment_req)
    
    DeploymentService.update_deployment_status(
        db, deployment.id, DeploymentStatus.FAILED, "Test error"
    )
    
    retry_data = DeploymentRetry()
    retried = DeploymentService.retry_deployment(db, deployment.id, retry_data)
    
    assert retried.status == DeploymentStatus.REQUESTED
    assert retried.retry_count == 1
    assert retried.error_message is None


def test_retry_count_limit(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="staging",
    )
    
    deployment, _ = DeploymentService.create_deployment(db, deployment_req)
    
    for _ in range(3):
        DeploymentService.update_deployment_status(
            db, deployment.id, DeploymentStatus.FAILED, "Test error"
        )
        retry_data = DeploymentRetry()
        deployment = DeploymentService.retry_deployment(db, deployment.id, retry_data)
    
    with pytest.raises(ValueError, match="Maximum retry attempts"):
        DeploymentService.retry_deployment(db, deployment.id, DeploymentRetry())


def test_rollback_production_deployment(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="production",
    )
    
    deployment, _ = DeploymentService.create_deployment(db, deployment_req)
    
    DeploymentService.simulate_deployment(db, deployment.id, should_fail=False)
    
    rollback_data = DeploymentRollback()
    
    with pytest.raises(ValueError, match="No previous version"):
        DeploymentService.rollback_deployment(db, deployment.id, rollback_data)


def test_cannot_rollback_failed_deployment(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="production",
    )
    
    deployment, _ = DeploymentService.create_deployment(db, deployment_req)
    
    DeploymentService.update_deployment_status(
        db, deployment.id, DeploymentStatus.FAILED, "Test error"
    )
    
    rollback_data = DeploymentRollback()
    
    with pytest.raises(ValueError, match="only rollback successful deployments"):
        DeploymentService.rollback_deployment(db, deployment.id, rollback_data)


def test_simulate_deployment_success(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="staging",
    )
    
    deployment, _ = DeploymentService.create_deployment(db, deployment_req)
    
    simulated = DeploymentService.simulate_deployment(db, deployment.id, should_fail=False)
    
    assert simulated.status == DeploymentStatus.SUCCEEDED
    assert simulated.completed_at is not None


def test_simulate_deployment_failure(db, approved_model_version):
    model_id, version = approved_model_version
    
    deployment_req = DeploymentRequest(
        model_id=model_id,
        version=version,
        environment="staging",
    )
    
    deployment, _ = DeploymentService.create_deployment(db, deployment_req)
    
    simulated = DeploymentService.simulate_deployment(db, deployment.id, should_fail=True)
    
    assert simulated.status == DeploymentStatus.FAILED
    assert simulated.error_message == "Simulated deployment failure"
