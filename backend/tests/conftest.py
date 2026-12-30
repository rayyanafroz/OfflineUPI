import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.database.connection import Base, get_db
from backend.app.main import app

test_url = make_url(settings.database_url).set(database="offline_payment_test")
engine = create_engine(test_url)
TestingSession = sessionmaker(bind=engine,autoflush=False)


def override_get_db():
    with TestingSession() as db:
        yield db


@pytest.fixture
def client():
    Base.metadata.create_all(engine)

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    