"""Verify every challenge: checks FAIL on a fresh sandbox and PASS after the reference solution.
Usage: .venv/bin/python app/selftest.py [challenge-id ...]   (add --offline to skip internet ones)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from engine import Sandbox, split_statements
from challenges import CHALLENGES

args = [a for a in sys.argv[1:] if not a.startswith("--")]
offline = "--offline" in sys.argv
sb = Sandbox()
bad = 0
for c in CHALLENGES:
    if args and c["id"] not in args: continue
    if offline and c.get("needs_internet"): print("SKIP", c["id"]); continue
    try:
        sb.start(c)
        user_sql = ""
        before = sb.check(c, user_sql)
        if before["passed"]:
            print("BAD ", c["id"], "passes before any work"); bad += 1; continue
        sol = c["solution"]
        for st in sol[:-1] if c.get("answer") else sol:
            sb.run(st)
        user_sql = sol[-1] if c.get("answer") else ""
        if c.get("answer") and not c["checks"]:
            pass
        elif c.get("answer"):
            pass
        after = sb.check(c, user_sql)
        if after["passed"]:
            print("PASS", c["id"])
        else:
            bad += 1; print("FAIL", c["id"])
            for r in after["checks"]:
                if not r["ok"]: print("     -", r["msg"], "|", r.get("detail"))
    except Exception as e:
        bad += 1; print("ERR ", c["id"], str(e)[:300])
print("failures:", bad)
sys.exit(1 if bad else 0)
