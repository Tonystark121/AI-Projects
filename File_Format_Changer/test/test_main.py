from fastapi.testclient import TestClient
from file_format_changer.main import app

client = TestClient(app)

def test_home_page():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "OK"


def test_health_page():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_info_page():
    response = client.get("/api/v1/info")

    assert response.status_code == 200
    assert response.json()["status"] == "OK"