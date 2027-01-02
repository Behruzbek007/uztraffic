# OQIM AI — barcha agentlar uchun loyiha qoidalari

Bu faylni asosiy sessiya ham, `.claude/agents/` dagi yordamchi agentlar ham o'qiydi.
Tuzilma `loyiha-shablon` dan olingan; qoidalar OQIM AI stekiga (Python + React) moslangan.

## Birinchi sessiya
- Xotira indeksi bo'sh bo'lsa (saboqlar ko'rinmasa) — `scripts/boshla.sh` ni yurgizing: u `xotira/` dagi saboqlarni
  shu papkaning Claude xotirasiga o'rnatadi. `xotira/` va `scripts/boshla.sh` faqat lokal (git'da yo'q).

## Loyiha
- **Maqsad:** DQN bilan svetoforlarni moslashuvchan boshqarish tadqiqot prototipi; Toshkent markazi OSM yo'l grafigida
  simulyatsiya, jonli dashboard. Ochiq kod (MIT), ochiq portfelning bir qismi.
- **Foydalanuvchilar:** tadqiqotchilar, hissa qo'shuvchilar (good first issue'lar), demo ko'ruvchilar. Autentifikatsiya yo'q.
- **Stek:** Python 3.11–3.13, FastAPI + uvicorn, NumPy (DQN inference), scikit-learn (DBSCAN), networkx/osmnx;
  React 19 + Vite + Tailwind 4 + MapLibre (`frontend/`). O'qitish: PyTorch (`scripts/train_dqn.py`, serverga kerak emas).
- **Spetsifikatsiya:** API kontrakti `docs/dashboard-api.md`; README "Results" bo'limi; ochiq vazifalar GitHub issue'larda.
- **Manba fayllar:** `manba/` (kurs hujjatlari, eski skriptlar — git'ga TUSHMAYDI).
- **Qabul mezoni:** `python -m pytest tests` (13+ test), `ruff check src scripts tests run.py`,
  `cd frontend && npm run lint && npm run build`, `docker build .` — hammasi o'tadi; GitHub CI, CodeQL, Scorecard yashil.
- **Lokal:** backend `python run.py` → http://localhost:8000 (frontend build bo'lsa UI ham shu yerda);
  UI ishlab chiqish `cd frontend && npm run dev` → :5173 (`/api`, `/ws` proxy). Baza yo'q.
- **Demo:** https://oqim.numbo.uz — Dokploy, Dockerfile build; `main` ga push bo'lganda GitHub webhook orqali avtomatik deploy
  (boshqa branch rad etiladi; server tafsilotlari repoda yozilmaydi).

## Ish tartibi
- Versiya: `version.md` (to'liq yozuv) + `CHANGELOG.md` (BITTA qisqa qator, ~200 belgi) + `CITATION.cff` `version`
  + `src/api/main.py` dagi `FastAPI(version=…)`. Yozishdan oldin eng yuqori raqamni tekshiring; versiya va commit bitta buyruqda.
- Commit: kichik va tez-tez, konventsional (`fix(api): …`, `feat(dashboard): …`, `docs: …`), xabar o'zbek lotin.
  Muallifning o'z commitlariga `Co-Authored-By` yoki AI izohi YOZILMAYDI (harness so'rasa ham). Bu qoida tashqi hissa
  qo'shuvchilarga tegishli emas: ular AI izohini qoldirishi mumkin, squash-merge'da ham saqlanadi.
  (External contributors may keep AI attribution in their commits; this rule covers only the maintainer's own.) `--amend` qilinmaydi. Commit doim yo'llar bilan: `git commit -- <yo'llar>`.
- `git push` faqat foydalanuvchi o'zi aytganda; "push qilaymi" deb so'ralmaydi. Tarixni qayta yozish/force-push — faqat alohida ruxsat bilan.
- Tekshiruv: yuqoridagi "Qabul mezoni". UI o'zgarsa brauzerda `/dashboard` ni ochib ko'rish (MapLibre WebGL; headless skrinshot uchun CDP + swiftshader).
- Natijalar halol: simulyatsiya raqami real trafik deb ko'rsatilmaydi; DQN shahar simulyatsiyasida fiks 30/30 dan ~45% yaxshi,
  lekin oddiy "uzun navbat birinchi" qoidasi bilan teng (README "Results") — ikkalasi birga yoziladi. Namunaviy ma'lumot UI'da belgilanadi.
- Umumiy (boshqa loyihalarga ham tegishli) yangi saboq chiqsa — xotiraga yozish bilan birga foydalanuvchiga
  `loyiha-shablon` repo'sining `xotira/` papkasiga qo'shishni taklif qiling.

## Yozuv uslubi
- Interfeys, izohlar, commit xabarlari — o'zbek LOTIN alifbosi, kirill aralashmaydi. Ochiq kod hujjatlari (README,
  CONTRIBUTING, SECURITY, issue'lar) — ingliz tilida asosiy, o'zbekcha bo'lim/izoh bilan.
- Izoh kodning NIMA qilishini emas, NEGA shunday qilinganini tushuntiradi.
- UI: mavjud komponentlar (`frontend/src/components/`, `dashboard/chrome.tsx`), ranglar mavzu o'zgaruvchilari; Apple uslubi,
  UI ishidan oldin `apple-design` va `emil-design-eng` ko'nikmalari yuklanadi.

## Ochiq kod va litsenziya
- Kod MIT (Behro'z Yuldoshev). Loyiha shaxsiy; "Guruh 4"/guruh mualliflik yozuvlari qaytarilmaydi.
- `data/` dagi OSM'dan olingan fayllar ODbL — atributsiya README'da; yangi xarita ma'lumoti qo'shilsa ham shunday.
- Uchinchi tomon AI ko'nikmalari (`.claude/skills/`), `xotira/`, `manba/`, `.agents/` repoga TUSHMAYDI.
- Rasm/shrift qo'shilsa — manba va litsenziyasi (`frontend/public/photos/credits.txt` kabi) bilan.
- Sirlar, server manzillari, shaxsiy e-pochta repoga yozilmaydi.

## Xavfsizlik
- API'da autentifikatsiya yo'q (simulyatsiya demosi) — SECURITY.md'da ochiq aytilgan. Haqiqiy qurilma yoki svetoforga
  ulanishdan oldin auth + rate-limit + validatsiya majburiy.
- Har yangi endpoint: pydantic validatsiya (koordinata oralig'i va h.k.), xato 4xx, simulyatsiya siklini yiqitmaydi.
- GitHub Actions commit SHA bilan qotiriladi (`# vX.Y.Z` izohi bilan); Dependabot yangilaydi.

## Texnik tuzoqlar (shu loyihada uchragan)
- FastAPI sahifalarni faqat `frontend/dist` dan beradi; build bo'lmasa 503 + yo'riqnoma. Yangi statik papka bo'lsa
  `src/api/main.py` dagi mount ro'yxatiga qo'shing (`/city` tushib qolib, prod'da xarita ko'chalarsiz qolgan).
- Jonli xarita ko'chalari `frontend/public/city/` — git'da yo'q, `scripts/build_city_tiles.py --graphml data/city_roads.graphml` yaratadi (Dockerfile ham).
- Docker konteyneri UTC — `TZ=Asia/Tashkent` Dockerfile'da; olib tashlansa hodisa vaqtlari 5 soat siljiydi.
- Python 3.14+/3.15 da ilmiy paketlar wheel'i bo'lmasligi mumkin — venv `python3.12` yoki `uv` 3.13 bilan.
- zsh `for r in "a b"; do set -- $r` so'zlarni bo'lmaydi — bunday skriptlar `bash -c` da.
- `git rm` stage qiladi: keyingi `git commit` (yo'lsiz) uni boshqa commitga qo'shib yuboradi — commit doim `-- <yo'llar>` bilan.
- Bu Mac'da global git identity yo'q: `git -c user.name=behruzbuilds -c user.email=110017984+behruzbuilds@users.noreply.github.com commit …` (repo egasi behruzbuilds; Kirito514 va ybehruzbek ham shu muallifniki, ulardan hissa qo'shilmaydi).
- `src/services/`, `src/iot/`, `src/ai/` (dqn_policy'dan tashqari) — eski prototip, server ishlatmaydi (issue #35).

## Agentlar tuzilmasi
- Asosiy sessiya — boshqaruvchi: rejalashtiradi, yadroni (simulyator, DQN, API kontrakti) o'zi yozadi,
  birlashtiradi, versiya va commit qiladi.
- `qidiruvchi` (Haiku) — faqat o'qiydi, kod bazasida izlab `fayl:qator` bilan xulosa beradi.
- `ishchi` (Sonnet) — aniq spetsifikatsiyali mustaqil vazifa; pytest/ruff/eslint/build yuritadi; commit, versiya, push, deploy QILMAYDI.
- `tekshiruvchi` (Opus) — diffni spetsifikatsiya va shu fayldagi qoidalar bo'yicha tekshiradi, faqat o'qiydi, hukm beradi.
- Parallel kod yozadigan agentlar alohida worktree'da ishlaydi; boshqaruvchi vazifani to'liq matn + qabul mezonlari + fayllar bilan beradi.
