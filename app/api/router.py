from fastapi import APIRouter

from app.api.routes.health import router as health_router
from app.api.routes.model_metadata import router as model_metadata_router
from app.api.routes.movies import router as movies_router
from app.api.routes.ratings import router as ratings_router
from app.api.routes.recommendation_logs import router as recommendation_logs_router
from app.api.routes.recommendations import router as recommendations_router
from app.api.routes.users import router as users_router

router = APIRouter()


router.include_router(health_router)
router.include_router(users_router)
router.include_router(movies_router)
router.include_router(ratings_router)
router.include_router(model_metadata_router)
router.include_router(recommendation_logs_router)
router.include_router(recommendations_router)