"""Dev journal. Reuse the original unique-wire and in-flight constraints."""

from time import sleep

from ..experiment import write_once
from ..ledger import Journal, Stop
from ..lite import TERMINAL, snapshot
from ..lite.client import MODEL, VERSION, access, hold, price, wire
from ..pairs import ROOT, digest, read, require
from .client import DevClient
from .study import HOME, LIMIT, RUN, check_prior, verify


class DevJournal(Journal):
    def free_day(self, step, now=None):
        require(step == "G1", "G1_ONLY")
        period = super().free_day(step, now)
        # Count all known Lite requests by this lab, never against a different model.
        # 16 pre-existing + 72 dev is a local ceiling, not a claim about Studio quota.
        used = self.db.execute(
            """SELECT count(*) FROM calls WHERE sent>=? AND sent<?
            AND (run LIKE '%-lite' OR run LIKE 'ctx-fu-%' OR json_extract(data,'$.model')=?)""",
            (period["from_utc"], period["until_utc"], MODEL),
        ).fetchone()[0]
        return period | {"used": used, "limit": 16 + LIMIT, "snapshot": False}


def receipts(plan, rows):
    require(len(rows) <= len(plan["slots"]), "INVALID_COUNT")
    pin = digest(plan)
    by_turn = {}
    for s, r in zip(plan["slots"], rows):
        if r["state"] == "IN_FLIGHT":
            raise Stop("BUSY_OR_UNCERTAIN")
        info = r["data"]
        require(
            r["run"] == RUN == plan["run"]
            and r["done"]
            and r["state"] in TERMINAL
            and r["task"] == digest([pin, s])
            and r["step"] == "G1"
            and r["wire"] == s["wire"] == info["request"]
            and r["hold"] == s["hold"]
            and info["variant"] == s["variant"]
            and info["frame"] == s["frame"]
            and info["kind"] == "LIVE"
            and info["access"] == "FREE"
            and info["verified_utc"]
            and info["model"] == MODEL
            and info["version"] == VERSION
            and info["metadata"]["name"] == "models/" + MODEL
            and info["metadata"]["version"] == VERSION
            and info.get("reported_version")
            in {None, MODEL, VERSION, "gemini-" + VERSION},
            "BAD_DEV_RECEIPT",
        )
        if r["state"] == "SUCCEEDED":
            require(
                info["complete"]
                and "error" not in info
                and "value" in info
                and "response_digest" in info
                and 0 <= info["ms"] <= 10_000,
                "BAD_REPLY",
            )
        else:
            require(info.get("error") and "value" not in info, "BAD_FAILURE")
        usage = info.get("usage", {})
        require(
            r["paid"] == price(usage.get("input"), usage.get("output")), "BAD_USAGE"
        )
        by_turn[(s["ref"], s["variant"])] = r
    require(len(by_turn) == len(rows), "REPEATED_TURN")
    return by_turn


def seal(plan, rows):
    return {"pin": digest(plan), "receipt": digest(rows), "total": len(rows)}


def checked(plan):
    cfg, rows = snapshot(RUN)
    require(
        (not rows and not cfg)
        or (cfg and cfg["pin"] == digest(plan) and cfg["halt"] != "REVOKED"),
        "INVALID_RUN",
    )
    receipts(plan, rows)
    done = (HOME / "completed.json").exists()
    if done:
        require(
            len(rows) == LIMIT and read(HOME / "completed.json") == seal(plan, rows),
            "BAD_SEAL",
        )
    return rows, done


def execute(plan, frames, tasks):
    pin = digest(plan)
    initial, done = checked(plan)
    if done:
        return {"event": "ALREADY_COMPLETE", "sent_now": 0}
    require(len(plan["slots"]) == len(tasks) == LIMIT, "BAD_BATCH")
    access(pin)
    client = None
    with DevJournal(
        ROOT, run=RUN, pin=pin, budget=plan["reserve"], generation=LIMIT, embedding=1
    ) as db:
        if halt := db.settings()["halt"]:
            raise Stop(halt)
        for pos in range(len(initial), LIMIT):
            slot, call = plan["slots"][pos], tasks[pos]
            require(
                slot["wire"] == wire(call.body) and slot["hold"] == hold(call),
                "INPUT_CHANGE",
            )
            wait = db.delay("G1")
            if wait:
                sleep(wait + 0.06)
            verify(plan)
            access(pin)
            if client is None:
                client = DevClient(pin)
                verify(plan)
            access(pin)
            key = digest([pin, slot])
            db.begin(key, "G1", slot["hold"], slot["wire"], free=True)
            state, data, paid = client.collect(slot, call, frames[slot["ref"]])
            try:
                verify(plan)
            except (ValueError, OSError, Stop, KeyError, TypeError):
                db.revoke()
                raise Stop("REVOKED") from None
            db.end(key, state, data, paid)
            print(
                "DEV",
                pos + 1,
                slot["variant"],
                state,
                data.get("error", ""),
                flush=True,
            )
            if halt := db.settings()["halt"]:
                raise Stop(halt)
            if state == "FAILED":
                raise Stop("PROVIDER_STOP")
        final = db.rows()
        require(len(receipts(plan, final)) == LIMIT, "NOT_COMPLETE")
        check_prior()
        write_once(HOME / "completed.json", seal(plan, final))
        return {
            "event": "COMPLETE",
            "sent_now": len(final) - len(initial),
            "total": len(final),
        }
