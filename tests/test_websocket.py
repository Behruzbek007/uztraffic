"""Tests for the /ws/realtime WebSocket endpoint."""

import os
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api.main import app

SNAPSHOT_KEYS = {
    "t",
    "mode",
    "stats",
    "vehicles",
    "intersections",
    "zones",
    "emergency",
    "events",
}

STATS_KEYS = {
    "vehicles",
    "avgSpeed",
    "avgWait",
    "avgWaitAi",
    "avgWaitFixed",
    "congestion",
}


def test_realtime_websocket_streams_snapshots_and_reflects_mode_change():
    with TestClient(app) as client:
        try:
            with client.websocket_connect("/ws/realtime") as ws:
                first = ws.receive_json()
                assert SNAPSHOT_KEYS.issubset(first.keys())
                assert STATS_KEYS.issubset(first["stats"].keys())

                second = ws.receive_json()
                assert set(second.keys()) == set(first.keys())
                assert second["t"] != first["t"]

                res = client.post("/api/mode", json={"mode": "fixed"})
                assert res.status_code == 200
                assert res.json() == {"mode": "fixed"}

                saw_fixed = False
                for _ in range(5):
                    msg = ws.receive_json()
                    assert SNAPSHOT_KEYS.issubset(msg.keys())
                    if msg["mode"] == "fixed":
                        saw_fixed = True
                        break
                assert saw_fixed, "Expected a WebSocket snapshot with mode == 'fixed' within 5 messages"
        finally:
            client.post("/api/mode", json={"mode": "ai"})
