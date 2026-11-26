from conftest import register_and_login


def test_tasks_are_scoped_to_current_user(client):
    h1 = register_and_login(client, "a@example.com", "Anna")
    h2 = register_and_login(client, "b@example.com", "Bartek")
    client.post("/tasks", json={"title": "Zadanie Anny"}, headers=h1)
    client.post("/tasks", json={"title": "Zadanie Bartka"}, headers=h2)

    r1 = client.get("/tasks", headers=h1)
    r2 = client.get("/tasks", headers=h2)
    assert [t["title"] for t in r1.json()] == ["Zadanie Anny"]
    assert [t["title"] for t in r2.json()] == ["Zadanie Bartka"]


def test_create_task_owner_comes_from_token(client):
    h1 = register_and_login(client, "a@example.com", "Anna")
    me = client.get("/users/me", headers=h1).json()
    r = client.post("/tasks", json={"title": "Moje zadanie", "user_id": 999}, headers=h1)
    assert r.status_code == 201
    assert r.json()["user_id"] == me["id"]


def test_tasks_require_token(client):
    assert client.get("/tasks").status_code == 401
    assert client.post("/tasks", json={"title": "abc"}).status_code == 401


def test_other_users_task_is_403(client):
    h1 = register_and_login(client, "a@example.com", "Anna")
    h2 = register_and_login(client, "b@example.com", "Bartek")
    task_id = client.post("/tasks", json={"title": "Zadanie Anny"}, headers=h1).json()["id"]

    assert client.put(f"/tasks/{task_id}", json={"title": "Przejęte"}, headers=h2).status_code == 403
    assert client.delete(f"/tasks/{task_id}", headers=h2).status_code == 403
    assert client.delete(f"/tasks/{task_id}", headers=h1).status_code == 204


def test_missing_task_is_404(client, auth_headers):
    assert client.put("/tasks/12345", json={"title": "abc"}, headers=auth_headers).status_code == 404
    assert client.delete("/tasks/12345", headers=auth_headers).status_code == 404


def test_task_validation_is_422(client, auth_headers):
    assert client.post("/tasks", json={"title": "ab"}, headers=auth_headers).status_code == 422
    r = client.post("/tasks", json={"title": "Dobry tytuł", "priority": 9}, headers=auth_headers)
    assert r.status_code == 422
