import os

os.environ["JWT_SECRET"] = "test-only-secret-not-for-deployment-123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app import models
from app.application import create_app
from app.database import get_db


@pytest.fixture
def app_factory(tmp_path):
    # Creates a separate temporary database for each test.
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )

    # Enables SQLite foreign key enforcement.
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.close()

    sessions = sessionmaker(bind=engine)
    apps = []

    def make_app():
        app = create_app(engine)

        # Populates the test database with predefined topics.
        with sessions() as session:
            for topic in ["Politics", "Health", "Sport", "Tech"]:
                existing_topic = (
                    session.query(models.Topic)
                    .filter(models.Topic.name == topic)
                    .first()
                )
                if existing_topic is None:
                    session.add(models.Topic(name=topic))

            session.commit()

        # Redirects database requests to the test database.
        def override_db():
            with sessions() as session:
                yield session

        app.dependency_overrides[get_db] = override_db
        apps.append(app)
        return app

    yield make_app

    # Cleans up after each test.
    for app in apps:
        app.dependency_overrides.clear()

    engine.dispose()


@pytest.fixture
def client(app_factory):
    with TestClient(app_factory()) as test_client:
        yield test_client
        