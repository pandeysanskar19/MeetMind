
from fastapi.testclient import TestClient

from meetmind.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "ok",
        "service": "meetmind-api",
        "environment": "development",
    }
