from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from core.scheduler import init_scheduler
from api.routes import feed, faculty, articles, runs, stats
from config import FRONTEND_URL


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start scheduler when app starts
    scheduler = init_scheduler()
    yield
    # Shutdown scheduler when app stops
    scheduler.shutdown()


app = FastAPI(title="CSE Pulse API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(feed.router,     prefix="/api")
app.include_router(faculty.router,  prefix="/api")
app.include_router(articles.router, prefix="/api")
app.include_router(runs.router,     prefix="/api")
app.include_router(stats.router,    prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "1.0.0"}
