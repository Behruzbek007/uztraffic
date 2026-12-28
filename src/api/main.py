"""
FastAPI Server — OQIM trafik dashboard API (docs/dashboard-api.md kontrakti)

Simulyatsiya har 1 s da bir qadam yuradi; natija (Snapshot) WebSocket
orqali barcha mijozlarga yuboriladi va /api/state da qaytariladi.
"""

import asyncio
import json
import logging
import time
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from typing import Annotated, Literal, Optional, Tuple

from fastapi import FastAPI, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from src.simulation.city_simulator import TICK_S, CitySimulator

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONT_DIST = PROJECT_ROOT / "frontend" / "dist"   # yagona UI: React (cd frontend && npm run build)

simulator: Optional[CitySimulator] = None
connections: set[WebSocket] = set()

# uvicorn faqat o'z loggerlarini sozlaydi: boshqa nomdagi loggerning INFO xabarlari ko'rinmay qoladi
logger = logging.getLogger("uvicorn.error")


async def simulation_loop():
    """Har TICK_S soniyada: qadam → barcha WebSocket mijozlarga Snapshot."""
    next_tick = time.monotonic()
    while True:
        try:
            message = json.dumps(simulator.step(TICK_S), ensure_ascii=False)
            for ws in list(connections):
                try:
                    await ws.send_text(message)
                except Exception:
                    connections.discard(ws)
        except Exception:                 # bitta qadam xatosi serverni to'xtatmasin
            logger.exception("Simulyatsiya qadamida xato")
        next_tick += TICK_S
        await asyncio.sleep(max(0.0, next_tick - time.monotonic()))


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global simulator
    logger.info("Simulyatsiya tayyorlanmoqda (Toshkent markazi)...")
    simulator = CitySimulator()
    logger.info("%d chorraha, %d mashina", len(simulator.intersections), len(simulator.vehicles))
    task = asyncio.create_task(simulation_loop())
    yield
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task
    logger.info("Server to'xtatildi")


app = FastAPI(
    title="OQIM — Aqlli svetofor API",
    description="Toshkent markazi simulyatsiyasi: DQN svetoforlar, tez yordam, tirbandlik zonalari",
    version="3.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=2048)


@app.exception_handler(RequestValidationError)
async def invalid_request(_request: Request, exc: RequestValidationError):
    # Standart javob kelgan qiymatni qaytaradi; u NaN yoki Infinity bo'lsa, JSON'ga yozilmaydi va 422 o'rniga 500 chiqadi
    errors = [{k: v for k, v in e.items() if k != "input"} for e in exc.errors()]
    return JSONResponse({"detail": jsonable_encoder(errors)}, status_code=422)


# React build'ning statik papkalari (_app — JS/CSS, city — ko'chalar kataklari)
for _sub in ("_app", "photos", "brand", "city"):
    if (FRONT_DIST / _sub).exists():
        app.mount(f"/{_sub}", StaticFiles(directory=str(FRONT_DIST / _sub)), name=f"front-{_sub}")


# ──────────────────────────────────────────
# So'rov modellari
# ──────────────────────────────────────────
class VehiclePosition(BaseModel):
    vehicle_id: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    # km/soat; yuqori chegara Infinity'ni ham to'sadi — u Snapshot'ga tushsa, JSON o'qib bo'lmas holga keladi
    speed: float = Field(ge=0, le=300)
    heading: float = Field(default=0.0, ge=0, lt=360)


class ModeRequest(BaseModel):
    mode: Literal["ai", "fixed"]


class EmergencyRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    from_: Tuple[float, float] = Field(alias="from")   # [lat, lng]
    to: Tuple[float, float]


# ──────────────────────────────────────────
# Sahifalar
# ──────────────────────────────────────────
_NOT_BUILT = """<!doctype html><meta charset="utf-8"><title>OQIM AI</title>
<body style="font-family:system-ui;max-width:640px;margin:60px auto;line-height:1.6">
<h1>OQIM AI API ishlayapti</h1>
<p>Veb interfeys hali build qilinmagan. Uni bir marta yig'ing:</p>
<pre>cd frontend
npm ci
npm run build</pre>
<p>so'ng serverni qayta ishga tushiring. Yoki ishlab chiqish rejimi:
<code>npm run dev</code> (http://localhost:5173).</p>
<p>API hujjati: <a href="/docs">/docs</a></p></body>"""


def _page(name: str):
    page = FRONT_DIST / name
    if page.exists():
        return FileResponse(str(page))
    return HTMLResponse(_NOT_BUILT, status_code=503)


@app.get("/", include_in_schema=False)
async def landing():
    return _page("index.html")


@app.get("/dashboard", include_in_schema=False)
@app.get("/dashboard.html", include_in_schema=False)
@app.get("/dashboard/{_section}", include_in_schema=False)
async def dashboard_page(_section: str = ""):
    # /dashboard/<bo'lim> — React router manzillari, hammasi bitta sahifa
    return _page("dashboard.html")


@app.get("/gps", include_in_schema=False)
async def gps_page():
    # Telefon brauzeridan GPS yuborish sahifasi (frontend/public/gps.html)
    return _page("gps.html")


# ──────────────────────────────────────────
# Kontrakt: REST
# ──────────────────────────────────────────
@app.get("/api/health")
async def get_health():
    if simulator is None:
        raise HTTPException(503, "Simulyatsiya tayyor emas")
    return {
        "status": "ok",
        "intersections": len(simulator.intersections),
        "vehicles": len(simulator.vehicles),
    }


@app.get("/api/state")
async def get_state():
    return simulator.snapshot


@app.get("/api/roads")
async def get_roads():
    return simulator.geojson


@app.get("/api/intersections/{intersection_id}/history")
async def get_history(intersection_id: str, minutes: float = Query(10, gt=0, le=15)):
    if intersection_id not in simulator.by_id:
        raise HTTPException(404, f"Chorraha topilmadi: {intersection_id}")
    return {"points": simulator.history(intersection_id, minutes)}


@app.get("/api/comparison")
async def get_comparison():
    """DQN va fiks taymer: bir xil kelish oqimidagi soya simulyatsiyalari natijasi."""
    return simulator.comparison_report()


@app.post("/api/mode")
async def set_mode(request: ModeRequest):
    simulator.set_mode(request.mode)
    return {"mode": simulator.mode}


@app.post("/api/emergency/route")
async def emergency_route(request: EmergencyRequest):
    try:
        return simulator.start_emergency(request.from_, request.to)
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@app.delete("/api/emergency")
async def emergency_cancel():
    simulator.cancel_emergency()
    return {"ok": True}


@app.post("/api/vehicles/update")
async def update_vehicle_position(position: VehiclePosition):
    simulator.update_gps(position.vehicle_id, position.latitude, position.longitude,
                         position.speed, position.heading)
    return {"status": "updated", "vehicle_id": position.vehicle_id}


@app.get("/api/traffic/clusters")
async def get_clusters():
    """DBSCAN tirbandlik zonalari (Snapshot.zones bilan bir xil)."""
    return {"clusters": simulator.zones}


# ──────────────────────────────────────────
# Kontrakt: WebSocket
# ──────────────────────────────────────────
@app.websocket("/ws/realtime")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        await websocket.send_json(simulator.snapshot)
        connections.add(websocket)
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        connections.discard(websocket)
