import pytest
from app.schemas.requests import ModelCreate, ModelVersionCreate, ModelVersionApprove, ModelVersionUpdate
from app.services.model_service import ModelService
from app.models.entities import LifecycleStage


def test_create_model(db, sample_model_data):
    model_create = ModelCreate(**sample_model_data)
    model = ModelService.create_model(db, model_create)
    
    assert model.id == sample_model_data["id"]
    assert model.name == sample_model_data["name"]
    assert model.owner == sample_model_data["owner"]
    assert model.framework == sample_model_data["framework"]


def test_get_model(db, sample_model_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    retrieved_model = ModelService.get_model(db, sample_model_data["id"])
    assert retrieved_model is not None
    assert retrieved_model.id == sample_model_data["id"]


def test_get_nonexistent_model(db):
    model = ModelService.get_model(db, "nonexistent")
    assert model is None


def test_create_version(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    assert version.version == sample_version_data["version"]
    assert version.artifact_uri == sample_version_data["artifact_uri"]
    assert version.stage == LifecycleStage.DRAFT


def test_create_duplicate_version(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    ModelService.create_version(db, sample_model_data["id"], version_create)
    
    with pytest.raises(ValueError, match="already exists"):
        ModelService.create_version(db, sample_model_data["id"], version_create)


def test_approve_version(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    approve_data = ModelVersionApprove(approved_by="test_user")
    approved_version = ModelService.approve_version(db, version.id, approve_data)
    
    assert approved_version.approved is True
    assert approved_version.approved_by == "test_user"
    assert approved_version.stage == LifecycleStage.VALIDATED


def test_approve_already_approved_version(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    approve_data = ModelVersionApprove(approved_by="test_user")
    ModelService.approve_version(db, version.id, approve_data)
    
    with pytest.raises(ValueError, match="already approved"):
        ModelService.approve_version(db, version.id, approve_data)


def test_update_version_stage(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    update_data = ModelVersionUpdate(stage=LifecycleStage.VALIDATED)
    updated_version = ModelService.update_version_stage(db, version.id, update_data)
    
    assert updated_version.stage == LifecycleStage.VALIDATED


def test_invalid_stage_transition(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    version_create = ModelVersionCreate(**sample_version_data)
    version = ModelService.create_version(db, sample_model_data["id"], version_create)
    
    update_data = ModelVersionUpdate(stage=LifecycleStage.PRODUCTION)
    
    with pytest.raises(ValueError, match="Invalid transition"):
        ModelService.update_version_stage(db, version.id, update_data)


def test_get_all_models(db, sample_model_data):
    for i in range(3):
        data = sample_model_data.copy()
        data["id"] = f"model-{i}"
        data["name"] = f"Model {i}"
        ModelService.create_model(db, ModelCreate(**data))
    
    models = ModelService.get_all_models(db)
    assert len(models) == 3


def test_get_versions_by_model(db, sample_model_data, sample_version_data):
    model_create = ModelCreate(**sample_model_data)
    ModelService.create_model(db, model_create)
    
    for i in range(2):
        data = sample_version_data.copy()
        data["version"] = f"1.{i}.0"
        version_create = ModelVersionCreate(**data)
        ModelService.create_version(db, sample_model_data["id"], version_create)
    
    versions = ModelService.get_versions_by_model(db, sample_model_data["id"])
    assert len(versions) == 2
