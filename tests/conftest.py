import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.config import settings

# Same server as your dev database, but a different database name.
TEST_DATABASE_URL = settings.database_url.rsplit("/", 1)[0] + "/cycle_timer_test"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def fresh_database():
    from app import models  # makes sure all tables are registered

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client):
    client.post("/register", json={"username": "tester", "password": "testpass123", "invite_code": settings.registration_code})
    res = client.post("/login", data={"username": "tester", "password": "testpass123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def make_cycle(client, auth_headers):
    def _make(station="Welding Station 1"):
        res = client.post(
            "/cycles/",
            json={
                "station_name": station,
                "start_time": datetime.now(timezone.utc).isoformat(),
            },
            headers=auth_headers,
        )
        assert res.status_code == 200, res.text
        return res.json()

    return _make