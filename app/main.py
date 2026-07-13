from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routes import auth, dashboard, health, projects, tasks


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="TaskForge API",
    version="1.0.0",
    description=(
        "A production-style project and task management REST API "
        "with authentication, ownership checks, tests, Docker, and CI."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    return {
        "name": "TaskForge API",
        "docs": "/docs",
        "health": "/health",
    }
