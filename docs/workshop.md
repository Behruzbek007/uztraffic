# OQIM AI workshop: from zero to your first pull request

A hands-on session of about 90 minutes for students and new contributors.
[O'zbekcha qisqa yo'riqnoma pastda.](#ozbekcha)

## Before the session (participants)

- A GitHub account, signed in.
- Git, Python 3.11–3.13 and Node.js 20+ installed. Check with:
  ```bash
  git --version
  python3 --version      # Windows: python --version
  node --version
  ```
- Optional but faster: clone the repository and run `pip install -r requirements.txt` at home (it downloads a few hundred MB).

## Plan

| Time | Step |
|---|---|
| 0–10 min | What OQIM AI is: the [live demo](https://oqim.numbo.uz), the DQN idea, the architecture diagram in the README |
| 10–35 min | Fork, clone, install, run the backend and the dashboard (below) |
| 35–45 min | Run the checks: tests, ruff, eslint |
| 45–55 min | Pick an issue, comment on it, create a branch |
| 55–85 min | Make the change, run the checks again, open the pull request |
| 85–90 min | Review together; what happens next |

## 1. Fork and clone

On https://github.com/Behruzbek007/uztraffic press **Fork**, then:

```bash
git clone https://github.com/<your-username>/uztraffic.git
cd uztraffic
git remote add upstream https://github.com/Behruzbek007/uztraffic.git
```

## 2. Install and run

macOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt ruff
python scripts/build_city_tiles.py --graphml data/city_roads.graphml
cd frontend && npm ci && npm run build && cd ..
python run.py
```

Windows (PowerShell): use `python -m venv venv`, `venv\Scripts\Activate.ps1` and backslashes in paths;
the rest is the same.

Open http://localhost:8000/dashboard. You should see the live map of central Tashkent.

## 3. Run the checks

```bash
python -m pytest tests
ruff check src scripts tests run.py
cd frontend && npm run lint && cd ..
```

Everything should pass (lint may print warnings; issue #27 is about those).

## 4. Pick an issue

- Open the [good first issues](https://github.com/Behruzbek007/uztraffic/labels/good%20first%20issue).
- Choose one **nobody is assigned to**, and comment "I'd like to work on this".
- Pairs are fine: one person types, the other reviews. In a workshop, agree with the facilitator
  so that two groups do not take the same issue.

```bash
git checkout -b fix/<short-name>
```

## 5. Make the change and open a pull request

```bash
# edit files, then run the checks from step 3 again
git add <changed files>
git commit -m "fix(api): validate GPS coordinates"
git push origin fix/<short-name>
```

On GitHub press **Compare & pull request**, write what you changed and how you tested it,
and add `Closes #<issue number>`. The welcome bot replies; CI starts after a maintainer approves it.

## 6. After the workshop

- The maintainer reviews your pull request; small change requests are normal.
- To update your fork later: `git fetch upstream && git rebase upstream/main`.
- Questions: [GitHub Discussions](https://github.com/Behruzbek007/uztraffic/discussions) (English or Uzbek).

## Facilitator checklist

- [ ] The day before: check that `main` CI is green and that enough unassigned good first issues exist.
- [ ] Wi-Fi works for `pip` and `npm` (or ask people to install at home).
- [ ] Assign issues as people comment, so nobody duplicates work.
- [ ] Review the pull requests within a day or two; fast feedback is what brings people back.

---

<a id="ozbekcha"></a>

## O'zbekcha qisqacha

1. **Tayyorgarlik:** GitHub akkaunti; Git, Python 3.11–3.13 va Node.js 20+ o'rnatilgan bo'lsin.
2. **Fork va clone:** repo sahifasida **Fork** → o'z nusxangizni `git clone` qiling (yuqoridagi 1-qadam).
3. **O'rnatish va ishga tushirish:** 2-qadamdagi buyruqlar; http://localhost:8000/dashboard da xarita chiqishi kerak.
4. **Tekshiruvlar:** `pytest`, `ruff`, `npm run lint` (3-qadam).
5. **Vazifa tanlash:** [good first issue](https://github.com/Behruzbek007/uztraffic/labels/good%20first%20issue)lardan hech kimga biriktirilmaganini tanlab, ostiga "I'd like to work on this" deb yozing.
6. **O'zgarish va PR:** alohida branch'da ishlang, tekshiruvlarni qayta yurgizing, PR oching va `Closes #raqam` yozing.
7. **Savollar:** [Discussions](https://github.com/Behruzbek007/uztraffic/discussions) bo'limida, o'zbek yoki ingliz tilida.
