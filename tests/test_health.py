from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

def test_register_missing_fields():
    res = client.post("/api/v1/auth/register", json={})
    assert res.status_code == 422

def test_login_missing_fields():
    res = client.post("/api/v1/auth/login", json={})
    assert res.status_code == 422

def test_get_me_without_token():
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401  # Fixed 403 → 401

def test_apply_loan_without_token():
    res = client.post("/api/v1/loans", json={})
    assert res.status_code == 401  # Fixed 403 → 401