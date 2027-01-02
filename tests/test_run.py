"""Tests for cross-platform startup behavior in run.py."""

import os
import sys
import types
from unittest.mock import patch

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import run


def test_enable_ansi_colors_runs_only_on_windows():
    with patch.object(run.os, "name", "posix"), patch.object(run.os, "system") as mock_sys:
        run.enable_ansi_colors()
        mock_sys.assert_not_called()

    with patch.object(run.os, "name", "nt"), patch.object(run.os, "system") as mock_sys:
        run.enable_ansi_colors()
        mock_sys.assert_called_once_with("color")


def test_run_server_skips_osm_notice_when_roads_json_exists(tmp_path, capsys):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "roads.json").write_text("{}")

    fake_uvicorn = types.SimpleNamespace(run=lambda *a, **kw: None)
    with patch.object(run, "ROOT_DIR", tmp_path), patch.dict(
        sys.modules, {"uvicorn": fake_uvicorn, "src.api.main": types.SimpleNamespace(app=None)}
    ):
        run.run_server()

    out = capsys.readouterr().out
    assert "OSM ma'lumotlari" not in out


def test_run_server_shows_osm_notice_when_roads_json_missing(tmp_path, capsys):
    fake_uvicorn = types.SimpleNamespace(run=lambda *a, **kw: None)
    with patch.object(run, "ROOT_DIR", tmp_path), patch.dict(
        sys.modules, {"uvicorn": fake_uvicorn, "src.api.main": types.SimpleNamespace(app=None)}
    ):
        run.run_server()

    out = capsys.readouterr().out
    assert "OSM ma'lumotlari" in out


def test_run_server_exits_on_missing_uvicorn(capsys):
    with patch.dict(sys.modules, {"uvicorn": None}), pytest.raises(SystemExit) as exc:
        run.run_server()

    assert exc.value.code == 1
    out = capsys.readouterr().out
    assert "❌ Kutubxona yetishmayapti:" in out
    assert "Iltimos o'rnating: pip install -r requirements.txt" in out
