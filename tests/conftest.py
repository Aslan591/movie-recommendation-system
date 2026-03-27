import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.dependencies import get_db
from app.db.models import Base, Movie, ModelMetadata, Rating, RecommendationLog, User
from app.main import app


SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db_session():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture()
def user_factory(db_session):
    def _create_user(username: str = "test_user") -> User:
        user = User(username=username)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return _create_user


@pytest.fixture()
def movie_factory(db_session):
    def _create_movie(
        title: str = "Test Movie",
        genres: str | None = "Drama",
        release_year: int | None = 2000,
    ) -> Movie:
        movie = Movie(title=title, genres=genres, release_year=release_year)
        db_session.add(movie)
        db_session.commit()
        db_session.refresh(movie)
        return movie

    return _create_movie


@pytest.fixture()
def rating_factory(db_session):
    def _create_rating(user_id: int, movie_id: int, rating_value: float = 4.0) -> Rating:
        rating = Rating(user_id=user_id, movie_id=movie_id, rating=rating_value)
        db_session.add(rating)
        db_session.commit()
        db_session.refresh(rating)
        return rating

    return _create_rating


@pytest.fixture()
def active_model_factory(db_session):
    def _create_model(
        model_version: str = "svd-test-v1",
        artifact_path: str = "artifacts/models/recommender_test.pkl",
        is_active: bool = True,
    ) -> ModelMetadata:
        model = ModelMetadata(
            model_name="surprise_svd",
            model_version=model_version,
            artifact_path=artifact_path,
            train_rows=100,
            n_users=10,
            n_movies=20,
            rmse=0.95,
            is_active=is_active,
        )
        db_session.add(model)
        db_session.commit()
        db_session.refresh(model)
        return model

    return _create_model


@pytest.fixture()
def recommendation_log_factory(db_session):
    def _create_log(
        user_id: int,
        model_version: str = "svd-test-v1",
        recommendations_payload: list[dict] | None = None,
    ) -> RecommendationLog:
        payload = recommendations_payload or [
            {"movie_id": 1, "title": "Test Movie", "predicted_score": 4.8}
        ]
        log = RecommendationLog(
            user_id=user_id,
            model_version=model_version,
            recommendations_json=json.dumps(payload),
        )
        db_session.add(log)
        db_session.commit()
        db_session.refresh(log)
        return log

    return _create_log
