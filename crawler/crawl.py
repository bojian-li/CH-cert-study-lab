#!/usr/bin/env python3
"""Crawl ClickHouse docs relevant to the Certified Developer exam.

Usage:
    python3 crawler/crawl.py --follow       # full crawl, as run.sh does (resumable; cached files skipped)
    python3 crawler/crawl.py                # seed pages only; keeps the related pages already in index.json
    python3 crawler/crawl.py --refresh      # re-download even if cached
    python3 crawler/crawl.py --domain dedup # only one exam domain

Output (under ./content):
    docs/<slug>.md      markdown source of each page (clickhouse.com serves <url>.md)
    pages/<slug>.md     non-docs pages (exam page, blog) converted to text
    index.json          domains -> objectives -> pages, consumed by the GUI
    crawl_report.txt    missing / failed pages

Standard library only. Polite: 4 workers, retry with backoff.
"""
import argparse
import html
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from topics import CERT_URL, DOCS, DOMAINS, EXTRA_PAGES, SITEMAP  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content"
UA = "Mozilla/5.0 (compatible; ch-cert-study-crawler/1.0; personal study use)"
LOCALES = r"ar|zh|ja|ru|ko|es|fr|de|pt-BR|pt-br|pt|tr|it|uk|vi|id|pl|hi"


def _ssl_context():
    """Default TLS context; if this Python has no CA bundle (python.org macOS builds before running
    'Install Certificates.command'), fall back to the OS bundle."""
    ctx = ssl.create_default_context()
    if not ctx.cert_store_stats().get("x509_ca"):
        for f in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
            if Path(f).exists():
                ctx.load_verify_locations(f)
                break
    return ctx


SSL_CTX = _ssl_context()


def http_get(url, retries=3, timeout=60):
    last = None
    for i in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CTX) as r:  # follows 30x
                return r.read().decode("utf-8", "replace"), r.geturl()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            last = e
        except Exception as e:  # network hiccup
            last = e
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                raise SystemExit(f"TLS certificate check failed for {url}: {e}\n"
                                 "Your Python has no CA certificates. On macOS run "
                                 "'/Applications/Python 3.x/Install Certificates.command', or set SSL_CERT_FILE.")
        time.sleep(1.5 * (i + 1))
    raise last


def slugify(path):
    return re.sub(r"[^A-Za-z0-9]+", "-", path.strip("/")).strip("-").lower()


def english_sitemap():
    cache = OUT / ".cache" / "sitemap_en.txt"
    if cache.exists():
        return cache.read_text().split()
    print("Fetching sitemap …")
    xml, _ = http_get(SITEMAP, timeout=180)
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    pat = re.compile(r"^%s(?:%s)/" % (re.escape(DOCS), LOCALES))
    en = [u for u in urls if not pat.match(u)]
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text("\n".join(en))
    return en


def expand(paths, sitemap_paths):
    out = []
    for p in paths:
        if p.endswith("/*"):
            pre = p[:-1]
            out += sorted(s for s in sitemap_paths if s.startswith(pre))
        else:
            out.append(p)
    return list(dict.fromkeys(out))


def title_of(md, fallback):
    m = re.search(r"^title:\s*['\"]?(.+?)['\"]?\s*$", md, re.M) or re.search(r"^#\s+(.+)$", md, re.M)
    return m.group(1).strip() if m else fallback


def fetch_doc(path, refresh):
    slug = slugify(path)
    f = OUT / "docs" / f"{slug}.md"
    url = DOCS + path
    if f.exists() and not refresh:
        md = f.read_text()
        return {"path": path, "slug": slug, "url": url, "title": title_of(md, path), "bytes": len(md), "ok": True}
    try:
        md, final = http_get(url + ".md")
    except urllib.error.HTTPError as e:
        return {"path": path, "slug": slug, "url": url, "ok": False, "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"path": path, "slug": slug, "url": url, "ok": False, "error": str(e)}
    if md.lstrip().lower().startswith("<!doctype") or "<html" in md[:200].lower():
        return {"path": path, "slug": slug, "url": url, "ok": False, "error": "got HTML, not markdown"}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(md)
    return {"path": path, "slug": slug, "url": final.removesuffix(".md"), "title": title_of(md, path),
            "bytes": len(md), "ok": True}


class _Text(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "svg", "noscript"}

    def __init__(self):
        super().__init__()
        self.buf, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag in ("h1", "h2", "h3"):
            self.buf.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.buf.append("\n- ")
        elif tag in ("p", "div", "br", "tr"):
            self.buf.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1

    def handle_data(self, d):
        if not self.skip and d.strip():
            self.buf.append(d.strip() + " ")


def fetch_page(url, refresh):
    slug = slugify(re.sub(r"^https?://", "", url))
    f = OUT / "pages" / f"{slug}.md"
    if not (f.exists() and not refresh):
        raw, _ = http_get(url)
        p = _Text()
        p.feed(html.unescape(raw) if False else raw)
        txt = re.sub(r"\n{3,}", "\n\n", "".join(p.buf)).strip()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"Source: {url}\n\n{txt}\n")
    return {"url": url, "slug": slug, "title": url.split("/")[-1].replace("-", " ").title()}


def follow_links(slug_md_files, known, sitemap_set):
    """Return doc paths linked from the seed pages that are in the English sitemap."""
    found = []
    for f in slug_md_files:
        for m in re.finditer(r"\]\((?:https://clickhouse\.com)?/docs/([^)#\s]+)", f.read_text()):
            p = m.group(1).removesuffix(".md").rstrip("/")
            if p in sitemap_set and p not in known and not re.match(r"^(%s)/" % LOCALES, p):
                found.append(p)
    return list(dict.fromkeys(found))


def vendor():
    """Download front-end libraries so the GUI works offline."""
    libs = {
        "marked.min.js": "https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js",
    }
    d = ROOT / "app" / "static" / "vendor"
    d.mkdir(parents=True, exist_ok=True)
    for name, url in libs.items():
        if not (d / name).exists():
            (d / name).write_text(http_get(url)[0])
            print("vendored", name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--domain", help="only crawl this domain id")
    ap.add_argument("--follow", action="store_true", help="follow in-docs links one hop")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    en = english_sitemap()
    sm_paths = {u[len(DOCS):].rstrip("/") for u in en if u.startswith(DOCS)}
    print(f"{len(sm_paths)} English doc pages in sitemap")

    domains = [d for d in DOMAINS if not a.domain or d["id"] == a.domain]
    plan = {}  # objective id -> paths
    for d in domains:
        for oid, _, paths in d["objectives"]:
            plan[oid] = expand(paths, sm_paths)
    unique = list(dict.fromkeys(p for ps in plan.values() for p in ps))
    print(f"Fetching {len(unique)} seed pages with {a.workers} workers …")

    results = {}

    def run(paths):
        with ThreadPoolExecutor(a.workers) as ex:
            for r in ex.map(lambda p: fetch_doc(p, a.refresh), paths):
                results[r["path"]] = r
                print(("  ok   " if r["ok"] else "  FAIL ") + r["path"] + ("" if r["ok"] else f"  ({r['error']})"))

    run(unique)

    related = {}
    if a.follow:
        seeds = [OUT / "docs" / f"{results[p]['slug']}.md" for p in unique if results[p]["ok"]]
        extra = follow_links(seeds, set(unique), sm_paths)
        # keep it bounded and relevant: skip api refs / changelogs / integrations
        extra = [p for p in extra if not re.match(r"^(cloud|integrations|clickstack|chdb|products|resources)/", p)][:300]
        print(f"Following {len(extra)} linked pages …")
        run(extra)
        related = {p: results[p] for p in extra if results[p]["ok"]}

    pages = []
    for u in EXTRA_PAGES:
        try:
            pages.append(fetch_page(u, a.refresh))
            print("  ok   " + u)
        except Exception as e:
            print(f"  FAIL {u} ({e})")

    # Merge into the existing index: a partial run (--domain X, or no --follow) must not drop
    # the domains / related pages it did not crawl this time.
    old = {}
    if (OUT / "index.json").exists():
        try:
            old = json.loads((OUT / "index.json").read_text())
        except ValueError:
            print("existing index.json is unreadable – rebuilding it from this run only")
    old_domains = {d["id"]: d for d in old.get("domains", [])}
    crawled = {
        d["id"]: {"id": d["id"], "title": d["title"], "objectives": [
            {"id": oid, "title": t,
             "pages": [{k: results[p][k] for k in ("slug", "url", "title", "bytes")}
                       for p in plan[oid] if results[p]["ok"]]}
            for oid, t, _ in d["objectives"]]}
        for d in domains}
    index = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "cert_url": CERT_URL,
        "domains": [crawled.get(d["id"]) or old_domains[d["id"]] for d in DOMAINS if d["id"] in crawled or d["id"] in old_domains],
        "related": ([{k: v[k] for k in ("slug", "url", "title", "bytes")} for v in related.values()]
                    if a.follow else old.get("related", [])),
        "pages": pages or old.get("pages", []),
    }
    (OUT / "index.json").write_text(json.dumps(index, indent=1))
    bad = [r for r in results.values() if not r["ok"]]
    (OUT / "crawl_report.txt").write_text(
        f"ok={len(results) - len(bad)} failed={len(bad)}\n" + "\n".join(f"{r['path']}\t{r['error']}" for r in bad) + "\n")
    try:
        vendor()
    except Exception as e:
        print("vendor step failed:", e)
    print(f"\nDone: {len(results) - len(bad)} pages ok, {len(bad)} failed. See content/crawl_report.txt")


if __name__ == "__main__":
    main()
