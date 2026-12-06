from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from importlib.metadata import PackageNotFoundError, version
from urllib.parse import urlsplit

from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute

from app.admin.routes import router as admin_router
from app.api.docs import GUARD_RESPONSES, NOT_FOUND, TAGS
from app.api.v1 import PREFIX, analysis, clips, coach, knowledge, lab, matches, me, players, replay, review, sharing, system
from app.auth.deps import SAFE_METHODS, SESSION_COOKIE, guard
from app.auth.routes import me_router as account_router
from app.auth.routes import router as auth_router
from app.core.config import settings
from app.models.lab import Health

docs = settings.docs_enabled()

try:
    VERSION = version("round-reviewer-api")
except PackageNotFoundError:  # the labeller image runs these sources without installing them
    VERSION = "0.0.0"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Settings the admin changed in the panel win over apps/api/.env (AD07)."""
    from app.admin.services import apply_overrides

    if settings.load_saved_settings:
        apply_overrides()
    yield


app = FastAPI(
    lifespan=lifespan,
    title=settings.app_name,
    version=VERSION,
    docs_url="/docs" if docs else None,
    redoc_url="/redoc" if docs else None,
    openapi_url="/openapi.json" if docs else None,
    openapi_tags=TAGS,
    # Operation IDs are the handler names, so they read well and stay stable for clients
    generate_unique_id_function=lambda route: route.name,
    swagger_ui_parameters={"docExpansion": "none", "filter": True},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def csrf_origin_check(request: Request, call_next):  # noqa: ANN001, ANN201 - Starlette middleware
    """A cookie-signed-in write must come from the app's own pages (doc 30 AD16).

    The session cookie is SameSite=Lax, which already stops cross-site POSTs in
    current browsers; checking ``Origin`` covers the rest. Requests without a
    cookie (API tokens, scripts) have nothing to forge.
    """
    if request.method not in SAFE_METHODS and request.cookies.get(SESSION_COOKIE):
        origin = request.headers.get("origin")
        if origin and not _same_origin(origin, request):
            return JSONResponse({"detail": "That request came from another site."}, status_code=403)
    return await call_next(request)


def _same_origin(origin: str, request: Request) -> bool:
    if origin in settings.cors_origins:
        return True
    if settings.public_url and origin.rstrip("/") == settings.public_url.rstrip("/"):
        return True
    host = urlsplit(origin).netloc
    forwarded = request.headers.get("x-forwarded-host")
    return host in {forwarded, request.headers.get("host")} - {None}


# One router per docs group, in docs order, all under /v1. Every API route sits behind ``guard``
# (sign-in, match ownership); the admin and Lab routers add their role on top.
ROUTERS = (
    system.router, auth_router, account_router, me.router, matches.router, replay.router, clips.router,
    analysis.router, review.router, coach.router, players.router, knowledge.router, sharing.router,
    lab.router, admin_router,
)
for r in ROUTERS:
    for route in r.routes:
        if isinstance(route, APIRoute):
            if "{" in route.path:
                route.responses = {404: NOT_FOUND, **route.responses}
    app.include_router(r, prefix=PREFIX, dependencies=[Depends(guard)], responses=GUARD_RESPONSES)


@app.get("/", tags=["System"])
def root() -> dict[str, str | None]:
    return {
        "name": settings.app_name,
        "docs": "/docs" if docs else None,
        "health": "/health",
        "api": PREFIX,
    }


# Outside the version, so probes (compose, Docker HEALTHCHECK, tools/local_app.py) never change
@app.get("/health", response_model=Health, tags=["System"])
def health() -> dict[str, str]:
    return {"status": "ok"}
