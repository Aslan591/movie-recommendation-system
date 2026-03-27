def test_create_user_success(client):
    response = client.post("/users/", json={"username": "alice"})

    assert response.status_code == 200
    data = response.json()
    assert data["id"] > 0
    assert data["username"] == "alice"
    assert "created_at" in data


def test_create_user_duplicate_username_returns_400(client, user_factory):
    user_factory("alice")

    response = client.post("/users/", json={"username": "alice"})

    assert response.status_code == 400
    assert response.json()["detail"] == "Username already exists"


def test_get_user_by_id_success(client, user_factory):
    user = user_factory("bob")

    response = client.get(f"/users/{user.id}")

    assert response.status_code == 200
    assert response.json()["username"] == "bob"


def test_get_user_by_id_not_found_returns_404(client):
    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
