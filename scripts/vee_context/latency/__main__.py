"""Offline unless explicitly run on the authorized host with a sealed release."""

import argparse
import getpass
import os
import sys
import time

from backend.app.vee.gemini import ProviderError

from ..ledger import Stop
from ..pairs import digest, exclusive, read, require
from .loopback import Local
from .plan import HOME, choose, journal, lock, permitted, verify
from .runtime import Transport


def execute(pin, stage):
    require(
        not os.environ.get("CI") and os.getenv("VETRA_LATENCY_CREDIT") == "1",
        "DISABLED",
    )
    pilot, arms = verify(pin)
    with journal(pin) as book:
        existing = book.rows()
        if stage == "pilot":
            series = pilot
        else:
            require(
                [r["task"] for r in existing[: len(pilot)]] == [c.key for c in pilot],
                "PILOT_INCOMPLETE",
            )
            selected = choose(existing[: len(pilot)])
            selection = {
                "arm": selected,
                "pilot": digest(existing[: len(pilot)]),
                "pin": pin,
            }
            file = HOME / "selected.json"
            if not file.exists():
                exclusive(file, selection)
            require(read(file) == selection, "SELECTION_CHANGED")
            series = pilot + arms[selected]
        require(
            [r["wire"] for r in existing] == [c.wire for c in series[: len(existing)]]
            and all(r["state"] != "IN_FLIGHT" for r in existing)
            and not book.status()["halt"],
            "SEALED_OR_UNCERTAIN",
        )
        remaining = series[len(existing) :]
        if not remaining:
            print("COMPLETE", len(existing))
            return
        permitted()
        print("New slots", len(remaining), flush=True)
        secret = os.environ.pop("GEMINI_API_KEY", "")
        if not secret and sys.stdin.isatty():
            secret = getpass.getpass("Credential (hidden) ")
        client = Transport(secret.strip())
        del secret
        try:
            cards = {
                model: client.metadata(model)
                for model in sorted({c.model for c in remaining})
            }
            with Local() as local:
                for i, call in enumerate(remaining, len(existing) + 1):
                    permitted()
                    t0 = time.monotonic()

                    def live(call=call):
                        permitted()
                        return call.case.signals, ()

                    state, record, paid = local.trial(call, client, book, live)
                    record.update(kind="LIVE", metadata=cards[call.model])
                    book.end(call.key, state, record, paid)
                    print(
                        i,
                        call.arm,
                        record["result"],
                        record.get("error", "OK"),
                        record["ready_ms"],
                        flush=True,
                    )
                    if book.status()["halt"] or record.get("error") in {
                        "HTTP_400",
                        "WIRE_CHANGED",
                        "DENIED",
                        "STALE",
                    }:
                        raise Stop("STOPPED")
                    if i < len(series):
                        time.sleep(max(0, 1.5 - (time.monotonic() - t0)))
        finally:
            client.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("lock", "pilot", "confirm", "report"))
    parser.add_argument("--pin")
    args = parser.parse_args()
    if args.action == "lock":
        lock()
    elif args.action == "report":
        from .report import report

        report()
    elif args.pin:
        execute(args.pin, args.action)
    else:
        parser.error("Supply the approved manifest digest")


if __name__ == "__main__":
    try:
        main()
    except (Stop, ProviderError, ValueError) as err:
        code = str(err)
        print(
            code
            if code.isascii()
            and code.replace("_", "").isalnum()
            and code.isupper()
            and len(code) < 48
            else "INVALID"
        )
        sys.exit(1)
