"""Local SQLite outbox. Commit IN_FLIGHT and the full hold before the only send."""

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from .pairs import HEXDIGEST, NAME, digest, dump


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
        self._verified_usage = None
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
            CREATE TABLE IF NOT EXISTS project_usage(
                day TEXT PRIMARY KEY, run TEXT NOT NULL, profile TEXT NOT NULL,
                checked TEXT NOT NULL, generation INTEGER NOT NULL, embedding INTEGER NOT NULL,
                watermark INTEGER NOT NULL, anchor TEXT NOT NULL, checks TEXT NOT NULL);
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

    def reconcile(self, *, checked, generation, embedding, previous_checks, anchor):
        """Seal one Studio observation, without editing a call or releasing its hold.

        The operator verifies one project and the legacy verification times that belong
        to it. All usage after the snapshot is charged locally, even after restarts.
        No credential or key suffix is kept. Other runs retain the conservative count.
        """
        profile = os.environ.get("VETRA_CONTEXT_PROJECT", "")
        now = datetime.now(UTC)
        if (
            not NAME.fullmatch(profile)
            or checked.tzinfo is None
            or not 0 <= (now - checked).total_seconds() < 3600
            or type(generation) is not int
            or not 0 <= generation <= 20
            or type(embedding) is not int
            or not 0 <= embedding <= 1000
            or not previous_checks
            or len(set(previous_checks)) != len(previous_checks)
        ):
            raise Stop("UNVERIFIED_QUOTA")
        with self.lock():
            if halt := self.settings()["halt"]:
                raise Stop(halt)
            current = self.free_day("G1", now)
            if current.get("snapshot"):
                raise Stop("QUOTA_ALREADY_LOCKED")
            day = current["day"]
            if day != self.free_day("G1", checked)["day"]:
                raise Stop("STALE_QUOTA")
            # Studio can lag by 15 minutes. A settled snapshot never releases holds
            # for missing receipts or unblocks a wire whose state is uncertain.
            recent = (checked - timedelta(minutes=15)).astimezone(UTC)
            last = self.db.execute(
                "SELECT max(rowid),max(done),count(*) FROM calls"
            ).fetchone()
            calls = self.rows()
            if (
                not calls
                or len(calls) != last[2]
                or digest(calls) != anchor
                or not last[1]
                or last[1] >= recent.strftime("%Y-%m-%d %H:%M:%S")
                or any(
                    c["state"]
                    not in {"SUCCEEDED", "UNKNOWN_SENT", "FAILED", "REJECTED"}
                    or not c["done"]
                    or c["data"].get("kind") != "LIVE"
                    or c["data"].get("access") != "FREE"
                    or not c["data"].get("verified_utc")
                    for c in calls
                )
            ):
                raise Stop("UNSETTLED_QUOTA")
            today = [
                c
                for c in calls
                if current["from_utc"] <= c["sent"] < current["until_utc"]
            ]
            local = [c for c in today if c["data"]["verified_utc"] in previous_checks]
            if (
                {c["data"]["verified_utc"] for c in local} != set(previous_checks)
                or sum(c["step"] != "EMB" for c in local) > generation
                or sum(c["step"] == "EMB" for c in local) > embedding
            ):
                raise Stop("INCONSISTENT_USAGE")
            self.db.execute(
                "INSERT INTO project_usage VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    day,
                    self.run,
                    digest(profile),
                    checked.isoformat(),
                    generation,
                    embedding,
                    last[0],
                    anchor,
                    json.dumps(sorted(previous_checks)),
                ),
            )

    def usage_history(self):
        return [
            dict(r)
            for r in self.db.execute(
                "SELECT * FROM project_usage WHERE run=? ORDER BY day", (self.run,)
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
        snap = self.db.execute(
            "SELECT * FROM project_usage WHERE day=?",
            (day.date().isoformat(),),
        ).fetchone()
        observed = watermark = 0
        if snap and snap["run"] == self.run:
            if digest(os.environ.get("VETRA_CONTEXT_PROJECT", "")) != snap["profile"]:
                raise Stop("PROJECT_MISMATCH")
            watermark = snap["watermark"]
            if self._verified_usage != snap["anchor"]:
                prior = [
                    dict(r) | {"data": json.loads(r["data"])}
                    for r in self.db.execute(
                        "SELECT * FROM calls WHERE rowid <= ? ORDER BY rowid",
                        (watermark,),
                    )
                ]
                if digest(prior) != snap["anchor"]:
                    raise Stop("INVALID_USAGE_RECEIPTS")
                self._verified_usage = snap["anchor"]
            observed = snap["embedding" if embed else "generation"]
        used = (
            observed
            + self.db.execute(
                """SELECT count(*) FROM calls WHERE rowid>? AND
            (step='EMB')=? AND sent>=? AND sent<?""",
                (watermark, embed, start, end),
            ).fetchone()[0]
        )
        return {
            "day": day.date().isoformat(),
            "from_utc": start,
            "snapshot": bool(snap),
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
