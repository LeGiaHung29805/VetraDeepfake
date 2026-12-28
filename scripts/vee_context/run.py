"""Run C04/C05. Planning and reporting never initialize a provider."""

import argparse
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from .controller import run_local
from .ledger import Stop
from .pairs import (
    NAME,
    ROOT,
    digest,
    exclusive,
    implementation,
    previous_runs,
    read,
    require,
    verify_commitment,
)
from .report import local_report


def state(folder):
    p = read(folder / "plan.json")
    require(digest(p["manifest"]) == p["digest"], "DAMAGED_PLAN")
    return p


def plan(path, folder):
    manifest = read(path)
    rows = verify_commitment(path, manifest)
    require(
        manifest["previous"] == digest(previous_runs())
        and folder.name not in previous_runs(),
        "HISTORY_CHANGED",
    )
    if manifest["lane"] == "gemini":
        from .experiment import estimate

        overview = estimate(rows, manifest)
    else:
        overview = {
            "pairs": len(rows),
            "planned_turns": len(rows) * 4,
            "network": "loopback",
            "provider_calls": 0,
        }
    exclusive(
        folder / "plan.json",
        {
            "manifest": manifest,
            "digest": digest(manifest),
            "path": path.resolve().relative_to(ROOT.resolve()).as_posix(),
            "implementation": implementation(),
            "time": datetime.now(UTC).isoformat(),
            "estimate": overview,
        },
    )
    return {"event": "PLANNED", "pin": digest(manifest), **overview}


def resolve(folder):
    p = state(folder)
    manifest = p["manifest"]
    path = ROOT / p["path"]
    require(read(path) == manifest, "MANIFEST_CHANGED")
    return p, manifest, verify_commitment(path, manifest)


def execute(folder, lane):
    p, m, rows = resolve(folder)
    require(lane == m["lane"], "WRONG_LANE")
    if (folder / "completed.json").exists():
        return {"event": "ALREADY_COMPLETE", "sent_now": 0}
    require(p["implementation"] == implementation(), "CODE_CHANGED")
    require(m["previous"] == digest(previous_runs()), "HISTORY_CHANGED")
    if lane == "local":
        os.environ.pop("GEMINI_API_KEY", None)
        data = run_local(rows, m, folder)
    else:
        from .experiment import execute_lab

        data = execute_lab(rows, m, folder)
    require(m["previous"] == digest(previous_runs()), "HISTORY_CHANGED")
    exclusive(
        folder / "completed.json",
        {
            "release": p["digest"],
            "receipt": digest(data),
            "time": datetime.now(UTC).isoformat(),
        },
    )
    return {"event": "COMPLETE", "receipt": digest(data)}


def summarize(folder):
    p, m, rows = resolve(folder)
    if m["lane"] == "local":
        receipt = read(folder / "completed.json")
        require(
            receipt["release"] == p["digest"]
            and receipt["receipt"]
            == digest(read(folder / "predictions.json")["episodes"]),
            "INCOMPLETE_RECEIPT",
        )
        rep = local_report(rows, m, folder)
    else:
        from .experiment import lab_report

        rep = lab_report(rows, m, folder)
    rep["pin"] = p["digest"]
    rep["implementation"] = p["implementation"]
    evidence = folder / ("score-" + digest(rep)[:12] + ".json")
    if not evidence.is_file():
        exclusive(evidence, rep)
    require(read(evidence) == rep, "REPORT_MISMATCH")
    return {
        "report": evidence.as_posix(),
        "sha256": digest(rep),
        "run": folder.name,
        "status": m["status"],
    }


def status(folder):
    p = state(folder)
    overview = {
        "run": folder.name,
        "pin": p["digest"],
        "done": (folder / "completed.json").is_file(),
    }
    if p["manifest"]["lane"] == "local":
        overview["completed_arms"] = len(list(folder.glob("????????????????-?.json")))
    elif (ROOT / "outbox.sqlite3").is_file():
        from .experiment import status_lab

        overview.update(status_lab(folder.name))
    return overview


def main(argv=None):
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(dest="action", required=True)
    for name in ("plan", "status", "execute", "report"):
        a = sub.add_parser(name)
        a.add_argument("--run", required=True)
        if name == "plan":
            a.add_argument("--manifest", type=Path, required=True)
        if name == "execute":
            a.add_argument("--lane", choices=("local", "gemini"), required=True)
            a.add_argument("--only-unsent", action="store_true", required=True)
    args = cli.parse_args(argv)
    try:
        require(NAME.fullmatch(args.run), "WRONG_RUN")
        folder = ROOT / "runs" / args.run
        require(
            folder.resolve().is_relative_to(ROOT.resolve()) and not folder.is_symlink(),
            "BAD_PATH",
        )
        if args.action == "plan":
            require(not folder.exists(), "USE_STATUS")
            result = plan(args.manifest, folder)
        elif args.action == "status":
            result = status(folder)
        elif args.action == "execute":
            result = execute(folder, args.lane)
        else:
            result = summarize(folder)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (
        ValueError,
        KeyError,
        Stop,
        OSError,
        AssertionError,
        TypeError,
        IndexError,
    ) as exc:
        import re

        code = (
            str(exc)
            if re.fullmatch(r"[A-Z][A-Z_0-9]{2,65}", str(exc))
            else type(exc).__name__
        )
        print(json.dumps({"status": "BLOCKED", "reason": code}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
