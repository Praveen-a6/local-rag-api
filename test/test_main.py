# tests/test_main.py
import pytest
from fastapi.testclient import TestClient
from src.main import app

# We bypass active lifespan loops for simple validation check tests
@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def test_pydantic_schema_blocks_malformed_ingestion(client):
    """Ensures our API gate bouncer actively rejects invalid contract inputs."""
    # Sending an empty content field which breaches min_length rules
    response = client.post("/documents/ingest", json={"content": "", "metadata": {}})
    assert response.status_code == 422  # Unprocessable Entity
    assert "detail" in response.json()