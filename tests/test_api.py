from fastapi.testclient import TestClient
from app.main import app
def test_openapi(): assert TestClient(app).get("/openapi.json").json()["info"]["title"]=="ChurnGuard API"
