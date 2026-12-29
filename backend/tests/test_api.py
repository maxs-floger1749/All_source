from fastapi.testclient import TestClient

from app.main import app, _sources

client = TestClient(app)


def setup_function() -> None:
    _sources.clear()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_list_source() -> None:
    payload = {
        "title": "Открытый набор статистических данных",
        "uri": "https://example.org/dataset",
        "kind": "public_dataset",
        "description": "Демонстрационная запись для теста",
    }
    created = client.post("/api/v1/sources", json=payload)
    assert created.status_code == 201
    assert created.json()["status"] == "unreviewed"

    listed = client.get("/api/v1/sources?q=статистических")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_missing_source_returns_404() -> None:
    import uuid

    response = client.get(f"/api/v1/sources/{uuid.uuid4()}")
    assert response.status_code == 404
