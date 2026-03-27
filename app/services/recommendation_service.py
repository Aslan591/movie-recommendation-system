from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.ml.inference import recommend_for_user
from app.repositories.recommendation_repository import (
    create_recommendation_log,
    get_active_model,
    get_candidate_movies,
    get_movies_by_ids,
    get_rated_movie_ids_by_user_id,
    get_user_by_id,
)
from app.schemas.recommendation import RecommendationItem, RecommendationResponse


def get_recommendations_for_user(
    user_id: int,
    limit: int,
    db: Session,
) -> RecommendationResponse:
    """Generate recommendations for a user and save them to the log."""
    user = get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    active_model = get_active_model(db)
    if active_model is None:
        raise HTTPException(status_code=404, detail="Active model not found")

    rated_movie_ids = get_rated_movie_ids_by_user_id(db, user_id)

    candidate_movies = get_candidate_movies(
        db=db,
        rated_movie_ids=rated_movie_ids,
    )
    candidate_movie_ids = [movie.id for movie in candidate_movies]

    predicted_recommendations = recommend_for_user(
        model_path=active_model.artifact_path,
        user_id=user_id,
        candidate_movie_ids=candidate_movie_ids,
        top_n=limit,
    )

    recommended_movie_ids = [
        item.movie_id for item in predicted_recommendations
    ]
    recommended_movies = get_movies_by_ids(db, recommended_movie_ids)
    movies_by_id = {movie.id: movie for movie in recommended_movies}

    recommendations: list[RecommendationItem] = []
    for predicted_item in predicted_recommendations:
        movie = movies_by_id.get(predicted_item.movie_id)
        if movie is None:
            continue

        recommendations.append(
            RecommendationItem(
                movie_id=movie.id,
                title=movie.title,
                genres=movie.genres,
                release_year=movie.release_year,
                predicted_score=predicted_item.predicted_score,
            )
        )

    log_payload = [
        {
            "movie_id": item.movie_id,
            "title": item.title,
            "genres": item.genres,
            "release_year": item.release_year,
            "predicted_score": item.predicted_score,
        }
        for item in recommendations
    ]

    create_recommendation_log(
        db=db,
        user_id=user_id,
        model_version=active_model.model_version,
        recommendations_payload=log_payload,
    )

    return RecommendationResponse(
        user_id=user_id,
        model_version=active_model.model_version,
        recommendations=recommendations,
    )