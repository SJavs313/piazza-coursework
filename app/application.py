from fastapi import FastAPI

from app import models
from app.database import engine
from app.routers import auth, posts, topics


def create_app(db_engine=engine):
    models.Base.metadata.create_all(bind=db_engine)
    app = FastAPI(version="2.0.0")
    app.include_router(auth.router, prefix="/auth")
    app.include_router(posts.router, prefix="/posts")
    app.include_router(topics.router, prefix="/topics")

    @app.get("/health")
    def health_check():
        return {"status": "ok"}

    return app