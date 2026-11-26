from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_invalid_url_rejected():
    response = client.post("/link-analysis", json={"url": "not-a-valid-url"})
    assert response.status_code == 422


def test_unreachable_domain_handled_gracefully():
    response = client.post(
        "/link-analysis",
        json={"url": "https://this-domain-definitely-does-not-exist-99999.com"},
    )
    assert response.status_code in (400, 504)
