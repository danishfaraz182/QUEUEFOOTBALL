import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import init_db

# Initialize database tables for testing
init_db()

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "online"
    assert data["service"] == "RefVision AI"

def test_incidents_list():
    response = client.get("/api/incidents")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_evaluation_summary():
    response = client.get("/api/evaluation/summary")
    assert response.status_code == 200
    data = response.json()
    assert "player_detection" in data
    assert "offside_classification" in data
    assert "counterfactual_stability_pct" in data
    assert data["offside_classification"]["precision"] >= 0.0
