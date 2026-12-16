# OQIM AI — versiyalar jurnali

> Versiya to'rt joyda: shu fayl (to'liq yozuv), `CHANGELOG.md` (bitta qisqa qator), `CITATION.cff` (`version`)
> va `src/api/main.py` (`FastAPI(version=…)`). Yangi yozuvdan oldin eng yuqori raqamni tekshiring.

## v3.4.0 — 2026-12-16 — DQN qayta o'qitildi, AI tahlil jonli natijada

**DQN:**
- Agent server ishlatadigan svetofor modelida o'qitiladi (faza almashishda 5 s yo'qotish, 90 s cheklov); kelish oqimining
  yarmi simulyatordan yozilgan, yarmi Poisson. Holat 3 → 4 kirish (joriy faza qo'shildi), eski og'irliklar rad etiladi.
- Ortiqcha navbat mukofoti, double Q-learning, target har 200 qarorda, validatsiyada tanlash; 10 ta mustaqil o'qitish.
- `scripts/evaluate_dqn.py` — bir xil oqimda DQN, fiks taymer va oddiy qoidalar.

**Natija (halol):** 30 ta yangi seed (1000–1029): DQN 8.1 s, fiks 30/30 14.6 s (−44.7%), "uzun navbat birinchi" qoidasi
8.0 s — foyda o'rganishdan emas, navbatni ko'rishdan; simulyatordagi yuklama yengil. Avvalgi model ~17% yomon edi.

**Dashboard:**
- AI tahlil sahifasi `GET /api/comparison` dan jonli ishlaydi (namunaviy raqamlar olib tashlandi); xarita va Chorrahalar
  sahifalari hali namunaviy ma'lumotda.

## v3.3.1 — 2026-12-10 — Havola ulashilganda rasm va halol tavsif

- `index.html`ga Open Graph va Twitter teglari: LinkedIn, Telegram, X havolani rasm (`/brand/og.jpg`, 1200×630,
  jonli xarita + OSM atributsiyasi) va inglizcha tavsif bilan ko'rsatadi. Avval LinkedIn Featured'da rasmsiz chiqardi.
- `meta description` halol qilindi: "GPS bilan real vaqtda boshqaruvchi tizim" emas, simulyatsiyadagi tadqiqot prototipi.

## v3.3.0 — 2026-12-08 — Inglizcha interfeys

- Landing, dashboard va `/gps` ikki tilda: o'zbekcha (standart) va inglizcha. Bog'liqliksiz tiplangan lug'at
  (`frontend/src/i18n/`), almashtirgich landing navbar, dashboard sidebar va Sozlamalar → Ko'rinish'da.
- O'zbekcha matn o'zgarmagan: 6 sahifaning ko'rinadigan matni eski build bilan solishtirildi (faqat almashtirgich qo'shilgan).
- Ataylab qamrovdan tashqarida: backend hodisa matnlari, `docs/`, `brand/`, xarita tayllaridagi ko'cha nomlari.
- Yangi kelganlar uchun: xush kelibsiz bot, Discussions, `docs/workshop.md`; demo `main` ga push'da avtomatik deploy.

## v3.2.0 — 2026-12-08 — Qum va Grafit xarita uslublari, bog'liqliklar yangilandi

- Jonli xarita: rang tokenlaridan quriladigan "Qum" (och) va "Grafit" (to'q) uslublari; 24-noyabrdagi ish
  `feat/landing-react` branch'ida qolib ketgan edi, `main` ga ko'chirildi (asl muallif va sana saqlangan).
- Bog'liqliklar (Dependabot): GitHub Actions (checkout/setup-python/setup-node/upload-artifact v7, CodeQL v4),
  npm minor guruhi, globals 17, motion 15 (brauzerda sinalgan); paho-mqtt, pytest-asyncio, httpx pastki chegarasi.
- Yopildi: Vite 8 (Tailwind plagini qo'llamaydi), eslint-plugin-react-hooks 7 (7 ta lint xatosi → #42),
  python-dotenv va sqlalchemy (ishlatilmaydi → #28).
- Dependabot: oyiga bir marta, har ekotizim uchun bitta guruh (major alohida).
- Repo `Behruzbek007` akkauntiga ko'chirildi; eski tarixdagi `feat/landing-react` branch'i GitHub'dan olib tashlanadi.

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
