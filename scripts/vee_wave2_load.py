"""D07 loopback only. Four HTTPS clients share an isolated app, DB and worker queue."""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, sleep
from types import SimpleNamespace

import pytest

from backend.app.jobs.runner import run_once
from backend.app.main import create_app
from backend.app.storage.db import one, url
from backend.app.vee import flex
from backend.serve import certificate
from backend.tests import conftest
from backend.tests.test_analysis_lifecycle import upload
from backend.tests.test_identity_consent import signup
from backend.tests.test_vee_local_context import option, send
from backend.tests.test_vee_or24 import CASES, answer
from backend.tests.test_vee_risk_benchmark import use_local_pools
from backend.tests.test_vee_session_api import API, open_session

from .vee_context.pairs import digest, exclusive, require
from .vee_context.score import percentile
from .vee_or24_loopback import transport

CODES = tuple(k for k in CASES if k not in {"C4", "E2", "E4"})
ORDER = (2, 4, 4, 2, 2, 4)


def execute(web, user, db, pool, workers, key, label):
    profile, rule, question, choice, card = CASES[label]
    clip = {"OTP": "03", "QUOTE": "02"}.get(profile, "01")
    start = perf_counter()
    response = upload(web, user, clip + "-voice.mp4", key=key)
    require(response.status_code == 202, "ADMISSION")
    rid = response.json()["request_id"]
    admitted = perf_counter()

    def work():
        queued = perf_counter()
        empty = 0
        # An empty claim is a poll, never a reason to re-upload or re-issue a command.
        while not run_once(db.worker, worker_count=workers):
            require(perf_counter() - queued < 15, "QUEUE_NOT_DRAINED")
            empty += 1
            sleep(0.025)
        return (queued - admitted) * 1000, perf_counter(), empty

    future = pool.submit(work)
    path = "/web" + API + rid
    wait, ended, empty = future.result(timeout=90)
    # A worker can claim another client's row.
    while True:
        with db.app.begin() as c:
            state = one(
                c, "SELECT state FROM analysis_requests WHERE request_id=:r", r=rid
            ).state
        if state == "COMPLETED":
            break
        require(state != "FAILED" and perf_counter() - start < 90, "JOB_FAILED")
        sleep(0.025)
    session = open_session(web, user, path)
    require(session["technical"]["attachment"] == "ATTACHED", "NO_P1")
    if question:
        require(session["question"]["question_id"] == question, "BAD_QUESTION")
    if choice:
        session = answer(web, user, path, session, choice)
    if label in {"B3", "B4"}:
        opened = send(
            web, user, path, session, "open_context", **option(session, "Q11")
        )
        session = answer(web, user, path, opened, "DONE")
    require(session["decision"]["rule"] == rule, "RULE_CHANGED")
    if card:
        require(session["knowledge"]["cards"][0]["id"] == card, "WRONG_CARD")
    final = send(web, user, path, session, "finalize")
    elapsed = (perf_counter() - start) * 1000
    require(
        final["state"] == "FINALIZED"
        and final["decision"] == session["decision"]
        and final["technical"] == session["technical"],
        "NOT_FINAL",
    )
    return {
        "ms": elapsed,
        "wait_ms": wait,
        "empty_polls": empty,
        "admitted": admitted,
        "ended": ended,
        "case": label,
        "id": digest(rid),
    }


def run_round(root, workers, cycles):
    with ExitStack() as stack:
        tmp = Path(stack.enter_context(TemporaryDirectory()))
        cert, key = certificate(tmp)
        flags = stack.enter_context(pytest.MonkeyPatch.context())
        for name in (
            "V2_SAMPLES",
            "V2_SAMPLE_KB",
            "EXPLAIN_SIMULATION",
            "AUTO_MISS",
            "MONITORING",
            "RISK_SHADOW",
        ):
            flags.setenv("VETRA_VEE_" + name, "1")
        flags.setenv("VETRA_VEE_RAG", "0")
        flags.setenv("VETRA_ANALYSIS_PROBE_ROOT", str(tmp / "probe"))
        db = stack.enter_context(contextmanager(conftest.db.__wrapped__)())
        conftest.env.__wrapped__(db)
        use_local_pools(db, flags, SimpleNamespace(addfinalizer=stack.callback))
        app = create_app(db.app, test=True)
        users = []
        for i in range(4):
            web = stack.enter_context(transport(app, cert, key, [], {"views": []}))
            users.append((web, signup(web, f"loaduser{i}")))
        clients = stack.enter_context(ThreadPoolExecutor(4))
        pool = stack.enter_context(ThreadPoolExecutor(workers))
        simulate = flex.simulate

        def wrong(data):
            result = json.loads(simulate(data))
            result["sentences"][1]["text"] = "Bạn cho biết người thân đã phủ nhận."
            return json.dumps(result).encode()

        samples = []
        drains = []
        for n in range(cycles + 1):
            if n == 1:
                start = perf_counter()
            for label in CODES:
                # Changing the fixture is process-wide. Drain all four clients at each barrier.
                flags.setenv("VETRA_VEE_AUTO_FIXTURE", CASES[label][0])
                flags.setattr(flex, "simulate", wrong if label == "F4" else simulate)
                futures = [
                    clients.submit(
                        execute,
                        web,
                        u,
                        db,
                        pool,
                        workers,
                        f"wave-{i}-{n}-{label}",
                        label,
                    )
                    for i, (web, u) in enumerate(users)
                ]
                batch = [f.result() for f in futures]
                if n:
                    samples.extend(batch)
                    drains.append(
                        (
                            max(r["ended"] for r in batch)
                            - max(r["admitted"] for r in batch)
                        )
                        * 1000
                    )
            if n:
                exclusive(root / f"cycle-{n}.json", samples[-4 * len(CODES) :])
            print(workers, n, len(samples), flush=True)
        duration = perf_counter() - start
        require(
            len({r["id"] for r in samples}) == len(samples) == len(CODES) * cycles * 4,
            "MISSING",
        )
        exclusive(root / "samples.json", samples)
        times = [r["ms"] for r in samples]
        summary = {
            "workers": workers,
            "n": len(samples),
            "codes": list(CODES),
            "clients": 4,
            "throughput": len(samples) / duration,
            "p50": percentile(times, 0.50),
            "p95": percentile(times, 0.95),
            "p99": percentile(times, 0.99),
            "worker_wait_p95_ms": percentile([r["wait_ms"] for r in samples], 0.95),
            "drain_p95_ms": percentile(drains, 0.95),
            "errors": 0,
            "empty_polls": sum(s["empty_polls"] for s in samples),
        }
        exclusive(root / "summary.json", summary)
        print(summary, flush=True)


def main(label):
    require(label.isalnum() and label.isascii(), "BAD_NAME")
    for role in ("migrate", "worker", "app", "purge"):
        db = url(role, True)
        require(
            db.host == "127.0.0.1"
            and db.database == "vetra_test"
            and db.username == "vetra_test_" + role,
            "DB",
        )
    root = Path("artifacts") / ("d07-" + label)
    exclusive(
        root / "plan.json", {"order": ORDER, "codes": CODES, "clients": 4, "cycles": 10}
    )
    for n, workers in enumerate(ORDER):
        current = root / str(n)
        try:
            run_round(current, workers, 10)
        except Exception as exc:
            exclusive(
                current / "failed.json",
                {"status": "INCOMPLETE", "error": type(exc).__name__},
            )
            raise


if __name__ == "__main__":
    main(sys.argv[1])
