from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.api.router import router as api_router
from app.core.config import settings
from app.web.routes import router as web_router

app = FastAPI(
    title=settings.app_name,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
)

app.mount(
    "/static",
    StaticFiles(directory="app/web/static"),
    name="static",
)

app.include_router(web_router)
app.include_router(api_router)