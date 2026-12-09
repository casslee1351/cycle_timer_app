def test_register_returns_token(client):
    res = client.post("/register", json={"username": "alice", "password": "secret123"})
    assert res.status_code == 200
    assert "access_token" in res.json()


def test_register_duplicate_username_is_rejected(client):
    client.post("/register", json={"username": "alice", "password": "secret123"})
    res = client.post("/register", json={"username": "alice", "password": "other456"})
    assert res.status_code == 400


def test_login_with_correct_password(client):
    client.post("/register", json={"username": "alice", "password": "secret123"})
    res = client.post("/login", data={"username": "alice", "password": "secret123"})
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"


def test_login_with_wrong_password_is_rejected(client):
    client.post("/register", json={"username": "alice", "password": "secret123"})
    res = client.post("/login", data={"username": "alice", "password": "wrong"})
    assert res.status_code == 401


def test_cycles_route_requires_a_token(client):
    res = client.get("/cycles/")
    assert res.status_code == 401