import copy

import pytest

import app as app_module
from app import app

INITIAL_TASKS = copy.deepcopy(app_module.tasks)


@pytest.fixture
def client():
    # Reset the in-memory task list so each test starts from the same state
    app_module.tasks.clear()
    app_module.tasks.extend(copy.deepcopy(INITIAL_TASKS))
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json() == {"message": "Welcome to Task Manager API"}


def test_get_tasks(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0] == {"id": 1, "title": "Learn Flask", "done": True}
    assert data[1] == {"id": 2, "title": "Build CI/CD Pipeline", "done": False}


def test_add_task(client):
    response = client.post("/tasks", json={"title": "Write tests"})
    assert response.status_code == 201
    assert response.get_json() == {"id": 3, "title": "Write tests", "done": False}


def test_added_task_appears_in_list(client):
    client.post("/tasks", json={"title": "Write tests"})
    response = client.get("/tasks")
    data = response.get_json()
    assert len(data) == 3
    assert data[-1]["title"] == "Write tests"


def test_add_multiple_tasks_increments_id(client):
    first = client.post("/tasks", json={"title": "Task A"}).get_json()
    second = client.post("/tasks", json={"title": "Task B"}).get_json()
    assert first["id"] == 3
    assert second["id"] == 4


def test_new_task_ignores_done_field(client):
    response = client.post("/tasks", json={"title": "Task", "done": True})
    assert response.status_code == 201
    assert response.get_json()["done"] is False


def test_add_task_missing_title(client):
    response = client.post("/tasks", json={"name": "No title here"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "Title is required"}


def test_add_task_empty_body(client):
    response = client.post("/tasks", json={})
    assert response.status_code == 400
    assert response.get_json() == {"error": "Title is required"}


def test_failed_add_does_not_change_list(client):
    client.post("/tasks", json={})
    response = client.get("/tasks")
    assert len(response.get_json()) == 2


def test_unsupported_method(client):
    response = client.delete("/tasks")
    assert response.status_code == 405


def test_unknown_route(client):
    response = client.get("/does-not-exist")
    assert response.status_code == 404
