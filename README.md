# ClickHouse Certified Developer – Study Lab

A local study app for the hands-on [ClickHouse Certified Developer exam](https://clickhouse.com/learn/certification)
(5 domains, 21 objectives, 2 hours, done in `clickhouse-client` with the docs open).

It runs in your browser and gives you:
- 29 hands-on labs with a real ClickHouse engine and automatic grading
- a 58-question concept quiz and a cheat sheet for each objective
- a timed mock exam
- 401 ClickHouse doc pages you can read and search offline

Everything runs on your own machine. No ClickHouse server or account is needed.

---

## 1. Prerequisites

| You need | How to check | If it's missing |
|---|---|---|
| **macOS or Linux** | – | Windows isn't tested. WSL (Ubuntu) should work. |
| **Python 3.9 or newer** | `python3 --version` | macOS: `xcode-select --install` (includes Python 3.9) or install from [python.org](https://www.python.org/downloads/). Linux: `sudo apt install python3 python3-venv` |
| **git** | `git --version` | macOS: `xcode-select --install`. Linux: `sudo apt install git` |
| **Internet, first run only** | – | Needed once to download chDB (embedded ClickHouse) |
| **About 600 MB of free disk space** | – | Mostly the Python environment in `.venv/` |
| **A modern browser** | – | Chrome, Firefox, Safari or Edge |

## 2. Download

```bash
git clone https://github.com/bojian-li/CH-cert-study-lab.git
cd CH-cert-study-lab
```

## 3. First run

```bash
./run.sh
```

The first run takes a few minutes. The script:
1. creates a Python virtual environment in `.venv/`
2. installs chDB into it (this is the large download)
3. starts the app

When you see this, it's ready:

```
Open http://127.0.0.1:8765
```

Open **http://127.0.0.1:8765** in your browser. Leave the terminal window open: closing it stops the app.

> The ClickHouse docs (`content/`) are already in the repo, so you don't need to crawl anything.

**Suggested first steps in the app**
1. **Dashboard**: see the exam blueprint and your progress.
2. Pick an objective in the left sidebar and read its **cheat sheet**.
3. Open a **practice lab**, write SQL in the editor (⌘/Ctrl+Enter runs it) and press **✅ Check my work**.
4. Try the **Concept quiz**. When you feel ready, take a **Mock exam** (2-hour timer; hints and solutions are hidden until you finish).

## 4. Everyday use

| To | Do |
|---|---|
| **Start** the app | `cd CH-cert-study-lab` then `./run.sh`, and open http://127.0.0.1:8765 |
| **Stop** the app | Press **Ctrl+C** in the terminal |
| Use **another port** | `PORT=8766 ./run.sh`, then open http://127.0.0.1:8766 |

Later starts take a few seconds. Nothing is downloaded again.

**Where your data lives**
- **Progress** (solved labs, quiz scores, exam history, editor drafts) is saved in your **browser**, not in files.
  It is per browser: a different browser or a private window starts fresh.
  To reset it, clear this site's data in the browser (for example Chrome: site settings for 127.0.0.1 → Delete data).
- **Sandbox tables** live in `sandbox/`. They are wiped every time you start the app or open a lab, so don't keep anything important there.

## 5. Updating

```bash
cd CH-cert-study-lab
git pull
./run.sh
```

Then hard-refresh the browser tab (⌘+Shift+R on macOS, Ctrl+Shift+R on Windows/Linux) so it loads the new version.

## 6. Troubleshooting

| Problem | Fix |
|---|---|
| `permission denied: ./run.sh` | `chmod +x run.sh`, or run `bash run.sh` |
| `Cannot listen on 127.0.0.1:8765 (Address already in use)` | The app is already running in another terminal: use that, or start on another port with `PORT=8766 ./run.sh` |
| `python3: command not found`, or an error about `venv` / `ensurepip` | Install Python (see Prerequisites). On Debian/Ubuntu also run `sudo apt install python3-venv`, then `rm -rf .venv` and run `./run.sh` again |
| chDB install fails or times out | Check your internet connection, then `rm -rf .venv` and run `./run.sh` again |
| Page looks broken or out of date after `git pull` | Hard-refresh the tab (⌘+Shift+R / Ctrl+Shift+R) |
| A lab says *"This challenge isn't the active sandbox"* | Press **↺ Reset challenge** on that lab |
| The **S3 / cloud storage** lab fails | It needs internet. The mock exam leaves it out unless you tick "include internet tasks" |

---

## Good to know

* **This is chDB, not `clickhouse-client`.** `file()`, `s3()` and `INSERT … SELECT` behave the same. `INSERT … FROM INFILE`
  and other client-only features don't work here, so practise those once against a real server (`clickhousectl`, or a ClickHouse Cloud trial).
* **One shared sandbox:** opening a lab resets it to that lab's starting tables. Your SQL in the editor is kept.
* **Grading** compares results: whole numbers must match exactly, and fractional values must be within 0.01.
  Labs that allow approximate functions (such as `uniq` or `quantile`) say so and use a relative tolerance.
* **Security:** the app only listens on 127.0.0.1 (your machine) and rejects requests from other websites. The SQL sandbox
  can read and write files and reach the network as your user (for example `file('/any/path')` or `url()`), so don't expose the port to other machines.
* The docs were crawled from clickhouse.com for study use.

## For maintainers

```bash
.venv/bin/python app/selftest.py [--offline]   # check every lab against its reference solution (stop the app first)
python3 crawler/crawl.py --follow              # re-crawl the docs (also: --refresh, --domain dedup)
```

Partial crawls (`--domain X`, or without `--follow`) keep the rest of `content/index.json`.

| Path | Purpose |
|---|---|
| `run.sh` | One-step launcher: creates `.venv`, installs dependencies, starts the server |
| `app/server.py` | Local web server (docs reader, search, quiz, sandbox API) |
| `app/engine.py` | Embedded ClickHouse via [chDB](https://github.com/chdb-io/chdb) and the auto-grader |
| `app/challenges.py` | The 29 labs: setup SQL, checks, reference solutions |
| `app/quiz.py`, `app/cheats.py` | The 58 quiz questions and the cheat sheet for each objective |
| `app/static/` | The browser front end (`vendor/marked.min.js` renders the markdown) |
| `crawler/topics.py` | Maps the exam blueprint to doc pages (edit this to add pages) |
| `crawler/crawl.py` | Standard-library crawler: reads the docs sitemap, fetches each page's `.md` source, follows one hop of links, writes `content/` |
| `content/` | Crawled docs (`docs/`), exam and blog pages (`pages/`), `index.json`, `crawl_report.txt` |
