from pathlib import Path

from app.db.models import Movie, Rating, User
from app.ml.artifacts import load_metadata_file
from app.ml.trainer import train_and_save_model


def test_train_and_save_model_creates_model_and_metadata_files(db_session, monkeypatch, tmp_path):
    user_1 = User(username="user_1")
    user_2 = User(username="user_2")
    movie_1 = Movie(title="Movie 1", genres="Drama", release_year=2001)
    movie_2 = Movie(title="Movie 2", genres="Comedy", release_year=2002)
    movie_3 = Movie(title="Movie 3", genres="Sci-Fi", release_year=2003)

    db_session.add_all([user_1, user_2, movie_1, movie_2, movie_3])
    db_session.commit()

    ratings = [
        Rating(user_id=user_1.id, movie_id=movie_1.id, rating=4.0),
        Rating(user_id=user_1.id, movie_id=movie_2.id, rating=3.5),
        Rating(user_id=user_2.id, movie_id=movie_1.id, rating=4.5),
        Rating(user_id=user_2.id, movie_id=movie_3.id, rating=5.0),
    ]
    db_session.add_all(ratings)
    db_session.commit()

    models_dir = tmp_path / "models"
    metadata_dir = tmp_path / "metadata"

    monkeypatch.setattr("app.ml.artifacts.ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr("app.ml.artifacts.MODELS_DIR", models_dir)
    monkeypatch.setattr("app.ml.artifacts.METADATA_DIR", metadata_dir)

    result = train_and_save_model(
        db=db_session,
        model_version="svd-test",
        test_size=0.25,
        random_state=42,
        n_factors=5,
        n_epochs=2,
        lr_all=0.005,
        reg_all=0.02,
    )

    assert result.model_version == "svd-test"
    assert result.train_ratings_count == 4
    assert result.rmse >= 0
    assert result.mae >= 0
    assert Path(result.model_path).exists()

    metadata_path = metadata_dir / "metadata_svd-test.json"
    assert metadata_path.exists()

    metadata = load_metadata_file(metadata_path)
    assert metadata["model_version"] == "svd-test"
    assert metadata["train_ratings_count"] == 4
    assert metadata["test_size"] == 0.25


def test_train_and_save_model_requires_at_least_three_ratings(db_session):
    user = User(username="user_1")
    movie_1 = Movie(title="Movie 1", genres="Drama", release_year=2001)
    movie_2 = Movie(title="Movie 2", genres="Comedy", release_year=2002)

    db_session.add_all([user, movie_1, movie_2])
    db_session.commit()

    db_session.add_all(
        [
            Rating(user_id=user.id, movie_id=movie_1.id, rating=4.0),
            Rating(user_id=user.id, movie_id=movie_2.id, rating=3.5),
        ]
    )
    db_session.commit()

    import pytest

    with pytest.raises(ValueError, match="At least 3 ratings are required"):
        train_and_save_model(db=db_session, model_version="svd-test")
