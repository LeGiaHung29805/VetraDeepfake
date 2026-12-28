"""Local SQLite outbox. Commit IN_FLIGHT and the full hold before the only send."""

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from .pairs import HEXDIGEST, NAME, dump


class Stop(Exception):
    """Closed reason codes only."""


class Journal:
    def __init__(self, root, *, run, pin, budget, generation, embedding):
        if not (
            NAME.fullmatch(run)
            and HEXDIGEST.fullmatch(pin)
            and all(type(n) is int and n > 0 for n in (budget, generation, embedding))
            and budget <= 2_000_000
            and generation <= 120
            and embedding <= 200
        ):
            raise Stop("INVALID_LIMIT")
        root.mkdir(parents=True, exist_ok=True)
        self.run = run
        self.db = sqlite3.connect(
            root / "outbox.sqlite3", timeout=8, isolation_level=None
        )
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA synchronous=FULL;
            PRAGMA secure_delete=ON;
            CREATE TABLE IF NOT EXISTS runs(
                run TEXT PRIMARY KEY, pin TEXT NOT NULL, budget INTEGER NOT NULL,
                generation INTEGER NOT NULL, embedding INTEGER NOT NULL, halt TEXT);
            CREATE TABLE IF NOT EXISTS calls(
                task TEXT PRIMARY KEY, run TEXT NOT NULL, wire TEXT NOT NULL UNIQUE,
                step TEXT NOT NULL, state TEXT NOT NULL, pid INTEGER NOT NULL,
                sent TEXT DEFAULT CURRENT_TIMESTAMP, done TEXT, hold INTEGER NOT NULL,
                paid INTEGER, data TEXT NOT NULL DEFAULT '{}');
        """)
        try:
            with self.lock():
                args = (run, pin, budget, generation, embedding)
                self.db.execute(
                    "INSERT OR IGNORE INTO runs VALUES(?,?,?,?,?,NULL)", args
                )
                if tuple(self.settings())[:5] != args:
                    raise Stop("PLAN_CHANGED")
        except Exception:
            self.close()
            raise

    def settings(self):
        return self.db.execute("SELECT * FROM runs WHERE run=?", (self.run,)).fetchone()

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    @contextmanager
    def lock(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def row(self, key):
        r = self.db.execute(
            "SELECT * FROM calls WHERE run=? AND task=?", (self.run, key)
        ).fetchone()
        return dict(r) | {"data": json.loads(r["data"])} if r else None

    def status(self):
        args = (self.run,)
        s = self.db.execute(
            """SELECT coalesce(sum(paid),0) spent,
            coalesce(sum(CASE WHEN paid IS NULL THEN hold ELSE 0 END),0) held,
            count(CASE WHEN step='EMB' THEN 1 END) embedding,
            count(CASE WHEN step<>'EMB' THEN 1 END) generation
            FROM calls WHERE run=?""",
            args,
        ).fetchone()
        states = dict(
            self.db.execute(
                "SELECT state,count(*) FROM calls WHERE run=? GROUP BY state", args
            )
        )
        return dict(s) | {"states": states, "halt": self.settings()["halt"]}

    def rows(self):
        return [
            dict(r) | {"data": json.loads(r["data"])}
            for r in self.db.execute(
                "SELECT * FROM calls WHERE run=? ORDER BY rowid", (self.run,)
            )
        ]

    def free_day(self, step, now=None):
        zone = ZoneInfo("America/Los_Angeles")
        day = (
            (now or datetime.now(UTC))
            .astimezone(zone)
            .replace(hour=0, minute=0, second=0, microsecond=0)
        )
        until = day + timedelta(days=1)
        start, end = (
            t.astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S") for t in (day, until)
        )
        embed = int(step == "EMB")
        used = self.db.execute(
            """SELECT count(*) FROM calls WHERE
            (step='EMB')=? AND sent>=? AND sent<?""",
            (embed, start, end),
        ).fetchone()[0]
        return {
            "day": day.date().isoformat(),
            "limit": 1000 if embed else 20,
            "used": used,
            "until_utc": end,
        }

    def delay(self, step):
        # Space calls across process exits. SQLite timestamps are rounded down to seconds.
        stamp = self.db.execute(
            "SELECT max(sent) FROM calls WHERE (step='EMB')=?", (int(step == "EMB"),)
        ).fetchone()[0]
        if not stamp:
            return 0
        age = (
            datetime.now(UTC) - datetime.fromisoformat(stamp).replace(tzinfo=UTC)
        ).total_seconds()
        return max(0, (2 if step == "EMB" else 14) - age)

    def begin(self, key, step, amount, wire, *, free=False):
        if not (
            HEXDIGEST.fullmatch(key)
            and HEXDIGEST.fullmatch(wire)
            and type(amount) is int
            and amount > 0
            and step in {"G1", "G2", "G3", "G4a", "G4b", "EMB"}
        ):
            raise Stop("INVALID_RESERVATION")
        with self.lock():
            conf = self.settings()
            if conf["halt"]:
                raise Stop(conf["halt"])
            if self.db.execute(
                "SELECT 1 FROM calls WHERE state='IN_FLIGHT'"
            ).fetchone():
                raise Stop("BUSY_OR_UNCERTAIN")
            if free:
                daily = self.free_day(step)
                if daily["used"] >= daily["limit"]:
                    raise Stop("FREE_DAY_LIMIT")
                if self.delay(step) > 0:
                    raise Stop("RATE_GUARD")
            totals = self.status()
            counter = "embedding" if step == "EMB" else "generation"
            if (
                totals[counter] >= conf[counter]
                or totals["spent"] + totals["held"] + amount > conf["budget"]
            ):
                raise Stop("LIMIT_REACHED")
            try:
                self.db.execute(
                    """INSERT INTO calls(task,run,wire,step,state,pid,hold)
                    VALUES(?,?,?,?,'IN_FLIGHT',?,?)""",
                    (key, self.run, wire, step, os.getpid(), amount),
                )
            except sqlite3.IntegrityError:
                raise Stop("ALREADY_SENT") from None

    def end(self, key, state, result, paid):
        if state not in {"SUCCEEDED", "REJECTED", "UNKNOWN_SENT", "FAILED"}:
            raise Stop("BAD_FINAL_STATE")
        if paid is not None and (type(paid) is not int or paid < 0):
            raise Stop("BAD_USAGE")
        with self.lock():
            row = self.row(key)
            if not row or row["state"] != "IN_FLIGHT":
                raise Stop("NOT_IN_FLIGHT")
            if state == "UNKNOWN_SENT":
                paid = None
            self.db.execute(
                """UPDATE calls SET done=CURRENT_TIMESTAMP,state=?,data=?,paid=?
                WHERE run=? AND task=?""",
                (state, dump(result).decode(), paid, self.run, key),
            )
            error = result.get("error")
            halt = (
                error
                if error
                in {
                    "HTTP_429",
                    "HTTP_401",
                    "HTTP_403",
                    "HTTP_404",
                    "MODEL_DRIFT",
                    "PRICE_UNKNOWN",
                    "BILLING_UNKNOWN",
                }
                else None
            )
            if paid is not None and paid > row["hold"]:
                halt = "HOLD_EXCEEDED"
            if halt:
                self.db.execute("UPDATE runs SET halt=? WHERE run=?", (halt, self.run))

    def quarantine(self, key):
        # Explicit reconciliation by the operator only. This never re-arms a request.
        self.end(key, "UNKNOWN_SENT", {"error": "NO_RECEIPT"}, None)

    def revoke(self):
        with self.lock():
            self.db.execute("UPDATE runs SET halt='REVOKED' WHERE run=?", (self.run,))
            self.db.execute(
                "UPDATE calls SET state='REVOKED',data='{}' WHERE run=?", (self.run,)
            )
