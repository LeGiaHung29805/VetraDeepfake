"""A separate, immutable G1 continuation for four untouched pairs. Parent results stay sealed."""

import json
import sqlite3
from collections import Counter
from pathlib import Path
from time import sleep

from ..experiment import (
    LIST_HOLD,
    estimate,
    prepare,
    routes,
    source_data,
    write_once,
)
from ..ledger import Journal, Stop
from ..measure import accounting, paired
from ..pairs import (
    NAME,
    ROOT,
    digest,
    implementation,
    previous_runs,
    read,
    require,
    rights,
)
from ..report import live_cost
from ..run import compatible, resolve
from .client import MODEL, TERMS, VERSION, Client, access, hold, price, wire

TRANSFER = "G1_CONTINUED_IN_LITE"
TERMINAL = {"SUCCEEDED", "REJECTED", "UNKNOWN_SENT", "FAILED"}


def runner():
    # The sealed 3.6 implementation has its own digest. Bind the extension separately.
    return digest(
        {
            p.name: p.read_text(encoding="utf8")
            for p in Path(__file__).parent.glob("*.py")
        }
    )


def records(conn, name):
    return [
        dict(r) | {"data": json.loads(r["data"])}
        for r in conn.execute("SELECT * FROM calls WHERE run=? ORDER BY rowid", (name,))
    ]


def snapshot(name):
    uri = (ROOT / "outbox.sqlite3").resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("BEGIN")
        return conn.execute(
            "SELECT * FROM runs WHERE run=?", (name,)
        ).fetchone(), records(conn, name)
    finally:
        conn.close()


def unfinished(tasks, prior):
    """Transfer the exact suffix, never an error, an in-flight slot, or a selected example."""
    require(
        all(r["state"] in TERMINAL and r["done"] for r in prior), "UNCERTAIN_PARENT"
    )
    require(
        Counter(r["step"] for r in prior)
        == {"EMB": 62, "G1": 32, "G2": 8, "G4a": 8, "G4b": 4},
        "WRONG_BATCH",
    )
    sequence = [c.wire for _, _, c in tasks]
    done = [r["wire"] for r in prior if r["step"] != "EMB"]
    require(
        len(sequence) == len(set(sequence)) == 68 and sequence[: len(done)] == done,
        "WRONG_PREFIX",
    )
    tail = tasks[len(done) :]
    turns = Counter((i // 2, i % 2, n) for i, n, _ in tail)
    require(
        len(tail) == TERMS["max_calls"]
        and all(c.step == "G1" and 0 <= i < 24 and n in (0, 1) for i, n, c in tail)
        and len(turns) == len(tail)
        and len({i // 2 for i, _, _ in tail}) == 4,
        "NOT_FOUR_G1_PAIRS",
    )
    return tail


def authorize_source(name, plan, m, target):
    base = ROOT / "runs" / name
    source = ROOT / "runs" / m["source"]["run"]
    release = ROOT / plan["path"]
    require(
        not (ROOT / "STOP").exists()
        and not (base / "completed.json").exists()
        and not any(
            (x / "revoked").exists() for x in (base, source, release.parent, target)
        ),
        "REVOKED",
    )
    require(
        read(release) == m
        and digest(read(release.parent / "inputs.json")) == m["inputs"],
        "INPUT_CHANGE",
    )
    require(
        digest(read(source / "completed.json")) == m["source"]["receipt"],
        "HISTORY_CHANGED",
    )
    rights(m["rights"], "generate")


def build(name):
    run = name + "-lite"
    require(bool(NAME.fullmatch(name) and NAME.fullmatch(run)), "BAD_RUN")
    target = ROOT / "runs" / run
    plan, m, rows = resolve(ROOT / "runs" / name)
    require(
        m["status"] == "PILOT" and m["lane"] == "gemini" and compatible(plan, "gemini"),
        "WRONG_PARENT",
    )
    authorize_source(name, plan, m, target)
    require(m["previous"] == digest(previous_runs()), "HISTORY_CHANGED")
    estimate(rows, m)
    settings, prior = snapshot(name)
    require(
        settings
        and settings["pin"] == plan["digest"]
        and settings["halt"] in (None, TRANSFER),
        "PARENT_BLOCKED",
    )
    _, stories, _, views = prepare(rows, m["source"]["run"])
    _, vectors, _ = accounting(rows, views, prior)
    tasks = unfinished(list(routes(rows, views, vectors)), prior)
    families = {stories[i // 2]["family"] for i, _, _ in tasks}
    require(len(families) == 4, "INCOMPLETE_FAMILY")
    slots = [
        {"source": c.wire, "wire": wire(c.body), "hold": hold(c)} for _, _, c in tasks
    ]
    require(len({x["wire"] for x in slots}) == len(slots), "DUPLICATE_WIRE")
    require(
        all(
            r["data"].get("kind") == "LIVE" and r["data"].get("access") == "FREE"
            for r in prior
        ),
        "BAD_PARENT_RECEIPT",
    )
    cost = sum(r["hold"] if r["paid"] is None else r["paid"] for r in prior)
    cap = sum(x["hold"] for x in slots)
    require(
        cost + cap <= LIST_HOLD
        and len(tasks) + 52 <= m["generation"]
        and m["budget"] == 0,
        "LIMIT_REACHED",
    )
    manifest = {
        "run": run,
        "parent": name,
        "release": plan["digest"],
        "profile": TERMS,
        "anchor": digest(prior),
        "base": implementation(),
        "extension": runner(),
        "prior_micro_usd": cost,
        "reserve_micro_usd": cap,
        "slots": slots,
    }
    return manifest, tasks, rows, m


class LiteJournal(Journal):
    """Reserve against the same outbox with a distinct, strictly limited model allowance."""

    def free_day(self, step, now=None):
        require(step == "G1", "G1_ONLY")
        day = super().free_day(step, now)
        # Ignore the 3.6 Flash and embedding counters. Charge all Lite attempts, including timeouts.
        used = self.db.execute(
            """SELECT count(*) FROM calls WHERE run LIKE '%-lite'
            AND sent>=? AND sent<?""",
            (day["from_utc"], day["until_utc"]),
        ).fetchone()[0]
        return day | {"limit": TERMS["max_calls"], "used": used, "snapshot": False}

    def transfer(self, manifest):
        with self.lock():
            name = manifest["parent"]
            parent = self.db.execute(
                "SELECT pin,halt FROM runs WHERE run=?", (name,)
            ).fetchone()
            require(
                self.run == name + "-lite" == manifest["run"]
                and self.settings()["pin"] == digest(manifest)
                and parent
                and parent["pin"] == manifest["release"]
                and parent["halt"] in (None, TRANSFER)
                and not self.settings()["halt"],
                "TRANSFER_BLOCKED",
            )
            require(
                digest(records(self.db, name)) == manifest["anchor"], "PARENT_CHANGED"
            )
            # Even the original binary will see this stop before it can reserve another wire.
            self.db.execute("UPDATE runs SET halt=? WHERE run=?", (TRANSFER, name))


def checked_rows(manifest, tried):
    require(len(tried) <= len(manifest["slots"]), "TOO_MANY_TASKS")
    calls = {}
    for slot, row in zip(manifest["slots"], tried):
        if row["state"] == "IN_FLIGHT":
            raise Stop("BUSY_OR_UNCERTAIN")
        info = row["data"]
        expected = slot["wire"]
        require(
            row["run"] == manifest["run"]
            and row["state"] in TERMINAL
            and row["done"]
            and row["step"] == "G1"
            and row["wire"] == expected == info.get("request")
            and row["task"] == digest([digest(manifest), slot])
            and row["hold"] == slot["hold"]
            and info.get("original_slot") == slot["source"]
            and info.get("kind") == "LIVE"
            and info.get("access") == "FREE"
            and info.get("model") == MODEL
            and info.get("version") == VERSION
            and info["metadata"]["name"] == "models/" + MODEL
            and info["metadata"]["version"] == VERSION
            and info.get("reported_version")
            in {None, MODEL, VERSION, "gemini-" + VERSION},
            "BAD_LITE_RECEIPT",
        )
        if row["state"] == "SUCCEEDED":
            require(
                info.get("complete") and "value" in info and "error" not in info,
                "BAD_LITE_RECEIPT",
            )
        else:
            require("value" not in info and info.get("error"), "BAD_LITE_RECEIPT")
        u = info.get("usage", {})
        require(row["paid"] == price(u.get("input"), u.get("output")), "BAD_USAGE")
        # The scorer joins by the original slot. The actual request hash and model are never changed.
        calls[slot["source"]] = row
    return calls


def execute(manifest, tasks):
    pin = digest(manifest)
    name = manifest["parent"]
    target = ROOT / "runs" / manifest["run"]
    if (target / "completed.json").exists():
        require(
            read(target / "completed.json")
            == {"pin": pin, "receipt": digest(snapshot(manifest["run"])[1])},
            "RECEIPT_MISMATCH",
        )
        return {"event": "ALREADY_COMPLETE", "sent_now": 0}
    require(
        len(tasks) == len(manifest["slots"]) == TERMS["max_calls"]
        and manifest["profile"] == TERMS,
        "PLAN_CHANGED",
    )
    access(pin)
    client = None
    with LiteJournal(
        ROOT,
        run=manifest["run"],
        pin=pin,
        budget=manifest["reserve_micro_usd"],
        generation=len(tasks),
        embedding=1,
    ) as db:
        if db.settings()["halt"]:
            raise Stop(db.settings()["halt"])
        current = checked_rows(manifest, db.rows())
        require(not current or snapshot(name)[0]["halt"] == TRANSFER, "UNCLAIMED")
        for pos, (_, _, call) in enumerate(tasks):
            if call.wire in current:
                continue
            slot = manifest["slots"][pos]
            require(
                slot
                == {"source": call.wire, "wire": wire(call.body), "hold": hold(call)},
                "INPUT_CHANGE",
            )
            wait = db.delay("G1")
            if wait:
                sleep(wait + 0.05)
            require(
                build(name)[0] == manifest and read(target / "plan.json") == manifest,
                "PILOT_CHANGED",
            )
            access(pin)
            if client is None:
                client = Client(pin)
                require(
                    build(name)[0] == manifest
                    and read(target / "plan.json") == manifest,
                    "PILOT_CHANGED",
                )
            db.transfer(manifest)
            access(pin)
            key = digest([pin, slot])
            db.begin(key, "G1", slot["hold"], slot["wire"], free=True)
            state, data, amount = client.collect(call)
            try:
                require(
                    build(name)[0] == manifest
                    and read(target / "plan.json") == manifest,
                    "PILOT_CHANGED",
                )
            except (ValueError, KeyError, TypeError, OSError, Stop):
                db.revoke()
                raise Stop("REVOKED") from None
            db.end(key, state, data, amount)
            print("LITE", pos + 1, state, data.get("error", ""), flush=True)
            if db.settings()["halt"]:
                raise Stop(db.settings()["halt"])
            if state == "FAILED":
                raise Stop("PROVIDER_STOP")
        records_now = db.rows()
        require(
            len(checked_rows(manifest, records_now)) == len(tasks), "INCOMPLETE_RECEIPT"
        )
        write_once(
            target / "completed.json", {"pin": pin, "receipt": digest(records_now)}
        )
        return {
            "event": "COMPLETE",
            "total": len(records_now),
            "sent_now": len(records_now) - len(current),
        }


def report(manifest, tasks, rows, m):
    from ..controller import grade_data

    target = ROOT / "runs" / manifest["run"]
    pin = digest(manifest)
    state, tried = snapshot(manifest["run"])
    require(state and state["pin"] == pin and state["halt"] != "REVOKED", "NO_RECEIPTS")
    require(snapshot(manifest["parent"])[0]["halt"] == TRANSFER, "UNCLAIMED")
    calls = checked_rows(manifest, tried)
    sealed = target / "completed.json"
    done = sealed.exists()
    if done:
        require(
            len(tried) == len(tasks)
            and read(sealed) == {"pin": pin, "receipt": digest(tried)},
            "RECEIPT_MISMATCH",
        )
    _, stories, cases, _ = source_data(m["source"]["run"])
    subset = sorted({i // 2 for i, _, _ in tasks})
    refs = [rows[i] for i in sorted({i for i, _, _ in tasks})]
    score = paired([stories[i] for i in subset], grade_data(m), cases, refs, calls)
    require(
        score["sent"] == len(tried) and score["planned"] == 16, "UNEXPECTED_COVERAGE"
    )
    result = {
        "pin": pin,
        "parent": manifest["release"],
        "prior": manifest["anchor"],
        "terms": TERMS,
        "source": "LIVE",
        "status": "PILOT",
        "done": done,
        "received": len(tried),
        "calls_digest": digest(tried),
        "usage": live_cost(tried),
        "inference": score,
    }
    path = target / ("score-" + digest(result)[:12] + ".json")
    write_once(path, result)
    return {
        "report": path.as_posix(),
        "sha256": digest(result),
        "sent": len(tried),
        "done": done,
    }
