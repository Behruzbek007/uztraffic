# OQIM AI — web UI

The only web interface of OQIM AI: landing page (`index.html`), dashboard
(`dashboard.html`) and the phone GPS page (`public/gps.html`).
React 19, Vite, Tailwind CSS 4, MapLibre GL.

```bash
npm ci
npm run dev     # http://localhost:5173, proxies /api and /ws to the backend on :8000
npm run build   # dist/, served by the FastAPI server (python run.py)
npm run lint
```

The live map needs street tiles in `public/city/`:

```bash
python ../scripts/build_city_tiles.py --graphml ../data/city_roads.graphml
```

See the [main README](../README.md) for the backend and the full setup.
