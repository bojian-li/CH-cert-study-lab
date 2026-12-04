"""Embedded ClickHouse sandbox (chDB) + challenge checker."""
import json
import os
import shutil
import threading
from pathlib import Path

from chdb import session as chsession

ROOT = Path(__file__).resolve().parent.parent
SANDBOX = ROOT / "sandbox"
SYSTEM_DBS = {"system", "information_schema", "INFORMATION_SCHEMA", "default"}
ABS_TOL = 0.01  # fractional results: allow rounding noise only


def split_statements(sql: str):
    """Split on ';' outside quotes/comments. Good enough for a SQL editor."""
    out, buf, i, n = [], [], 0, len(sql)
    q = None
    while i < n:
        c = sql[i]
        if q:
            buf.append(c)
            if c == "\\" and i + 1 < n:
                buf.append(sql[i + 1]); i += 1
            elif c == q:
                q = None
        elif c in "'\"`":
            q = c; buf.append(c)
        elif c == "-" and sql[i:i + 2] == "--":
            j = sql.find("\n", i); j = n if j < 0 else j
            i = j; continue
        elif c == "/" and sql[i:i + 2] == "/*":
            j = sql.find("*/", i + 2); i = n if j < 0 else j + 2; continue
        elif c == ";":
            s = "".join(buf).strip()
            if s: out.append(s)
            buf = []
        else:
            buf.append(c)
        i += 1
    s = "".join(buf).strip()
    if s: out.append(s)
    return out


class Sandbox:
    def __init__(self):
        self.lock = threading.RLock()
        SANDBOX.mkdir(exist_ok=True)
        os.chdir(SANDBOX)  # so file('data/x.csv') resolves like in the exam's working dir
        (SANDBOX / "data").mkdir(exist_ok=True)
        self.sess = chsession.Session(str(SANDBOX / "db"))
        self.version = self._scalar("SELECT version()")
        self.reset()

    # -- low level -------------------------------------------------------------------
    def _raw(self, sql, fmt="JSONCompact"):
        return self.sess.query(sql, fmt)

    def _scalar(self, sql):
        return json.loads(str(self._raw(sql)))["data"][0][0]

    def run(self, sql: str):
        """Run one statement; returns dict(meta, rows, elapsed, rows_read) or raises."""
        res = self._raw(sql)
        txt = str(res)
        if not txt.strip():
            return {"meta": [], "rows": [], "message": "OK", "elapsed": None}
        d = json.loads(txt)
        st = d.get("statistics", {})
        return {"meta": d.get("meta", []), "rows": d.get("data", []), "total": d.get("rows", 0),
                "elapsed": st.get("elapsed"), "rows_read": st.get("rows_read"), "bytes_read": st.get("bytes_read")}

    def run_script(self, sql: str):
        results = []
        for st in split_statements(sql):
            try:
                r = self.run(st); r["sql"] = st
            except Exception as e:  # ClickHouse errors surface as RuntimeError
                r = {"sql": st, "error": str(e).strip()}
                results.append(r)
                break
            results.append(r)
        return results

    # -- sandbox lifecycle -------------------------------------------------------------
    def reset(self):
        with self.lock:
            dbs = [r[0] for r in json.loads(str(self._raw("SHOW DATABASES")))["data"]]
            for d in dbs:
                if d not in SYSTEM_DBS:
                    self._raw(f"DROP DATABASE IF EXISTS `{d}` SYNC")
            for t in [r[0] for r in json.loads(str(self._raw("SELECT name FROM system.tables WHERE database='default'")))["data"]]:
                self._raw(f"DROP TABLE IF EXISTS default.`{t}` SYNC")
            shutil.rmtree(SANDBOX / "data", ignore_errors=True)
            (SANDBOX / "data").mkdir()
            self._raw("CREATE DATABASE lab")
            self._raw("USE lab")

    def start(self, challenge):
        with self.lock:
            self.reset()
            for st in challenge["setup"]:
                self._raw(st)
            self._raw("USE lab")

    # -- checking ----------------------------------------------------------------------
    @staticmethod
    def _norm(v):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        if isinstance(v, str):
            try:
                return float(v)
            except ValueError:
                return v
        if isinstance(v, bool):
            return float(v)
        return v

    @classmethod
    def _eq(cls, a, b, tol=None):
        """tol=None: whole numbers must match exactly, fractions within ABS_TOL (rounding noise).
        tol=x: any numeric value may differ by a relative x (challenges that allow approximate functions)."""
        a, b = cls._norm(a), cls._norm(b)
        if isinstance(a, float) and isinstance(b, float):
            if tol is not None:
                return abs(a - b) <= tol * max(1.0, abs(b))
            if a.is_integer() and b.is_integer():
                return a == b
            return abs(a - b) <= ABS_TOL + 1e-6 * abs(b)
        if isinstance(a, list) and isinstance(b, list):
            return len(a) == len(b) and all(cls._eq(x, y, tol) for x, y in zip(a, b))
        return str(a) == str(b)

    @classmethod
    def _sorted(cls, rows):
        key = lambda r: json.dumps([str(cls._norm(x)) if not isinstance(cls._norm(x), float) else round(cls._norm(x), 1) for x in r])
        return sorted(rows, key=key)

    @classmethod
    def rows_equal(cls, got, exp, ordered, tol=None):
        if len(got) != len(exp):
            return False
        if not ordered:
            got, exp = cls._sorted(got), cls._sorted(exp)
        return all(cls._eq(g, e, tol) for g, e in zip(got, exp))

    def check(self, challenge, user_sql: str = ""):
        report = []
        with self.lock:
            self._raw("USE lab")
            for c in challenge.get("checks", []):
                item = {"msg": c["msg"], "ok": False}
                try:
                    for p in c.get("pre", []):
                        self._raw(p)
                    got = self.run(c["sql"])["rows"]
                    if "expect_sql" in c:
                        exp = self.run(c["expect_sql"])["rows"]
                    else:
                        exp = [[c["expect"]]]
                    item["ok"] = self.rows_equal(got, exp, True)
                    if not item["ok"]:
                        item["detail"] = f"expected {json.dumps(exp)[:200]}, got {json.dumps(got)[:200]}"
                except Exception as e:
                    item["detail"] = str(e).strip()[:300]
                report.append(item)

            if challenge.get("answer"):
                item = {"msg": "your query returns the expected result", "ok": False}
                stmts = split_statements(user_sql or "")
                if not stmts:
                    item["detail"] = "Write your query in the editor first – the last statement is compared."
                else:
                    try:
                        got = self.run(stmts[-1])["rows"]
                        exp = self.run(challenge["answer"])["rows"]
                        item["ok"] = self.rows_equal(got, exp, challenge.get("ordered", False), challenge.get("tolerance"))
                        if not item["ok"]:
                            if len(got) != len(exp):
                                item["detail"] = (f"expected {len(exp)} rows, got {len(got)}. First expected row: "
                                                  f"{json.dumps(exp[0]) if exp else '-'}; first row you returned: {json.dumps(got[0]) if got else '-'}")
                            else:
                                if not challenge.get("ordered"):
                                    got, exp = self._sorted(got), self._sorted(exp)
                                k = next((i for i, (g, e) in enumerate(zip(got, exp)) if not self._eq(g, e, challenge.get("tolerance"))), 0)
                                item["detail"] = (f"row count matches ({len(exp)}), but row {k + 1} differs"
                                                  f"{'' if challenge.get('ordered') else ' (rows compared after sorting)'}: "
                                                  f"expected {json.dumps(exp[k])}, you returned {json.dumps(got[k])}")
                    except Exception as e:
                        item["detail"] = str(e).strip()[:300]
                report.append(item)
        return {"passed": all(r["ok"] for r in report) and bool(report), "checks": report}
