# Contributing to OQIM AI

Thanks for your interest! Issues and pull requests are welcome, in English or Uzbek.

New to the project? The [workshop guide](docs/workshop.md) walks from installation to your first pull request,
and questions go to [GitHub Discussions](https://github.com/Behruzbek007/uztraffic/discussions).

## Setting up

Follow the [Quick start](README.md#quick-start) in the README. In short:

```bash
python3 -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt ruff
python scripts/build_city_tiles.py --graphml data/city_roads.graphml
cd frontend && npm ci && cd ..
```

Run the backend with `python run.py` and, for UI work, the Vite dev server with
`cd frontend && npm run dev` (http://localhost:5173).

## Before you open a pull request

```bash
python -m pytest tests
ruff check src scripts tests run.py
cd frontend && npm run lint && npm run build
```

CI runs the same checks on Python 3.11, 3.12 and 3.13.

- Keep pull requests small and focused on one change.
- Add or update tests in `tests/` when you change backend behaviour.
- Keep the API contract in [docs/dashboard-api.md](docs/dashboard-api.md) in sync
  with `src/api/main.py`.
- Do not commit generated files: `frontend/dist/`, `frontend/public/city/`, `cache/`,
  `__pycache__/`.
- Commit messages may be in English or Uzbek (Latin script).

## Where help is most useful

- **Make the DQN beat fixed-time control in the city simulator.** The current policy is
  trained on a single, heavily loaded intersection and is about 17% worse than a fixed
  30/30 s timer in the network simulation (see [Results](README.md#results)). Training on
  the simulator's own demand, or with an actuated or max-pressure baseline, is the most
  valuable contribution.
- Replace the sample data still used on some dashboard pages with live API data.
- Increase test coverage of `src/services/` and `src/ai/`.
- Gradually enable stricter `ruff` rules (see `ruff.toml`).

## Data

Road data comes from OpenStreetMap and is licensed under the ODbL. If you add new map
data, keep the attribution described in the README.

## Security

Please do not report vulnerabilities in public issues; follow [SECURITY.md](SECURITY.md).

## Code of Conduct

This project follows the [Contributor Covenant](CODE_OF_CONDUCT.md). By participating
you agree to uphold it.
