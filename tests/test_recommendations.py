from app.ml.recommender import PredictedRecommendation


def test_get_recommendations_user_not_found_returns_404(client):
    response = client.get("/recommendations/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_get_recommendations_active_model_not_found_returns_404(client, user_factory):
    user = user_factory("alice")

    response = client.get(f"/recommendations/users/{user.id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Active model not found"


def test_get_recommendations_success_and_log_created(
    client,
    db_session,
    monkeypatch,
    user_factory,
    movie_factory,
    rating_factory,
    active_model_factory,
):
    user = user_factory("alice")
    watched_movie = movie_factory("Watched Movie", "Drama", 2001)
    candidate_1 = movie_factory("Candidate 1", "Sci-Fi", 2010)
    candidate_2 = movie_factory("Candidate 2", "Comedy", 2011)
    rating_factory(user.id, watched_movie.id, 4.5)
    active_model_factory(model_version="svd-v1", artifact_path="fake_model.pkl")

    def fake_recommend_for_user(model_path, user_id, candidate_movie_ids, top_n):
        assert model_path == "fake_model.pkl"
        assert user_id == user.id
        assert watched_movie.id not in candidate_movie_ids
        assert set(candidate_movie_ids) == {candidate_1.id, candidate_2.id}
        assert top_n == 2
        return [
            PredictedRecommendation(movie_id=candidate_2.id, predicted_score=4.95),
            PredictedRecommendation(movie_id=candidate_1.id, predicted_score=4.80),
        ]

    monkeypatch.setattr(
        "app.services.recommendation_service.recommend_for_user",
        fake_recommend_for_user,
    )

    response = client.get(f"/recommendations/users/{user.id}?limit=2")

    assert response.status_code == 200
    data = response.json()
    assert data["user_id"] == user.id
    assert data["model_version"] == "svd-v1"
    assert len(data["recommendations"]) == 2
    assert data["recommendations"][0]["movie_id"] == candidate_2.id
    assert data["recommendations"][0]["title"] == "Candidate 2"
    assert data["recommendations"][0]["predicted_score"] == 4.95

    from app.db.models import RecommendationLog

    logs = db_session.query(RecommendationLog).all()
    assert len(logs) == 1
    assert logs[0].user_id == user.id
    assert logs[0].model_version == "svd-v1"


def test_get_recommendations_limit_validation(client, user_factory, active_model_factory):
    user = user_factory("alice")
    active_model_factory(model_version="svd-v1")

    response = client.get(f"/recommendations/users/{user.id}?limit=0")

    assert response.status_code == 422
