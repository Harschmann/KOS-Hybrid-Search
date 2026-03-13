from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0", "commit": "placeholder_hash"}

def test_metrics():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "total_requests" in response.text

def test_search():
    payload = {"q": "test", "k": 5, "alpha": 0.5}
    response = client.post("/search", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "latency_ms" in data

def test_hybrid_scoring_regression():
    payload = {"q": "the", "k": 5, "alpha": 0.5}
    response = client.post("/search", json=payload)
    assert response.status_code == 200
    results = response.json()["results"]
    for r in results:
        assert r["score"] is not None
        assert r["score"] == r["score"] # NaN check
