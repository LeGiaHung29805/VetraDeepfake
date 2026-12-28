"""CLI for the explicitly approved, free-only G1 continuation."""

import argparse
import json
import re
import sqlite3

from backend.app.vee.gemini import ProviderError

from ..experiment import status_lab, write_once
from ..ledger import Stop
from ..pairs import ROOT, digest, read, require
from . import build, execute, report
from .client import MODEL, VERSION


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("action", choices=["plan", "status", "execute", "report"])
    cli.add_argument("--parent", required=True)
    cli.add_argument("--anchor", required=True)
    cli.add_argument("--only-unsent", action="store_true")
    args = cli.parse_args()
    try:
        manifest, tasks, rows, m = build(args.parent)
        require(manifest["anchor"] == args.anchor, "SOURCE_MISMATCH")
        folder = ROOT / "runs" / manifest["run"]
        path = folder / "plan.json"
        if args.action == "plan":
            write_once(path, manifest)
            result = {
                "event": "PLANNED",
                "name": folder.name,
                "pin": digest(manifest),
                "model": MODEL,
                "version": VERSION,
                "slots": len(tasks),
                "authorized_usd": 0,
                "reserve_micro_usd": manifest["reserve_micro_usd"],
            }
        else:
            require(read(path) == manifest, "PLAN_CHANGED")
            if args.action == "execute":
                require(args.only_unsent, "UNSENT_ONLY")
                result = execute(manifest, tasks)
            elif args.action == "status":
                result = status_lab(folder.name) | {
                    "done": (folder / "completed.json").exists(),
                    "planned": len(tasks),
                    "pin": digest(manifest),
                }
            else:
                result = report(manifest, tasks, rows, m)
        print(json.dumps(result))
        return 0
    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        AttributeError,
        OSError,
        Stop,
        ProviderError,
        sqlite3.Error,
        AssertionError,
    ) as exc:
        reason = (
            str(exc)
            if re.fullmatch(r"[A-Z][A-Z_0-9]{2,65}", str(exc))
            else type(exc).__name__
        )
        print(json.dumps({"status": "BLOCKED", "reason": reason}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
