"""Validation tests for POST /api/vehicles/update (heading and vehicle_id)."""

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api.main import app

BASE_PAYLOAD = {
    "vehicle_id": "GPS-01",
    "latitude": 41.3206,
    "longitude": 69.2647,
    "speed": 30.0,
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.mark.parametrize("heading", [0, 0.0, 90, 180.5, 359.9])
def test_valid_heading_returns_200(client, heading):
    res = client.post("/api/vehicles/update", json={**BASE_PAYLOAD, "heading": heading})
    assert res.status_code == 200
    assert res.json() == {"status": "updated", "vehicle_id": BASE_PAYLOAD["vehicle_id"]}


def test_omitted_heading_defaults_and_returns_200(client):
    res = client.post("/api/vehicles/update", json=BASE_PAYLOAD)
    assert res.status_code == 200


@pytest.mark.parametrize("heading", [-0.1, -5, 360, 360.0, 720, 99999])
def test_invalid_heading_returns_422(client, heading):
    res = client.post("/api/vehicles/update", json={**BASE_PAYLOAD, "heading": heading})
    assert res.status_code == 422


@pytest.mark.parametrize("vehicle_id", ["A", "GPS-01", "V" * 20])
def test_valid_vehicle_id_returns_200(client, vehicle_id):
    res = client.post("/api/vehicles/update", json={**BASE_PAYLOAD, "vehicle_id": vehicle_id})
    assert res.status_code == 200
    assert res.json() == {"status": "updated", "vehicle_id": vehicle_id}


@pytest.mark.parametrize("vehicle_id", ["", "   ", "V" * 21])
def test_invalid_vehicle_id_returns_422(client, vehicle_id):
    res = client.post("/api/vehicles/update", json={**BASE_PAYLOAD, "vehicle_id": vehicle_id})
    assert res.status_code == 422
