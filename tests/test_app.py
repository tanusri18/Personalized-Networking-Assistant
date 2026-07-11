from fastapi.testclient import TestClient

from backend.app import app


def test_root_endpoint():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Personalized Networking Assistant API is running."


def test_themes_endpoint():
    client = TestClient(app)
    response = client.get(
        "/api/themes",
        params={
            "description": "AI for Sustainable Cities",
            "interests": "climate change, urban planning",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert "themes" in body
    assert isinstance(body["themes"], list)
