"""ga4: login | extract | analyze | report | all."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="ga4", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    lg = sub.add_parser("login", help="sign in to Google in the browser and pick a billing project")
    lg.add_argument("--project", help="use this Google Cloud project id for query billing (sandbox is free)")
    sub.add_parser("extract", help="run the two BigQuery queries (dry-run estimated first) into data/*.parquet")
    sub.add_parser("report", help="analysis -> reports/findings.md, reports/memo.md, reports/dashboard.html")
    sub.add_parser("all", help="extract + report")
    a = ap.parse_args(argv)
    if a.cmd == "login":
        from . import auth
        if a.project:
            auth.save_project(a.project)
        projects = auth.login()
        print("signed in. projects you can query from:", ", ".join(projects) or "(none)")
        print("using:", auth.project_id() or "NONE - create a project at console.cloud.google.com, then: python -m ga4 login --project <id>")
        return 0 if auth.project_id() else 1
    if a.cmd in ("extract", "all"):
        from . import auth, extract
        stats = extract.run(auth.client(), ROOT / "data")
        (ROOT / "data" / "extract_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
        if a.cmd == "extract":
            return 0
    if a.cmd in ("report", "all"):
        from . import analysis, report
        res = analysis.everything(ROOT / "data")
        for path in report.build(res, ROOT / "reports"):
            print("wrote", path)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
