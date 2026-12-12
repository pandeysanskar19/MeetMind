from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from meetmind.core.exception_handlers import register_exception_handlers
from meetmind.core.exceptions import ResourceNotFoundError


error_app = FastAPI()
register_exception_handlers(error_app)


@error_app.get("/missing")
def missing_resource():
    raise ResourceNotFoundError("Meeting")


@error_app.get("/invalid/{meeting_id}")
def invalid_request(meeting_id: int):
    return {"meeting_id": meeting_id}


@error_app.get("/http-error")
def http_error():
    raise HTTPException(status_code=403, detail="Access denied.")


@error_app.get("/unexpected")
def unexpected_error():
    raise RuntimeError("Internal database details")


client = TestClient(error_app, raise_server_exceptions=False)


def test_resource_not_found():
    response = client.get("/missing")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "RESOURCE_NOT_FOUND",
            "message": "Meeting not found.",
        }
    }


def test_validation_error():
    response = client.get("/invalid/not-a-number")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_http_error():
    response = client.get("/http-error")

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "HTTP_403"


def test_unexpected_error():
    response = client.get("/unexpected")

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected server error occurred.",
        }
    }