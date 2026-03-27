from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from surprise import SVD


@dataclass(slots=True)
class PredictedRecommendation:
    """
    Predicted recommendation item for a single movie.

    Attributes:
        movie_id: Unique movie identifier.
        predicted_score: Predicted user rating for the movie.
    """

    movie_id: int
    predicted_score: float


class MovieRecommender:
    """
    Wrapper around Surprise SVD for movie rating prediction and top-N recommendations.

    This class hides low-level interaction with the Surprise model
    and provides a simpler interface for:
    - training,
    - single rating prediction,
    - top-N recommendation generation.
    """

    def __init__(
        self,
        n_factors: int = 100,
        n_epochs: int = 20,
        lr_all: float = 0.005,
        reg_all: float = 0.02,
        random_state: int = 42,
    ) -> None:
        """
        Initialize the recommender with SVD hyperparameters.

        Args:
            n_factors: Number of latent factors.
            n_epochs: Number of training epochs.
            lr_all: Learning rate for all parameters.
            reg_all: Regularization strength for all parameters.
            random_state: Seed for reproducibility.
        """
        self.model = SVD(
            n_factors=n_factors,
            n_epochs=n_epochs,
            lr_all=lr_all,
            reg_all=reg_all,
            random_state=random_state,
        )
        self.is_trained = False

    def train(self, trainset) -> None:
        """
        Train the recommender model on a Surprise trainset.

        Args:
            trainset: Surprise trainset object prepared from user-item-rating data.
        """
        self.model.fit(trainset)
        self.is_trained = True

    def predict_rating(self, user_id: int, movie_id: int) -> float:
        """
        Predict a rating for a given user and movie.

        Args:
            user_id: User identifier.
            movie_id: Movie identifier.

        Returns:
            Predicted rating as float.

        Raises:
            ValueError: If the model has not been trained yet.
        """
        self._ensure_trained()

        prediction = self.model.predict(user_id, movie_id)
        return float(prediction.est)

    def recommend_top_n(
        self,
        user_id: int,
        candidate_movie_ids: Iterable[int],
        top_n: int = 10,
    ) -> list[PredictedRecommendation]:
        """
        Generate top-N movie recommendations for a user.

        The method scores all candidate movies, sorts them by predicted score
        in descending order, and returns only the best `top_n` results.

        Args:
            user_id: User identifier.
            candidate_movie_ids: Iterable of movie IDs available for recommendation.
            top_n: Number of recommendations to return.

        Returns:
            List of top predicted recommendations.

        Raises:
            ValueError: If the model has not been trained yet.
        """
        self._ensure_trained()

        predictions: list[PredictedRecommendation] = []

        for movie_id in candidate_movie_ids:
            predicted_score = self.predict_rating(user_id=user_id, movie_id=movie_id)
            predictions.append(
                PredictedRecommendation(
                    movie_id=movie_id,
                    predicted_score=predicted_score,
                )
            )

        predictions.sort(key=lambda item: item.predicted_score, reverse=True)
        return predictions[:top_n]

    def _ensure_trained(self) -> None:
        """
        Ensure that the model was trained before inference.

        Raises:
            ValueError: If train(...) has not been called yet.
        """
        if not self.is_trained:
            raise ValueError("Model is not trained. Call train(...) first.")