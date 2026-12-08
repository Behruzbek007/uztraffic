# Security Policy

## Supported versions

OQIM AI is a research prototype. Security fixes are made on the `main` branch only;
the live demo at https://oqim.numbo.uz is redeployed from `main`.

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Report privately through GitHub:
**Security** tab → **Advisories** → **Report a vulnerability**
([direct link](https://github.com/Behruzbek007/uztraffic/security/advisories/new)).

Please include:

- what is affected (endpoint, file, or component) and the impact you see;
- steps or a proof of concept to reproduce it;
- any suggested fix, if you have one.

You can expect an acknowledgement within **7 days**. Once the issue is confirmed, a fix
is prepared privately and the advisory is published together with the fix, crediting you
unless you prefer otherwise.

## Scope

In scope: the FastAPI server (`src/`), the web UI (`frontend/`), the Docker image, and
the GitHub Actions workflows.

Out of scope: the third-party services the demo relies on (OpenFreeMap tiles, Cloudflare,
Google Fonts, Iconify), and denial-of-service through sheer request volume against the
demo server.

## Known design limitations

- The API has **no authentication**. Anyone who can reach the server can switch the
  signal mode (`POST /api/mode`), start an emergency route, or post GPS positions
  (`POST /api/vehicles/update`). This is acceptable for a simulation demo and must be
  addressed before any use with real devices or real traffic signals.
- CORS is open (`allow_origins=["*"]`).
