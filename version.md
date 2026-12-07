# OQIM AI — versiyalar jurnali

> Versiya to'rt joyda: shu fayl (to'liq yozuv), `CHANGELOG.md` (bitta qisqa qator), `CITATION.cff` (`version`)
> va `src/api/main.py` (`FastAPI(version=…)`). Yangi yozuvdan oldin eng yuqori raqamni tekshiring.

## v3.1.0 — 2026-12-07 — Ochiq kod, Docker/demo, yagona UI, loyiha-shablon tuzilmasi

**Ochiq kod:**
- MIT `LICENSE`; uchinchi tomon AI ko'nikmalari (`.agents/`, `.agent/`), kesh, `__pycache__`, kurs hujjatlari repodan
  chiqarildi va git tarixidan tozalandi (`git filter-repo`, zaxira bundle lokal).
- README (en + uz): muammo manbasi bilan (Kun.uz, 16.03.2026), arxitektura, o'rnatish, halol natijalar, OSM ODbL atributsiyasi.
- CONTRIBUTING, CODE_OF_CONDUCT (Contributor Covenant 2.1), SECURITY.md, CITATION.cff, issue/PR shablonlari.
- CI (ruff + pytest 3.11–3.13, frontend lint + build), CodeQL, OpenSSF Scorecard, Dependabot; Actions SHA bilan qotirilgan.
- 16 ta issue (#22–#37): 12 good first issue, 4 help wanted.

**Kod:**
- Ikkita UI bittaga: eski `web/` olib tashlandi, faqat React `frontend/`; `gps.html` → `frontend/public/`.
- FastAPI: `/dashboard/<bo'lim>` chuqur havolalari, `/city/` mount, build yo'q bo'lsa 503 yo'riqnoma; sahifalar testi.
- Dockerfile (kataklar + React + FastAPI, root'siz, healthcheck, `TZ=Asia/Tashkent`); demo https://oqim.numbo.uz.

**Natija (halol):** shahar simulyatsiyasida DQN fiks taymerdan ~17% yomon (16.6 s vs 14.2 s, seed 1–3) — README'da.

**Tuzilma:** `loyiha-shablon` dan `CLAUDE.md`, `.claude/agents/` (Python stekiga moslangan), `manba/`, versiya jurnali;
ko'nikmalar va `xotira/` faqat lokal.
