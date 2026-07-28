def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "timestamp" in data


def test_create_model(client, sample_model_data):
    response = client.post("/api/v1/models", json=sample_model_data)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_model_data["id"]
    assert data["name"] == sample_model_data["name"]


def test_list_models(client, sample_model_data):
    client.post("/api/v1/models", json=sample_model_data)
    
    response = client.get("/api/v1/models")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert any(m["id"] == sample_model_data["id"] for m in data)


def test_get_model(client, sample_model_data):
    client.post("/api/v1/models", json=sample_model_data)
    
    response = client.get(f"/api/v1/models/{sample_model_data['id']}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_model_data["id"]


def test_get_nonexistent_model(client):
    response = client.get("/api/v1/models/nonexistent")
    assert response.status_code == 404


def test_create_version(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    
    response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["version"] == sample_version_data["version"]
    assert data["stage"] == "DRAFT"


def test_list_versions(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    
    response = client.get(f"/api/v1/models/{sample_model_data['id']}/versions")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["version"] == sample_version_data["version"]


def test_approve_version(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    version_response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    version_id = version_response.json()["id"]
    
    response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}/approve",
        json={"approved_by": "test_user"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["approved"] is True
    assert data["approved_by"] == "test_user"


def test_create_deployment_unapproved_fails(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    
    deployment_data = {
        "model_id": sample_model_data["id"],
        "version": sample_version_data["version"],
        "environment": "production"
    }
    
    response = client.post("/api/v1/deployments", json=deployment_data)
    assert response.status_code == 400


def test_create_deployment_approved_succeeds(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    version_response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    version_id = version_response.json()["id"]
    
    client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}/approve",
        json={"approved_by": "test_user"}
    )
    
    client.patch(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}",
        json={"stage": "APPROVED"}
    )
    
    deployment_data = {
        "model_id": sample_model_data["id"],
        "version": sample_version_data["version"],
        "environment": "staging"
    }
    
    response = client.post("/api/v1/deployments", json=deployment_data)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "REQUESTED"


def test_list_deployments(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    version_response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    version_id = version_response.json()["id"]
    
    client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}/approve",
        json={"approved_by": "test_user"}
    )
    
    client.patch(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}",
        json={"stage": "APPROVED"}
    )
    
    deployment_data = {
        "model_id": sample_model_data["id"],
        "version": sample_version_data["version"],
        "environment": "staging"
    }
    
    client.post("/api/v1/deployments", json=deployment_data)
    
    response = client.get("/api/v1/deployments")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0


def test_get_deployment(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    version_response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    version_id = version_response.json()["id"]
    
    client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}/approve",
        json={"approved_by": "test_user"}
    )
    
    client.patch(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}",
        json={"stage": "APPROVED"}
    )
    
    deployment_data = {
        "model_id": sample_model_data["id"],
        "version": sample_version_data["version"],
        "environment": "staging"
    }
    
    deployment_response = client.post("/api/v1/deployments", json=deployment_data)
    deployment_id = deployment_response.json()["id"]
    
    response = client.get(f"/api/v1/deployments/{deployment_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == deployment_id


def test_simulate_deployment(client, sample_model_data, sample_version_data):
    client.post("/api/v1/models", json=sample_model_data)
    version_response = client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions",
        json=sample_version_data
    )
    version_id = version_response.json()["id"]
    
    client.post(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}/approve",
        json={"approved_by": "test_user"}
    )
    
    client.patch(
        f"/api/v1/models/{sample_model_data['id']}/versions/{version_id}",
        json={"stage": "APPROVED"}
    )
    
    deployment_data = {
        "model_id": sample_model_data["id"],
        "version": sample_version_data["version"],
        "environment": "staging"
    }
    
    deployment_response = client.post("/api/v1/deployments", json=deployment_data)
    deployment_id = deployment_response.json()["id"]
    
    response = client.post(f"/api/v1/deployments/{deployment_id}/simulate?should_fail=false")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "SUCCEEDED"
