import logging
import random
import threading

from fastapi import APIRouter, BackgroundTasks, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.models import Movie, Rating, User
from app.db.session import SessionLocal
from app.dependencies import get_db
from app.services.recommendation_service import get_recommendations_for_user
from scripts.retrain_model import retrain_model


router = APIRouter(tags=["web"])
templates = Jinja2Templates(directory="app/web/templates")

logger = logging.getLogger(__name__)

AUTO_RATINGS_MIN = 30
AUTO_RATINGS_MAX = 40
RETRAIN_EVERY_N_RATINGS = 3
DASHBOARD_RECOMMENDATIONS_LIMIT = 10
MOVIES_POOL_FOR_RATING_LIMIT = 200
POPULAR_POOL_LIMIT = 300

_retrain_lock = threading.Lock()


def get_current_user(request: Request, db: Session) -> User | None:
    """Return the currently logged-in user from session storage."""
    user_id = request.session.get("user_id")
    if user_id is None:
        return None

    return db.query(User).filter(User.id == user_id).first()


def round_to_half(value: float) -> float:
    """Clamp a rating to [0.5, 5.0] and round to the nearest 0.5."""
    clamped_value = max(0.5, min(5.0, value))
    return round(clamped_value * 2) / 2


def get_user_rated_movie_ids(db: Session, user_id: int) -> set[int]:
    """Return a set of movie IDs already rated by the user."""
    rows = (
        db.query(Rating.movie_id)
        .filter(Rating.user_id == user_id)
        .all()
    )
    return {movie_id for (movie_id,) in rows}


def get_popular_movies(
    db: Session,
    limit: int = 10,
    exclude_movie_ids: set[int] | None = None,
) -> list[dict]:
    """Return popular movies with fallback scores for the dashboard."""
    query = (
        db.query(
            Movie,
            func.avg(Rating.rating).label("avg_rating"),
            func.count(Rating.id).label("rating_count"),
        )
        .outerjoin(Rating, Rating.movie_id == Movie.id)
        .group_by(Movie.id)
    )

    if exclude_movie_ids:
        query = query.filter(~Movie.id.in_(exclude_movie_ids))

    rows = (
        query.order_by(
            func.count(Rating.id).desc(),
            func.avg(Rating.rating).desc().nullslast(),
            Movie.id.asc(),
        )
        .limit(limit)
        .all()
    )

    items: list[dict] = []
    for movie, avg_rating, rating_count in rows:
        predicted_score = float(avg_rating) if avg_rating is not None else 3.5

        items.append(
            {
                "movie_id": movie.id,
                "title": movie.title,
                "genres": movie.genres,
                "release_year": movie.release_year,
                "predicted_score": round(predicted_score, 3),
                "rating_count": int(rating_count or 0),
            }
        )

    return items


def generate_bootstrap_ratings_for_new_user(db: Session, user_id: int) -> int:
    """
    Create 30-40 initial ratings for a new user based on popular movies.
    This helps generate a denser profile for recommendation cold-start.
    """
    rng = random.Random(user_id)
    target_count = rng.randint(AUTO_RATINGS_MIN, AUTO_RATINGS_MAX)

    candidate_rows = (
        db.query(
            Movie,
            func.avg(Rating.rating).label("avg_rating"),
            func.count(Rating.id).label("rating_count"),
        )
        .outerjoin(Rating, Rating.movie_id == Movie.id)
        .group_by(Movie.id)
        .order_by(
            func.count(Rating.id).desc(),
            func.avg(Rating.rating).desc().nullslast(),
            Movie.id.asc(),
        )
        .limit(POPULAR_POOL_LIMIT)
        .all()
    )

    if not candidate_rows:
        return 0

    selected_rows = rng.sample(
        candidate_rows,
        k=min(target_count, len(candidate_rows)),
    )

    user_bias = rng.uniform(-0.4, 0.4)

    new_ratings: list[Rating] = []
    for movie, avg_rating, _rating_count in selected_rows:
        base_rating = (
            float(avg_rating)
            if avg_rating is not None
            else rng.uniform(3.0, 4.5)
        )
        noise = rng.uniform(-0.7, 0.7)
        generated_rating = round_to_half(base_rating + user_bias + noise)

        new_ratings.append(
            Rating(
                user_id=user_id,
                movie_id=movie.id,
                rating=generated_rating,
            )
        )

    db.add_all(new_ratings)
    db.commit()

    return len(new_ratings)


def maybe_retrain_model(reason: str) -> None:
    """
    Run retraining in a separate DB session.

    This function is designed to be launched through FastAPI BackgroundTasks
    so the user request can return immediately.
    """
    acquired = _retrain_lock.acquire(blocking=False)
    if not acquired:
        logger.info("Retrain skipped because another retrain is already running. Reason: %s", reason)
        return

    db = SessionLocal()
    try:
        logger.info("Starting retrain. Reason: %s", reason)
        retrain_model(db)
        logger.info("Retrain finished successfully. Reason: %s", reason)
    except Exception as exc:
        logger.exception("Retrain failed. Reason: %s. Error: %s", reason, exc)
    finally:
        db.close()
        _retrain_lock.release()


@router.get("/", response_class=HTMLResponse)
def home(request: Request, db: Session = Depends(get_db)):
    """Render the home page or redirect an authenticated user to dashboard."""
    user = get_current_user(request, db)
    if user is not None:
        return RedirectResponse(
            url="/dashboard",
            status_code=status.HTTP_302_FOUND,
        )

    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "error": None,
            "prefill_username": "",
        },
    )


@router.post("/login", response_class=HTMLResponse)
def login(
    request: Request,
    username: str = Form(...),
    db: Session = Depends(get_db),
):
    """Authenticate a user by username and store user_id in session."""
    normalized_username = username.strip()

    user = (
        db.query(User)
        .filter(func.lower(User.username) == normalized_username.lower())
        .first()
    )

    if user is None:
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "error": "Пользователь не найден. Зарегистрируйся ниже.",
                "suggest_register": True,
                "prefill_username": normalized_username,
            },
            status_code=404,
        )

    request.session["user_id"] = user.id
    return RedirectResponse(
        url="/dashboard",
        status_code=status.HTTP_302_FOUND,
    )


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    """Render the registration page."""
    return templates.TemplateResponse(
        request,
        "register.html",
        {
            "error": None,
            "prefill_username": "",
        },
    )


@router.post("/register", response_class=HTMLResponse)
def register(
    request: Request,
    username: str = Form(...),
    db: Session = Depends(get_db),
):
    """Create a new user account and start a session."""
    normalized_username = username.strip()

    if len(normalized_username) < 3:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "error": "Имя пользователя должно быть минимум 3 символа.",
                "prefill_username": normalized_username,
            },
            status_code=400,
        )

    existing_user = (
        db.query(User)
        .filter(func.lower(User.username) == normalized_username.lower())
        .first()
    )

    if existing_user is not None:
        return templates.TemplateResponse(
            request,
            "register.html",
            {
                "error": "Такой username уже существует.",
                "prefill_username": normalized_username,
            },
            status_code=400,
        )

    user = User(username=normalized_username)
    db.add(user)
    db.commit()
    db.refresh(user)

    request.session["user_id"] = user.id
    return RedirectResponse(
        url="/dashboard",
        status_code=status.HTTP_302_FOUND,
    )


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    """Render the user dashboard with recent ratings and recommendations."""
    user = get_current_user(request, db)
    if user is None:
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)

    recent_ratings = (
        db.query(Rating)
        .filter(Rating.user_id == user.id)
        .order_by(Rating.created_at.desc())
        .limit(10)
        .all()
    )

    rated_movie_ids = get_user_rated_movie_ids(db=db, user_id=user.id)

    rated_movies_map: dict[int, Movie] = {}
    if recent_ratings:
        movie_ids = [rating.movie_id for rating in recent_ratings]
        movies = db.query(Movie).filter(Movie.id.in_(movie_ids)).all()
        rated_movies_map = {movie.id: movie for movie in movies}

    rating_items: list[dict] = []
    for rating in recent_ratings:
        movie = rated_movies_map.get(rating.movie_id)
        if movie is None:
            continue

        rating_items.append(
            {
                "title": movie.title,
                "genres": movie.genres,
                "release_year": movie.release_year,
                "rating": rating.rating,
            }
        )

    movies_for_rating = (
        db.query(Movie)
        .filter(~Movie.id.in_(rated_movie_ids) if rated_movie_ids else True)
        .order_by(Movie.title.asc())
        .limit(MOVIES_POOL_FOR_RATING_LIMIT)
        .all()
    )

    recommendations = []
    recommendations_error = None

    try:
        response = get_recommendations_for_user(
            user_id=user.id,
            limit=DASHBOARD_RECOMMENDATIONS_LIMIT,
            db=db,
        )
        recommendations = response.recommendations

        if not recommendations:
            recommendations = get_popular_movies(
                db=db,
                limit=DASHBOARD_RECOMMENDATIONS_LIMIT,
                exclude_movie_ids=rated_movie_ids,
            )
            recommendations_error = (
                "Пока нет уверенных персональных рекомендаций, "
                "поэтому показаны популярные фильмы."
            )

    except Exception as exc:
        logger.exception(
            "Failed to get personalized recommendations for user_id=%s: %s",
            user.id,
            exc,
        )

        recommendations = get_popular_movies(
            db=db,
            limit=DASHBOARD_RECOMMENDATIONS_LIMIT,
            exclude_movie_ids=rated_movie_ids,
        )
        recommendations_error = (
            "Персональные рекомендации временно недоступны, "
            "поэтому показаны популярные фильмы."
        )

    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "user": user,
            "rating_items": rating_items,
            "movies_for_rating": movies_for_rating,
            "recommendations": recommendations,
            "recommendations_error": recommendations_error,
        },
    )


@router.post("/rate")
def rate_movie(
    request: Request,
    background_tasks: BackgroundTasks,
    movie_id: int = Form(...),
    rating_value: float = Form(...),
    db: Session = Depends(get_db),
):
    """Create or update a rating and trigger retraining when needed."""
    user = get_current_user(request, db)
    if user is None:
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)

    if rating_value < 0.5 or rating_value > 5.0:
        return RedirectResponse(
            url="/dashboard",
            status_code=status.HTTP_302_FOUND,
        )

    existing_rating = (
        db.query(Rating)
        .filter(
            Rating.user_id == user.id,
            Rating.movie_id == movie_id,
        )
        .first()
    )

    is_new_rating = existing_rating is None

    if existing_rating is None:
        db.add(
            Rating(
                user_id=user.id,
                movie_id=movie_id,
                rating=rating_value,
            )
        )
    else:
        existing_rating.rating = rating_value

    db.commit()

    user_ratings_count = (
        db.query(Rating)
        .filter(Rating.user_id == user.id)
        .count()
    )

    if is_new_rating and user_ratings_count <= 30:
        try:
            retrain_model(db)
        except Exception:
            return RedirectResponse(
                url="/dashboard",
                status_code=status.HTTP_302_FOUND,
            )
    elif (
            is_new_rating
            and user_ratings_count >= RETRAIN_EVERY_N_RATINGS
            and user_ratings_count % RETRAIN_EVERY_N_RATINGS == 0
    ):
        background_tasks.add_task(
            maybe_retrain_model,
            f"user_id={user.id}, ratings_count={user_ratings_count}",
        )

    return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)


@router.post("/logout")
def logout(request: Request):
    """Clear session data and redirect the user to the home page."""
    request.session.clear()
    return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)