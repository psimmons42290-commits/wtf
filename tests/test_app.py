from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def test_analyze_endpoint_with_local_summary():
    response = client.post(
        "/analyze",
        json={"url": "https://example.com", "question": "Summarize this website."},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["url"] == "https://example.com"
    assert "analysis" in data
    assert data["analysis"]
