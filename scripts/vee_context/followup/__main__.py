"""For a locked release only. Keep all secrets and provider error text out of logs."""

import argparse
import json
import re
import sqlite3

from backend.app.vee.gemini import ProviderError

from ..experiment import status_lab
from ..ledger import Stop
from ..pairs import require
from .offline import SCORE, archive, review
from .run import execute
from .score import report
from .study import HOME, RUN, load, plan_release


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action", choices=["plan", "status", "execute", "report", "review"]
    )
    parser.add_argument("--only-unsent", action="store_true")
    args = parser.parse_args()
    try:
        if args.action == "plan":
            result = plan_release()
        elif args.action == "status":
            result = status_lab(RUN) | {"done": (HOME / "completed.json").is_file()}
        elif args.action == "review":
            result = review()
        elif (HOME / "completed.json").is_file() and args.action in {
            "report",
            "execute",
        }:
            plan, frames, local, _saved, _receipts = archive()
            if args.action == "execute":
                require(args.only_unsent, "UNSENT_ONLY")
                result = {"event": "ALREADY_COMPLETE", "sent_now": 0}
            else:
                result = report(plan, frames, local, expected=SCORE)
        else:
            plan, frames, tasks, local = load()
            if args.action == "execute":
                require(args.only_unsent, "UNSENT_ONLY")
                result = execute(plan, frames, tasks)
            else:
                result = report(plan, frames, local)
    except (
        ValueError,
        OSError,
        KeyError,
        TypeError,
        IndexError,
        AttributeError,
        Stop,
        ProviderError,
        sqlite3.Error,
        AssertionError,
    ) as e:
        reason = (
            str(e)
            if re.fullmatch(r"[A-Z][A-Z_0-9]{2,65}", str(e))
            else type(e).__name__
        )
        print(json.dumps({"status": "BLOCKED", "reason": reason}))
        return 2
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
