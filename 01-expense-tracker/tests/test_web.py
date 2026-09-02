"""网页仪表盘的基础接口测试。"""

from fastapi.testclient import TestClient

from expense_tracker.web import app


def test_health():
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_dashboard_page():
    client = TestClient(app)
    response = client.get("/", params={"year": 2026, "month": 8})
    assert response.status_code == 200
    assert "记账仪表盘" in response.text
