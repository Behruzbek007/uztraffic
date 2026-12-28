"""Tests for frontend/public/gps.html tracking log and sendPosition behavior."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

GPS_HTML = Path(__file__).resolve().parent.parent / "frontend" / "public" / "gps.html"

HARNESS_JS = r"""
const fs = require('fs');
const vm = require('vm');

const scriptSrc = process.argv[1];
const mode = process.argv[2];

function makeElement(id) {
  const el = {
    id,
    className: '',
    textContent: '',
    value: id === 'vehicleId' ? 'BUS-001' : '',
    disabled: false,
    scrollTop: 0,
    scrollHeight: 0,
    children: [],
    dataset: {},
    setAttribute() {},
    addEventListener() {},
    appendChild(child) {
      this.children.push(child);
      return child;
    },
    removeChild(child) {
      const idx = this.children.indexOf(child);
      if (idx !== -1) this.children.splice(idx, 1);
      return child;
    },
    get firstElementChild() {
      return this.children.length > 0 ? this.children[0] : null;
    },
  };
  return el;
}

const elements = {};
for (const id of [
  'log', 'latVal', 'lngVal', 'speedVal', 'sentCount', 'lastSent',
  'pulseDot', 'pulseLabel', 'toggleBtn', 'statusText', 'vehicleId',
]) {
  elements[id] = makeElement(id);
}
// Match the initial <div class="log-entry"> in gps.html.
const initialEntry = makeElement('');
initialEntry.className = 'log-entry';
initialEntry.textContent = 'ready';
elements.log.appendChild(initialEntry);

let intervalFn = null;
let watchSuccess = null;
let fetchBehavior = async () => ({ ok: true, status: 200 });

const context = {
  console,
  Date,
  window: { location: { origin: 'http://localhost:8000' } },
  localStorage: { getItem: () => 'en', setItem: () => {} },
  navigator: {
    language: 'en-US',
    geolocation: {
      watchPosition(okCb) {
        watchSuccess = okCb;
        return 1;
      },
      clearWatch() {},
    },
  },
  document: {
    documentElement: { lang: 'en' },
    title: '',
    getElementById(id) {
      return elements[id];
    },
    createElement() {
      return makeElement('');
    },
    querySelectorAll() {
      return [];
    },
  },
  addEventListener() {},
  setInterval(fn) {
    intervalFn = fn;
    return 1;
  },
  clearInterval() {},
  fetch: (...args) => fetchBehavior(...args),
};

vm.createContext(context);
vm.runInContext(scriptSrc, context);

(async () => {
  if (mode === 'http_error') {
    fetchBehavior = async () => ({ ok: false, status: 422 });
    context.startTracking();
    watchSuccess({ coords: { latitude: 41.31108, longitude: 69.24056, speed: 10, heading: 90 } });
    const directResult = await context.sendPosition(41.31108, 69.24056, 36.0, 90);
    await intervalFn();
    const entries = elements.log.children.map((c) => ({ cls: c.className.trim(), text: c.textContent }));
    console.log(JSON.stringify({ directResult, sentCount: elements.sentCount.textContent, entries }));
  } else if (mode === 'network_error') {
    fetchBehavior = async () => { throw new Error('Failed to fetch'); };
    context.startTracking();
    watchSuccess({ coords: { latitude: 41.31108, longitude: 69.24056, speed: 5, heading: 0 } });
    const directResult = await context.sendPosition(41.31108, 69.24056, 18.0, 0);
    await intervalFn();
    const entries = elements.log.children.map((c) => ({ cls: c.className.trim(), text: c.textContent }));
    console.log(JSON.stringify({ directResult, sentCount: elements.sentCount.textContent, entries }));
  } else if (mode === 'success') {
    fetchBehavior = async () => ({ ok: true, status: 200 });
    context.startTracking();
    watchSuccess({ coords: { latitude: 41.31108, longitude: 69.24056, speed: 10, heading: 90 } });
    const directResult = await context.sendPosition(41.31108, 69.24056, 36.0, 90);
    await intervalFn();
    const entries = elements.log.children.map((c) => ({ cls: c.className.trim(), text: c.textContent }));
    console.log(JSON.stringify({ directResult, sentCount: elements.sentCount.textContent, entries }));
  } else if (mode === 'restart') {
    const requests = [];
    fetchBehavior = async (url, options) => {
      const body = JSON.parse(options.body);
      requests.push([body.latitude, body.longitude, body.speed]);
      return { ok: true, status: 200 };
    };
    context.startTracking();
    watchSuccess({ coords: { latitude: 41.31108, longitude: 69.24056, speed: 10, heading: 90 } });
    await intervalFn();
    context.stopTracking();
    context.startTracking();
    await intervalFn();
    const beforeNewFix = requests.length;
    // No speed in this fix: the page must not reuse the speed from before the stop.
    watchSuccess({ coords: { latitude: 41.35, longitude: 69.3, speed: null, heading: 0 } });
    await intervalFn();
    console.log(JSON.stringify({ beforeNewFix, requests }));
  } else if (mode === 'log_cap') {
    for (let i = 1; i <= 150; i++) {
      context.log(`entry-${i}`, 'ok');
    }
    const texts = elements.log.children.map((c) => c.textContent);
    console.log(JSON.stringify({ count: texts.length, first: texts[0], last: texts[texts.length - 1] }));
  }
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""


def _extract_script() -> str:
    html = GPS_HTML.read_text(encoding="utf-8")
    match = re.search(r"<script\b[^>]*>(.*?)</script\b[^>]*>", html, re.DOTALL | re.IGNORECASE)
    assert match is not None, "Expected inline <script> block in frontend/public/gps.html"
    return match.group(1)


def _run_gps_js(mode: str) -> dict:
    if shutil.which("node") is None:
        pytest.skip("node is not installed")
    script_src = _extract_script()
    proc = subprocess.run(
        ["node", "-e", HARNESS_JS, script_src, mode],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(proc.stdout)


def test_send_position_http_error_does_not_log_ok_or_increment_sent():
    result = _run_gps_js("http_error")
    assert result["directResult"] is False
    assert result["sentCount"] == "0 updates"
    ok_coord_logs = [e for e in result["entries"] if "📍" in e["text"]]
    err_logs = [e for e in result["entries"] if "err" in e["cls"]]
    assert ok_coord_logs == []
    assert len(err_logs) == 2


def test_send_position_network_error_does_not_log_ok_or_increment_sent():
    result = _run_gps_js("network_error")
    assert result["directResult"] is False
    assert result["sentCount"] == "0 updates"
    ok_coord_logs = [e for e in result["entries"] if "📍" in e["text"]]
    err_logs = [e for e in result["entries"] if "err" in e["cls"]]
    assert ok_coord_logs == []
    assert len(err_logs) == 2


def test_send_position_success_returns_true_and_logs_ok():
    result = _run_gps_js("success")
    assert result["directResult"] is True
    assert result["sentCount"] == "2 updates"
    ok_coord_logs = [e for e in result["entries"] if "📍" in e["text"] and "ok" in e["cls"]]
    assert len(ok_coord_logs) == 1


def test_restart_sends_nothing_until_a_new_position_arrives():
    result = _run_gps_js("restart")
    assert result["beforeNewFix"] == 1
    assert result["requests"] == [[41.31108, 69.24056, 36], [41.35, 69.3, 0]]


def test_gps_log_keeps_only_last_100_entries():
    result = _run_gps_js("log_cap")
    assert result["count"] == 100
    assert result["first"].endswith("entry-51")
    assert result["last"].endswith("entry-150")
