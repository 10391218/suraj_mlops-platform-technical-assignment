import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.db.database import Base, get_db
from main import app


SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def sample_model_data():
    return {
        "id": "test-model",
        "name": "Test Model",
        "owner": "Test Team",
        "framework": "scikit-learn",
        "description": "A test model"
    }


@pytest.fixture
def sample_version_data():
    return {
        "version": "1.0.0",
        "artifact_uri": "s3://models/test/1.0.0",
        "training_data_uri": "s3://training-data/test",
        "tags": {"env": "test", "team": "test-team"}
    }
