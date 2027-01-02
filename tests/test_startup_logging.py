"""Server xabarlari logging orqali: eski Windows kod sahifasida ham ishga tushadi."""

import asyncio
import os
import subprocess
import sys
from contextlib import suppress
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.api import main as api_main

# Config() uvicorn'ning standart logging sozlamasini qo'llaydi; TestClient esa lifespan'ni port ochmasdan yuritadi
START_AND_STOP = """
from fastapi.testclient import TestClient
from uvicorn import Config
from src.api.main import app
Config(app)
with TestClient(app):
    pass
"""


def test_starts_with_cp1251_output_and_shows_messages():
    result = subprocess.run(
        [sys.executable, "-c", START_AND_STOP],
        cwd=ROOT,
        env={**os.environ, "PYTHONIOENCODING": "cp1251"},
        capture_output=True,
        timeout=60,
    )
    log = result.stderr.decode("cp1251")
    assert result.returncode == 0, log
    assert "Simulyatsiya tayyorlanmoqda" in log
    assert "chorraha" in log
    assert "Server to'xtatildi" in log


def test_failed_simulation_step_is_logged_with_traceback():
    async def one_step():
        task = asyncio.create_task(api_main.simulation_loop())
        await asyncio.sleep(0)
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task

    broken = Mock()
    broken.step.side_effect = RuntimeError("boom")
    with patch.object(api_main, "simulator", broken), patch.object(api_main.logger, "exception") as log:
        asyncio.run(one_step())

    log.assert_called_once_with("Simulyatsiya qadamida xato")
