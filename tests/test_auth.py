from app.config import settings

def test_register_returns_token(client):
    res = client.post("/register", json={"username": "alice", "password": "secret123", "invite_code": settings.registration_code})
    assert res.status_code == 200
    assert "access_token" in res.json()


def test_register_duplicate_username_is_rejected(client):
    client.post("/register", json={"username": "alice", "password": "secret123", "invite_code": settings.registration_code})
    res = client.post("/register", json={"username": "alice", "password": "other456", "invite_code": settings.registration_code})
    assert res.status_code == 400


def test_login_with_correct_password(client):
    client.post("/register", json={"username": "alice", "password": "secret123", "invite_code": settings.registration_code})
    res = client.post("/login", data={"username": "alice", "password": "secret123"})
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"


def test_login_with_wrong_password_is_rejected(client):
    client.post("/register", json={"username": "alice", "password": "secret123", "invite_code": settings.registration_code})
    res = client.post("/login", data={"username": "alice", "password": "wrong"})
    assert res.status_code == 401


def test_cycles_route_requires_a_token(client):
    res = client.get("/cycles/")
    assert res.status_code == 401
    
def test_register_with_wrong_invite_code_is_rejected(client):
    res = client.post(
        "/register",
        json={"username": "intruder", "password": "secret123", "invite_code": "wrong"},
    )
    assert res.status_code == 403


def test_register_without_invite_code_is_rejected(client):
    res = client.post(
        "/register",
        json={"username": "intruder", "password": "secret123"},
    )
    assert res.status_code == 422