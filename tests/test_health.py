"""Tests for GET /api/health endpoint."""

import os
import sys
from unittest.mock import patch

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api import main as api_main


def test_health_ok_when_simulator_ready():
    with TestClient(api_main.app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "ok"
        assert isinstance(body["intersections"], int) and body["intersections"] > 0
        assert isinstance(body["vehicles"], int) and body["vehicles"] >= 0


def test_health_returns_503_when_simulator_not_ready():
    with TestClient(api_main.app) as client:
        with patch.object(api_main, "simulator", None):
            res = client.get("/api/health")
            assert res.status_code == 503
