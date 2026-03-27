def test_create_model_metadata_success(client):
    payload = {
        "model_name": "surprise_svd",
        "model_version": "svd-v1",
        "artifact_path": "artifacts/models/recommender_svd-v1.pkl",
        "train_rows": 100,
        "n_users": 10,
        "n_movies": 20,
        "rmse": 0.873,
        "is_active": True,
    }

    response = client.post("/model-metadata/", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["model_version"] == "svd-v1"
    assert data["is_active"] is True


def test_create_model_metadata_duplicate_version_returns_400(client, active_model_factory):
    active_model_factory(model_version="svd-v1")

    response = client.post(
        "/model-metadata/",
        json={
            "model_name": "surprise_svd",
            "model_version": "svd-v1",
            "artifact_path": "artifacts/models/recommender_svd-v1.pkl",
            "train_rows": 100,
            "n_users": 10,
            "n_movies": 20,
            "rmse": 0.873,
            "is_active": True,
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Model version already exists"


def test_list_model_metadata_returns_all(client, active_model_factory):
    active_model_factory(model_version="svd-v1", is_active=True)
    active_model_factory(model_version="svd-v2", is_active=False)

    response = client.get("/model-metadata/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert {item["model_version"] for item in data} == {"svd-v1", "svd-v2"}


def test_get_active_model_metadata_success(client, active_model_factory):
    active_model_factory(model_version="svd-v1", is_active=True)

    response = client.get("/model-metadata/active")

    assert response.status_code == 200
    assert response.json()["model_version"] == "svd-v1"


def test_get_active_model_metadata_not_found_returns_404(client):
    response = client.get("/model-metadata/active")

    assert response.status_code == 404
    assert response.json()["detail"] == "Active model not found"


def test_get_model_metadata_by_version_success(client, active_model_factory):
    active_model_factory(model_version="svd-v1")

    response = client.get("/model-metadata/svd-v1")

    assert response.status_code == 200
    assert response.json()["model_version"] == "svd-v1"


def test_create_new_active_model_deactivates_previous_one(client, db_session, active_model_factory):
    first_model = active_model_factory(model_version="svd-v1", is_active=True)

    response = client.post(
        "/model-metadata/",
        json={
            "model_name": "surprise_svd",
            "model_version": "svd-v2",
            "artifact_path": "artifacts/models/recommender_svd-v2.pkl",
            "train_rows": 200,
            "n_users": 30,
            "n_movies": 40,
            "rmse": 0.812,
            "is_active": True,
        },
    )

    assert response.status_code == 200

    db_session.refresh(first_model)
    assert first_model.is_active is False
    assert response.json()["model_version"] == "svd-v2"
    assert response.json()["is_active"] is True
