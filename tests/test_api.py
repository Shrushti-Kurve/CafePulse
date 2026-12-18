
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_home_page():
    response = client.get("/")

    assert response.status_code == 200


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200


def test_sales_summary_endpoint():
    response = client.get("/sales/summary")

    assert response.status_code == 200
