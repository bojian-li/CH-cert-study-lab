#!/usr/bin/env python3
"""Local study server: docs reader + search + quiz + SQL sandbox (embedded ClickHouse via chDB).

    .venv/bin/python app/server.py [--port 8765]
"""
import argparse
import json
import mimetypes
import re
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from challenges import BY_ID, CHALLENGES  # noqa: E402
from cheats import CHEATS  # noqa: E402
from engine import Sandbox  # noqa: E402  (chdir()s into ./sandbox)
from quiz import QUIZ  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app" / "static"
CONTENT = ROOT / "content"

sandbox = None
state = {"current": None}
INDEX = {}
DOCS = {}  # slug -> dict(title, url, text, lower)


def clean_md(slug, text):
    text = re.sub(r"\A(?:>.*\n)+\n?", "", text)  # "Documentation Index" banner

    def link(m):
        path = m.group(1)
        path = re.sub(r"(?:/index)?(?:\.md)?$", "", path).rstrip("/")
        s = re.sub(r"[^A-Za-z0-9]+", "-", path).strip("-").lower()
        frag = m.group(2) or ""
        if s in DOCS:
            return f"](#/doc/{s})"
        return f"](https://clickhouse.com/docs/{path}{frag})"

    return re.sub(r"\]\((?:https://clickhouse\.com)?/docs/([^)#\s]+)(#[^)]*)?\)", link, text)


def load_content():
    global INDEX
    f = CONTENT / "index.json"
    if not f.exists():
        INDEX = {"domains": [], "related": [], "pages": [], "generated": None}
        return
    INDEX = json.loads(f.read_text())
    pages = [p for d in INDEX["domains"] for o in d["objectives"] for p in o["pages"]] + INDEX.get("related", [])
    for p in pages:
        fp = CONTENT / "docs" / f"{p['slug']}.md"
        if fp.exists() and p["slug"] not in DOCS:
            t = fp.read_text()
            DOCS[p["slug"]] = {"title": p["title"], "url": p["url"], "raw": t}
    for s, d in DOCS.items():
        d["text"] = clean_md(s, d["raw"])
        d["lower"] = d["text"].lower()


def search(q, limit=30):
    terms = [t for t in re.findall(r"\w+", q.lower()) if len(t) > 1]
    if not terms:
        return []
    out = []
    for slug, d in DOCS.items():
        title = d["title"].lower()
        score = 0
        for t in terms:
            if t in title:
                score += 25
            c = d["lower"].count(t)
            if c == 0:
                score = 0
                break
            score += min(c, 20)
        if score:
            i = d["lower"].find(terms[0])
            snip = d["text"][max(0, i - 80): i + 180].replace("\n", " ")
            out.append({"slug": slug, "title": d["title"], "score": score, "snippet": snip})
    out.sort(key=lambda r: -r["score"])
    return out[:limit]


def public_challenge(c):
    return {k: c[k] for k in ("id", "objective", "title", "difficulty", "minutes", "prompt", "hint") if k in c} | {
        "needs_internet": bool(c.get("needs_internet")), "checks": len(c["checks"]) + (1 if c.get("answer") else 0)}


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *a):
        if "--quiet" not in sys.argv:
            sys.stderr.write("%s %s\n" % (self.address_string(), fmt % a))

    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def _allowed(self, post=False):
        """Block cross-site requests: the SQL sandbox can read/write local files and reach the network,
        so any web page could otherwise drive it (CSRF / DNS rebinding). Only this app's own origin may call it."""
        port = self.server.server_address[1]
        ok_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        origin = self.headers.get("Origin")
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if (self.headers.get("Host") not in ok_hosts
                or (origin is not None and origin not in {"http://" + h for h in ok_hosts})
                or (post and ctype != "application/json")):
            self.close_connection = True  # request body (if any) is left unread
            self._json({"error": "forbidden: requests must come from this app (http://127.0.0.1:%d)" % port}, 403)
            return False
        return True

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        p, qs = u.path, urllib.parse.parse_qs(u.query)
        if not self._allowed():
            return
        try:
            if p == "/api/index":
                domains = []
                for d in INDEX["domains"]:
                    objs = []
                    for o in d["objectives"]:
                        objs.append({**o, "challenges": [c["id"] for c in CHALLENGES if c["objective"] == o["id"]],
                                     "quiz": sum(1 for q in QUIZ if q["objective"] == o["id"]),
                                     "cheat": CHEATS.get(o["id"], "")})
                    domains.append({**d, "objectives": objs})
                return self._json({"domains": domains, "generated": INDEX.get("generated"), "cert_url": INDEX.get("cert_url"),
                                   "related": INDEX.get("related", []), "docs": len(DOCS), "version": sandbox.version,
                                   "challenges": {c["id"]: public_challenge(c) for c in CHALLENGES}})
            if p.startswith("/api/doc/"):
                d = DOCS.get(p[9:])
                return self._json(d and {"title": d["title"], "url": d["url"], "markdown": d["text"]} or {"error": "not found"}, 200 if d else 404)
            if p == "/api/search":
                return self._json(search(qs.get("q", [""])[0]))
            if p == "/api/quiz":
                return self._json(QUIZ)
            if p.startswith("/api/solution/"):
                c = BY_ID[p[14:]]
                return self._json({"solution": c["solution"]})
            if p == "/api/schema":
                with sandbox.lock:
                    r = sandbox.run("SELECT database, name, engine, total_rows FROM system.tables WHERE database NOT IN ('system','information_schema','INFORMATION_SCHEMA','default') ORDER BY database, name")
                    cols = sandbox.run("SELECT database, table, name, type FROM system.columns WHERE database NOT IN ('system','information_schema','INFORMATION_SCHEMA','default') ORDER BY database, table, position")
                return self._json({"tables": r["rows"], "columns": cols["rows"], "current": state["current"],
                                   "files": sorted(str(x.relative_to(Path("data"))) for x in Path("data").glob("**/*") if x.is_file())})
            return self._static(p)
        except Exception as e:
            self._json({"error": str(e)}, 500)

    def do_POST(self):
        p = urllib.parse.urlparse(self.path).path
        if not self._allowed(post=True):
            return
        try:
            b = self._body()
            if p == "/api/query":
                with sandbox.lock:
                    return self._json({"results": sandbox.run_script(b.get("sql", ""))})
            if p == "/api/start":
                c = BY_ID[b["id"]]
                sandbox.start(c)
                state["current"] = c["id"]
                return self._json({"ok": True})
            if p == "/api/reset":
                sandbox.reset()
                state["current"] = None
                return self._json({"ok": True})
            if p == "/api/check":
                c = BY_ID[b["id"]]
                if state["current"] != c["id"]:
                    return self._json({"error": "This challenge isn't the active sandbox – press 'Reset challenge' first."}, 409)
                return self._json(sandbox.check(c, b.get("sql", "")))
            self._json({"error": "unknown endpoint"}, 404)
        except Exception as e:
            self._json({"error": str(e)}, 500)

    def _static(self, p):
        if p == "/":
            p = "/index.html"
        f = (STATIC / p.lstrip("/")).resolve()
        if not str(f).startswith(str(STATIC.resolve())) or not f.is_file():
            self.send_response(404); self.send_header("Content-Length", "0"); self.end_headers()
            return
        data = f.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", (mimetypes.guess_type(str(f))[0] or "application/octet-stream") + "; charset=utf-8" if f.suffix in (".html", ".js", ".css") else (mimetypes.guess_type(str(f))[0] or "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)


def main():
    global sandbox
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    sandbox = Sandbox()
    load_content()
    print(f"ClickHouse {sandbox.version} (chDB) sandbox ready · {len(DOCS)} doc pages loaded")
    if not DOCS:
        print("No crawled content yet – run: python3 crawler/crawl.py")
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    except OSError as e:
        sys.exit(f"Cannot listen on 127.0.0.1:{a.port} ({e.strerror}). Is the lab already running? "
                 f"Use another port: PORT=8766 ./run.sh")
    print(f"Open http://127.0.0.1:{a.port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
