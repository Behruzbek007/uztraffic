<div align="center">

<img src="brand/logo/oqim-horizontal.svg" alt="OQIM AI" height="56">

**Deep-reinforcement-learning traffic signal control, simulated on real Tashkent streets**

[![CI](https://github.com/Behruzbek007/uztraffic/actions/workflows/ci.yml/badge.svg)](https://github.com/Behruzbek007/uztraffic/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/Behruzbek007/uztraffic/badge)](https://scorecard.dev/viewer/?uri=github.com/Behruzbek007/uztraffic)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)

**Live demo: [oqim.numbo.uz](https://oqim.numbo.uz)** · [Dashboard](https://oqim.numbo.uz/dashboard) · [API docs](https://oqim.numbo.uz/docs)

⭐ If you find OQIM AI useful or interesting, a star helps others discover it.

[English](#oqim-ai) · [O'zbekcha](#ozbekcha)

</div>

# OQIM AI

OQIM AI is an open-source research prototype for **adaptive traffic signal control**.
A Deep Q-Network (DQN) chooses green phases at signalised intersections of central
Tashkent; the road graph comes from OpenStreetMap, vehicles are simulated agents, and a
web dashboard shows the live state of the network.

> **Status:** research prototype. All traffic is simulated; no claim is made about
> real-world performance. See [Results](#results) for what the model does and does not
> achieve today.

![OQIM AI dashboard: live map of central Tashkent with congestion-coloured streets and signalised intersections](docs/images/dashboard.jpg)

## The problem

Tashkent's main road network (81 streets, 472 km) has a capacity of about
**400,000 vehicles per day**, while the actual load is about **770,000 vehicles per day**,
according to a presentation by the city's Traffic Management Center reported by
[Kun.uz (16 March 2026)](https://kun.uz/en/news/2026/03/16/tashkent-seeks-to-double-public-transport-use-to-reduce-traffic-losses).
Most intersections still run fixed-time signal plans that do not react to the queues
actually present. OQIM AI explores whether a learned controller can allocate green time
better, and builds the tooling to test that question honestly.

## Features

| | |
|---|---|
| **DQN signal control** | A 4→128→128→64→4 network picks one of four phases (N–S or E–W, 15 s or 30 s green). Trained with PyTorch (`scripts/train_dqn.py`), served in pure NumPy (`src/ai/dqn_policy.py`), so the server does not need PyTorch. |
| **Fair AI vs fixed-time comparison** | Every intersection runs two *shadow* queue models on the same arrival stream, one DQN and one fixed 30/30 s timer, so the dashboard compares like with like. |
| **DBSCAN congestion zones** | Slow or stopped vehicles are clustered with scikit-learn DBSCAN into congestion zones in real time. |
| **GPS vehicle simulation** | 240 agents drive the OSM road graph, stop at red lights and queue at intersections. A phone can join as a real vehicle via `/gps`. |
| **Emergency vehicle priority** | `POST /api/emergency/route` plans an ambulance route and pre-empts the signals along it. |
| **Dashboard** | React + MapLibre live map of central Tashkent with an in-browser traffic animation on the OSM street tiles. *Work in progress:* the analytics page shows live DQN and fixed-timer results from the backend simulation; the map and the intersection list still show clearly labelled sample data, and the emergency and events pages are placeholders (see [good first issues](https://github.com/Behruzbek007/uztraffic/labels/good%20first%20issue)). |
| **Two languages** | The web UI is available in Uzbek (default) and English; switch in the navbar, the sidebar or Settings. |
| **REST + WebSocket API** | FastAPI with OpenAPI docs at `/docs`; a 1 Hz snapshot stream on `/ws/realtime`. Contract: [docs/dashboard-api.md](docs/dashboard-api.md). |

## Architecture

```mermaid
flowchart LR
    OSM[(OpenStreetMap<br/>data/roads.json)] --> SIM
    subgraph Backend [FastAPI server: src/]
        SIM[City simulator<br/>simulation/city_simulator.py] --> SIG[Signal controllers<br/>simulation/signals.py]
        SIG --> DQN[DQN policy, NumPy<br/>ai/dqn_policy.py]
        SIM --> DB[DBSCAN congestion zones]
        SIM --> EVP[Emergency pre-emption]
        SIM --> API[REST /api/* + WebSocket /ws/realtime]
    end
    W[(data/dqn_weights.npz)] --> DQN
    T[scripts/train_dqn.py<br/>PyTorch, offline] --> W
    API -. not yet wired .-> UI[React dashboard<br/>frontend/]
    GPS[Phone GPS page /gps] --> API
```

| Path | Contents |
|---|---|
| `src/simulation/` | City simulator, vehicle agents, signal phase machine, OSM loader |
| `src/ai/` | DQN inference (`dqn_policy.py`); earlier prototypes not used by the server: congestion predictor, route recommender, chatbot |
| `src/services/` | Earlier prototypes (traffic analyzer, Q-learning signal optimizer, emergency pre-emption), covered by tests but not used by the server |
| `src/api/main.py` | FastAPI app: pages, REST, WebSocket |
| `frontend/` | The only web UI: landing page, dashboard, GPS page (React, Vite, MapLibre) |
| `scripts/` | DQN training, OSM download, city tile builder |
| `data/` | OSM road graphs and trained DQN weights |
| `notebooks/` | Original Colab notebooks (DQN v2.0) |
| `tests/` | pytest suite |

## Quick start

Requirements: **Python 3.11–3.13** (tested on 3.12 and 3.13) and **Node.js 20+** for the
web UI. No API keys are needed. The map basemap is loaded from
[OpenFreeMap](https://openfreemap.org), so the dashboard needs internet access.

### macOS / Linux

```bash
git clone https://github.com/Behruzbek007/uztraffic.git
cd uztraffic

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# street tiles for the live map (built from the bundled OSM graph, no download)
python scripts/build_city_tiles.py --graphml data/city_roads.graphml

# web UI
cd frontend && npm ci && npm run build && cd ..

python run.py
```

### Windows (PowerShell)

```powershell
git clone https://github.com/Behruzbek007/uztraffic.git
cd uztraffic

python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts\build_city_tiles.py --graphml data\city_roads.graphml

cd frontend; npm ci; npm run build; cd ..

python run.py
```

Then open:

| URL | Page |
|---|---|
| http://localhost:8000 | Landing page |
| http://localhost:8000/dashboard | Dashboard |
| http://localhost:8000/gps | Send your phone's GPS as a vehicle |
| http://localhost:8000/docs | API documentation |

The API works without the frontend build; the pages then show how to build it.

### Docker

```bash
docker build -t oqim-ai .
docker run -p 8000:8000 oqim-ai
```

The image builds the street tiles and the web UI itself, so no Node.js or Python is
needed on the host. Behind a reverse proxy with HTTPS it is ready for production; note
that the `/gps` page needs HTTPS because browsers only share location over secure origins.

**Frontend development** with hot reload: run `python run.py` in one terminal and
`cd frontend && npm run dev` in another, then open http://localhost:5173
(`/api` and `/ws` are proxied to port 8000).

### Tests and lint

```bash
pip install ruff
python -m pytest tests          # 17 tests, about 1 minute
ruff check src scripts tests run.py
cd frontend && npm run lint
```

### Retraining the DQN (optional)

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
python scripts/train_dqn.py     # writes data/dqn_weights.npz
python scripts/evaluate_dqn.py  # compares it with fixed-time and simple rules
```

### Rebuilding the map data (optional)

`data/roads.json` and `data/city_roads.graphml` are already in the repository. To rebuild
them, or to build street tiles for the whole city, see the docstrings of
`src/simulation/osm_loader.py`, `scripts/fetch_tashkent_osm.py` and
`scripts/build_city_tiles.py`. These scripts download from the OSM Overpass API.

## Results

City simulation: 18 intersections, 240 vehicles, 30 simulated minutes, mean waiting time
over the last 5 minutes. The 30 seeds (1000–1029) were not used for training or model
selection. Reproduce with `python scripts/evaluate_dqn.py`.

**1. Shadow queues** (every controller gets identical arrivals at every intersection):

| Controller | Mean wait | 95th percentile | vs fixed 30/30 s | Better in |
|---|---|---|---|---|
| DQN | **8.1 s** | 24.0 s | −44.7% | 30 of 30 seeds |
| Longest queue first (simple rule) | 8.0 s | 23.7 s | −45.0% | 30 of 30 |
| Actuated (simple rule) | 8.2 s | 24.3 s | −43.5% | 30 of 30 |
| Fixed 15/15 s | 10.9 s | 25.9 s | −25.5% | 30 of 30 |
| Fixed 30/30 s | 14.6 s | 38.5 s | – | – |

**2. Visible city** (the whole network run once with each controller): DQN 6.3 s, fixed
30/30 s 11.4 s (−44.5%).

How to read this:

- The gain over the fixed timer comes from reacting to queues, not from learning as such:
  a one-line longest-queue-first rule does equally well. Demand in the simulator is light
  (2–38% of saturation flow in our measurements), where such a rule is close to optimal.
- The earlier model was about 17% *worse* than the fixed timer. It was trained on a heavily
  loaded intersection, without the 5 s lost at each phase change and without knowing which
  direction was green. The current one is trained on the server's own signal model with
  demand recorded from the simulator, using the revised configuration from the paper below.
- These are simulation results, not measurements of real Tashkent traffic.

## Research paper

The method is described in a paper by the author:

> B. Yuldoshev. *Adaptive Traffic Signal Control of an Isolated Urban Intersection with
> Deep Q-Networks: A Paired, Multi-Seed Simulation Study with Rule-Based Baselines, Reward
> Ablation and Observation-Robustness Analysis.* Manuscript, 2026.

If you use OQIM AI in your work, please cite it with [CITATION.cff](CITATION.cff)
(GitHub's "Cite this repository" button).

## Data and third-party content

- **Map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors**,
  available under the [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/).
  The files in `data/` (`*.graphml`, `roads*.json`) and the generated street tiles are
  derived from OSM and remain under the ODbL, not the MIT license.
- Basemap tiles: [OpenFreeMap](https://openfreemap.org) / © OpenMapTiles, © OpenStreetMap contributors.
- Photos in `frontend/public/photos/` and `brand/brandbook/img/` are from Unsplash under
  the [Unsplash License](https://unsplash.com/license); authors are listed in
  `frontend/public/photos/credits.txt`.
- Fonts: Inter and Instrument Serif in `brand/brandbook/fonts/` (SIL Open Font License);
  the web UI loads Bricolage Grotesque and Instrument Sans from Google Fonts.
- Icons: [Tabler Icons](https://tabler.io/icons) (MIT) via Iconify.

## Contributing

Contributions are welcome — issues labelled [good first issue](https://github.com/Behruzbek007/uztraffic/labels/good%20first%20issue) are a good place to start. Please read [CONTRIBUTING.md](CONTRIBUTING.md) and the
[Code of Conduct](CODE_OF_CONDUCT.md). First time? Follow the [workshop guide](docs/workshop.md); questions go to
[Discussions](https://github.com/Behruzbek007/uztraffic/discussions). Bug reports and ideas go to
[GitHub Issues](https://github.com/Behruzbek007/uztraffic/issues). Security problems: please report privately, see [SECURITY.md](SECURITY.md).

## License

The source code is released under the [MIT License](LICENSE).
OpenStreetMap-derived data is under the ODbL (see above).

---

<a id="ozbekcha"></a>

# O'zbekcha

**OQIM AI** — svetoforlarni moslashuvchan boshqarish bo'yicha ochiq kodli tadqiqot
prototipi. Deep Q-Network (DQN) Toshkent markazidagi chorrahalarda yashil fazani tanlaydi;
yo'l grafigi OpenStreetMap'dan olingan, mashinalar simulyatsiya qilinadi, natija veb
panelda real vaqtda ko'rinadi.

Jonli demo: **[oqim.numbo.uz](https://oqim.numbo.uz)**

> **Holat:** tadqiqot prototipi. Barcha trafik simulyatsiya; real yo'llardagi samaradorlik
> haqida da'vo qilinmaydi.

⭐ Loyiha foydali yoki qiziqarli bo'lsa, star bosing: bu boshqalarga uni topishda yordam beradi.

## Muammo

Kun.uz (2026-yil 16-mart) keltirgan Toshkent Harakatni boshqarish markazi taqdimotiga
ko'ra, shaharning asosiy yo'llari (81 ko'cha, 472 km) kuniga taxminan **400 ming**
mashinaga mo'ljallangan, amalda esa kuniga **770 mingga yaqin** mashina harakatlanadi
([manba](https://kun.uz/en/news/2026/03/16/tashkent-seeks-to-double-public-transport-use-to-reduce-traffic-losses)).
Ko'p chorrahalar hamon navbatga qaramaydigan fiks taymer bilan ishlaydi.

## Imkoniyatlar

- **DQN svetofor** — 4 harakat (NS/EW, 15/30 s yashil); PyTorch'da o'qitiladi, serverda sof NumPy.
- **Adolatli taqqoslash** — har chorrahada bir xil oqim bilan DQN va fiks taymer "soya" navbatlari parallel yuradi.
- **DBSCAN tirbandlik zonalari** — sekin yoki to'xtagan mashinalar klasterlarga ajratiladi.
- **GPS simulyatsiya** — 240 mashina OSM yo'llarida yuradi; telefon `/gps` orqali haqiqiy mashina sifatida ulanadi.
- **Tez yordam ustuvorligi** — marshrut bo'yidagi svetoforlar oldindan ochiladi.
- **Dashboard** — React + MapLibre jonli xarita. *Ish jarayonida:* AI tahlil sahifasi backend simulyatsiyasidagi DQN va fiks taymer natijasini jonli ko'rsatadi; xarita va chorrahalar ro'yxati hali namunaviy ma'lumotda, tez yordam va hodisalar sahifalari bo'sh.

## O'rnatish va ishga tushirish

Kerak: **Python 3.11–3.13** va **Node.js 20+**. API kalitlar kerak emas.

```bash
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/build_city_tiles.py --graphml data/city_roads.graphml
cd frontend && npm ci && npm run build && cd ..
python run.py
```

So'ng http://localhost:8000/dashboard ni oching. Testlar: `python -m pytest tests`.

## Natijalar

Shahar simulyatsiyasida (18 chorraha, 240 mashina, o'qitishda ishlatilmagan 30 ta seed) bir xil
kelish oqimida o'rtacha kutish: DQN **8.1 s**, fiks 30/30 s taymer 14.6 s (−44.7%, 30 tadan 30
seed'da yaxshi). Lekin oddiy "uzun navbat birinchi" qoidasi ham xuddi shunday natija beradi
(8.0 s): simulyatordagi yuklama yengil va foyda o'rganishdan emas, navbatni ko'rishdan keladi.
Bu simulyatsiya natijasi, real Toshkent trafigi emas. Qayta tekshirish:
`python scripts/evaluate_dqn.py`.

## Ilmiy maqola

Usul muallifning *"Adaptive Traffic Signal Control of an Isolated Urban Intersection with
Deep Q-Networks…"* (2026, qo'lyozma) maqolasida yoritilgan. Iqtibos uchun:
[CITATION.cff](CITATION.cff).

## Ma'lumotlar va litsenziya

Kod — [MIT](LICENSE). `data/` dagi xarita ma'lumotlari
**© OpenStreetMap hissadorlari**, [ODbL](https://opendatacommons.org/licenses/odbl/)
litsenziyasi ostida. Fotosuratlar — Unsplash litsenziyasi.

Hissa qo'shish: [CONTRIBUTING.md](CONTRIBUTING.md). Batafsil o'zbekcha texnik tahlillar:
[docs/notes/](docs/notes/).
