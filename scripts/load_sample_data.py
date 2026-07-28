import json
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.entities import Model, ModelVersion, Deployment, MonitoringMetrics, LifecycleStage, DeploymentStatus
from app.db.database import SessionLocal
from uuid import uuid4


def load_sample_data():
    db = SessionLocal()

    existing_model = db.query(Model).filter(Model.id == "pump-failure-predictor").first()
    if existing_model:
        print("Sample data already loaded")
        db.close()
        return

    model1 = Model(
        id="pump-failure-predictor",
        name="Pump Failure Predictor",
        owner="Reliability AI Team",
        framework="scikit-learn",
        description="Predicts pump failures in industrial plants"
    )
    db.add(model1)
    db.flush()

    version1_1 = ModelVersion(
        id="pump-failure-predictor-1.0.0",
        model_id="pump-failure-predictor",
        version="1.0.0",
        stage=LifecycleStage.ARCHIVED,
        approved=True,
        artifact_uri="s3://models/pump/1.0.0",
        training_data_uri="s3://training-data/pump/v1",
        tags={"env": "production", "team": "reliability"},
        approved_by="alice@company.com",
        approved_at=datetime.utcnow()
    )
    db.add(version1_1)
    db.flush()

    version1_2 = ModelVersion(
        id="pump-failure-predictor-2.0.0",
        model_id="pump-failure-predictor",
        version="2.0.0",
        stage=LifecycleStage.PRODUCTION,
        approved=True,
        artifact_uri="s3://models/pump/2.0.0",
        training_data_uri="s3://training-data/pump/v2",
        tags={"env": "production", "team": "reliability", "improved": "true"},
        approved_by="bob@company.com",
        approved_at=datetime.utcnow()
    )
    db.add(version1_2)
    db.flush()

    model2 = Model(
        id="compressor-anomaly-detector",
        name="Compressor Anomaly Detector",
        owner="Condition Monitoring Team",
        framework="pytorch",
        description="Detects anomalies in compressor operation"
    )
    db.add(model2)
    db.flush()

    version2_1 = ModelVersion(
        id="compressor-anomaly-detector-1.0.0",
        model_id="compressor-anomaly-detector",
        version="1.0.0",
        stage=LifecycleStage.PRODUCTION,
        approved=True,
        artifact_uri="s3://models/compressor/1.0.0",
        training_data_uri="s3://training-data/compressor/v1",
        tags={"env": "production"},
        approved_by="charlie@company.com",
        approved_at=datetime.utcnow()
    )
    db.add(version2_1)
    db.flush()

    version2_2 = ModelVersion(
        id="compressor-anomaly-detector-1.1.0",
        model_id="compressor-anomaly-detector",
        version="1.1.0",
        stage=LifecycleStage.VALIDATED,
        approved=False,
        artifact_uri="s3://models/compressor/1.1.0",
        training_data_uri="s3://training-data/compressor/v1.1"
    )
    db.add(version2_2)
    db.flush()

    deployment1 = Deployment(
        id="dep-001",
        model_id="pump-failure-predictor",
        version_id=version1_2.id,
        environment="production",
        status=DeploymentStatus.SUCCEEDED,
        requested_at=datetime.utcnow(),
        completed_at=datetime.utcnow(),
        retry_count=0
    )
    db.add(deployment1)
    db.flush()

    deployment2 = Deployment(
        id="dep-002",
        model_id="compressor-anomaly-detector",
        version_id=version2_1.id,
        environment="production",
        status=DeploymentStatus.SUCCEEDED,
        requested_at=datetime.utcnow(),
        completed_at=datetime.utcnow(),
        retry_count=0
    )
    db.add(deployment2)
    db.flush()

    metrics1 = MonitoringMetrics(
        id=f"metrics-{uuid4().hex[:12]}",
        model_id="pump-failure-predictor",
        version_id=version1_2.id,
        environment="production",
        latency_ms=45.2,
        throughput=1250.0,
        error_rate=0.002,
        quality_score=0.92,
        drift_score=0.08,
        availability=0.9999,
        last_inference=datetime.utcnow(),
        monitoring_status="healthy"
    )
    db.add(metrics1)

    metrics2 = MonitoringMetrics(
        id=f"metrics-{uuid4().hex[:12]}",
        model_id="compressor-anomaly-detector",
        version_id=version2_1.id,
        environment="production",
        latency_ms=32.5,
        throughput=890.0,
        error_rate=0.001,
        quality_score=0.95,
        drift_score=0.05,
        availability=0.9998,
        last_inference=datetime.utcnow(),
        monitoring_status="healthy"
    )
    db.add(metrics2)

    db.commit()
    print("Sample data loaded successfully")
    db.close()


if __name__ == "__main__":
    load_sample_data()
