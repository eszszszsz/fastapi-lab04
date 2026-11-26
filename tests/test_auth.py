from conftest import register_and_login


def test_register(client):
    r = client.post("/auth/register", json={
        "email": "a@example.com", "name": "Anna", "password": "Haslo123!"
    })
    assert r.status_code == 201
    assert "password" not in r.json()
    assert "hashed_password" not in r.json()


def test_duplicate_email(client):
    payload = {"email": "a@example.com", "name": "Anna", "password": "Haslo123!"}
    assert client.post("/auth/register", json=payload).status_code == 201
    assert client.post("/auth/register", json=payload).status_code == 409


def test_short_password_is_422(client):
    r = client.post("/auth/register", json={
        "email": "b@example.com", "name": "Bartek", "password": "123"
    })
    assert r.status_code == 422


def test_login_and_me(client):
    headers = register_and_login(client)
    r = client.get("/users/me", headers=headers)
    assert r.status_code == 200
    assert r.json()["email"] == "a@example.com"


def test_login_wrong_password_is_401(client):
    register_and_login(client)
    r = client.post("/auth/login", data={"username": "a@example.com", "password": "zle-haslo-123"})
    assert r.status_code == 401
    unknown = client.post("/auth/login", data={"username": "x@example.com", "password": "zle-haslo-123"})
    assert unknown.status_code == 401
    assert unknown.json()["detail"] == r.json()["detail"]


def test_protected_without_token(client):
    r = client.get("/users/me")
    assert r.status_code == 401
    assert r.headers["www-authenticate"] == "Bearer"


def test_invalid_token_is_401(client):
    r = client.get("/users/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert r.status_code == 401


def test_health_is_public(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
