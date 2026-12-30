"""One-shot HTTPS exercise of the V2 owner and 008 operator paths on vetra_test.

Default --check uses a disposable, entirely local TEST adapter. --live requires
a sealed manifest, explicit lab switches, an unused outbox and a hidden prompt.
Only the adapter in owner_provider may contact Gemini. Never pass a key as an
argument. All receipts stay under the ignored experiment directory.
"""

import argparse
import os
import sys
from contextlib import ExitStack, contextmanager
from getpass import getpass
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter, sleep
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest

from backend.app.analysis.service import _fixture_probe
from backend.app.jobs.runner import run_once
from backend.app.main import create_app
from backend.app.storage.db import one, url
from backend.app.vee.api_models import VeeRagOffer
from backend.serve import certificate
from backend.tests import conftest
from backend.tests.test_analysis_lifecycle import upload
from backend.tests.test_case_investigation import staff
from backend.tests.test_identity_consent import signup
from backend.tests.test_vee_local_context import send
from backend.tests.test_vee_memory import enable, write
from backend.tests.test_vee_monitoring import flags, ops
from backend.tests.test_vee_rag_lookup import Local
from backend.tests.test_vee_revision import progress
from backend.tests.test_vee_risk_benchmark import use_local_pools
from backend.tests.test_vee_session_api import API, auth_headers, open_session

from .vee_context.owner_plan import NEXT as HOME
from .vee_context.owner_plan import STAGES
from .vee_context.owner_provider import GeminiOwner
from .vee_context.pairs import digest, exclusive, read, require
from .vee_or24_loopback import transport


class Dry(Local):
    def offer(self, stage):
        return VeeRagOffer(
            release="a" * 64,
            stage=stage,
            interface="Phòng thực hành",
            questions=[
                {"code": key, "text": f"Thử tuyến nội bộ {key}?"}
                for key, s in dry_inputs()
                if s == stage
            ],
        )


def dry_inputs():
    return [(f"LOCAL{i + 1:02}", stage) for i, stage in enumerate(list(STAGES) * 6)]


def upload_and_confirm(web, user, db, stage, times):
    start = perf_counter()
    response = upload(web, user, key=uuid4().hex)
    admitted = perf_counter()
    require(response.status_code == 202, "UPLOAD_REJECTED")
    rid = response.json()["request_id"]
    path = "/web" + API + rid
    opened = open_session(web, user, path, "SCREEN")
    require(
        opened["question"]["question_id"] == "Q15"
        and opened["technical"]["attachment"] == "PENDING"
        and "rag" not in opened,
        "BAD_INITIAL_VIEW",
    )
    opened_at = perf_counter()
    require(run_once(db.worker), "WORKER_FAILED")
    worker_at = perf_counter()
    live = web.get(path).json()
    require(live["technical"]["attachment"] == "ATTACHED", "NO_TECHNICAL")
    first = write(web, user, path, live, "answer", live["question"]["issue"], "YES")
    child = progress(web, user, path, first)
    require(
        child["question"]["question_id"] == "Q11"
        and "rag" not in first
        and "rag" not in child,
        "EARLY_OFFER",
    )
    ready = write(web, user, path, child, "answer", child["question"]["issue"], stage)
    require(
        ready["decision"]["rule"] == "R08"
        and ready["decision"]["action"] == "VERIFY"
        and ready["rag"]["stage"] == stage,
        "BAD_SCOPE",
    )
    times.update(
        upload_ms=round(1000 * (admitted - start), 3),
        open_ms=round(1000 * (opened_at - admitted), 3),
        worker_ms=round(1000 * (worker_at - opened_at), 3),
        confirm_ms=round(1000 * (perf_counter() - worker_at), 3),
    )
    return rid, path, ready


def query(web, user, path, view, code, record, provider):
    offer = view["rag"]
    require(
        offer["mode"] == provider.mode
        and code in {q["code"] for q in offer["questions"]},
        "NOT_OFFERED",
    )
    payload = {
        "expected_version": view["version"],
        "bundle_digest": view["bundle_digest"],
        "binding": view["context"]["binding"],
        "release": offer["release"],
        "code": code,
    }
    headers = auth_headers(user)
    start = perf_counter()
    response = web.post(path + "/rag-lookup", json=payload, headers=headers)
    elapsed = round((record.pop("lookup_arrived") - start) * 1000, 3)
    require(response.status_code == 200, "BAD_LOOKUP")
    data = response.json()
    require(
        data["code"] == code
        and data["version"] == view["version"]
        and data["binding"] == payload["binding"]
        and data["release"] == payload["release"],
        "WRONG_TURN",
    )
    sources = data["sources"]
    require((data["status"] == "GROUNDED") == bool(sources), "NO_GROUNDING")
    if provider.mode == "GEMINI":
        pool = {c.key: c for c in provider.catalog.cards if c.view_id == offer["stage"]}
        for source in sources:
            card = pool.get(source["reference"])
            require(
                card
                and card.title == source["title"]
                and card.lines[0] == source["excerpt"]
                and card.permit("display"),
                "WRONG_CITATION",
            )
    return {
        "code": code,
        "stage": offer["stage"],
        "status": data["status"],
        "reason": data["reason"],
        "sources": [s["reference"] for s in sources],
        "client_ms": elapsed,
    }


def finish(web, user, path, ready):
    latest = web.get(path).json()
    require(
        all(
            latest[k] == ready[k]
            for k in (
                "version",
                "context",
                "technical",
                "decision",
                "answers",
                "knowledge",
                "asked_count",
            )
        ),
        "MUTATED",
    )
    final = send(web, user, path, latest, "finalize")
    require(
        final["state"] == "FINALIZED"
        and "rag" not in final
        and final["technical"] == ready["technical"]
        and final["decision"] == ready["decision"],
        "CHANGED_DECISION",
    )
    return final["version"]


def check_trace(db, operator, rid, ready, result):
    with db.app.begin() as c:
        tid = one(
            c, "SELECT trace_id FROM analysis_requests WHERE request_id=:r", r=rid
        )
        saved = one(
            c,
            "SELECT jsonb_agg(state) AS versions FROM vee_session_versions WHERE request_id=:r",
            r=rid,
        )
    trace = ops(operator, str(tid.trace_id))
    events = trace["events"]
    rag = [e for e in events if (e.get("context") or {}).get("rag")]
    require(len({e["context"]["rag"]["turn"] for e in rag}) == 1, "TURN_COUNT")
    require(
        sum(e["context"]["rag"]["phase"] == "RESPONSE" for e in rag) == 1,
        "RESPONSE_COUNT",
    )
    card = "K39" if result["stage"] == "DONE" else "K35"
    require(
        trace["vee"]["digest"]["cards"] == [card]
        and sum(e.get("reason") == "FINALIZED" for e in events if e["stage"] == "VEE")
        == 1,
        "BAD_TRACE",
    )
    protected = [
        ready["context"]["binding"],
        result["code"],
        *result["sources"],
        *(q["text"] for q in ready["rag"]["questions"]),
    ]
    require(
        not any(token in str(saved.versions) + str(trace) for token in protected),
        "DISCLOSURE",
    )
    return trace


def observe(web, operator, user, db, provider, record, requests, root):
    real = provider.mode == "GEMINI"
    probes = (
        [(q.ref, q.view_id) for q in provider.catalog.questions]
        if real
        else dry_inputs()
    )
    seen = set()
    start_at = 0
    for n, (code, stage) in enumerate(probes, 1):
        if real and (provider.stopped or not provider.available()):
            break
        if real:
            sleep(max(0, start_at + 3.4 - perf_counter()))
        record.clear()
        record["views"] = []
        start_at = perf_counter()
        times = {}
        rid, path, ready = upload_and_confirm(web, user, db, stage, times)
        require(rid not in seen, "REUSED_REQUEST")
        seen.add(rid)
        result = query(web, user, path, ready, code, record, provider)
        exclusive(root / "http" / (code + ".json"), result)
        finish_at = perf_counter()
        result["final_version"] = finish(web, user, path, ready)
        done = perf_counter()
        result["through_finalize_ms"] = round((done - start_at) * 1000, 3)
        result["parts"] = dict(times, finish_ms=round(1000 * (done - finish_at), 3))
        # A late receipt can still be settling. Never issue another call to repair it.
        if real and result["reason"] == "TIMEOUT":
            deadline = perf_counter() + 20
            while (
                not (root / "results" / (code + ".json")).exists()
                and perf_counter() < deadline
            ):
                sleep(0.1)
        trace = check_trace(db, operator, rid, ready, result)
        result["views"] = record["views"]
        result["trace"] = trace
        exclusive(root / "cases" / (code + ".json"), result)
        print(
            f"{provider.mode} {n:02}/18 {stage} {result['status']} {result['client_ms']}ms FINALIZED",
            flush=True,
        )
    count = len(seen)
    report = ops(operator)
    v = report["vee"]
    summary = v["rag"]
    require(
        v["sessions"]
        == v["finalizations"]
        == v["finalized_now"]
        == summary["attempts"]
        == summary["cases"]
        == count
        and not v["explain"]["provider_calls"],
        "OVERVIEW_COUNT",
    )
    require(ops(operator)["vee"]["rag"] == summary, "COUNT_CHANGED")
    require(not any(status >= 400 for status in requests), "UNEXPECTED_ERROR")
    exclusive(root / "overview.json", report)
    totals = {
        "cases": count,
        "requests": len(requests),
        "report": digest(report),
        "adapter": provider.mode,
    }
    if real:
        probe = _fixture_probe.cache_info()
        totals["fixture_metadata"] = {"hits": probe.hits, "misses": probe.misses}
        require(
            probe.misses >= 1 and probe.misses + probe.hits == count, "MISSING_PROBE"
        )
        with provider.journal() as book:
            totals["outbox"] = book.status()
            totals["receipts"] = digest(book.rows())
        require(summary["test_calls"] == 0, "WRONG_PROVIDER")
    else:
        require(
            summary["test_calls"] == count * 2 and summary["provider_calls"] == 0,
            "MOCK_BILLED",
        )
    print(totals, flush=True)
    totals["case_digest"] = digest(
        [
            digest(file.read_text(encoding="utf-8"))
            for file in sorted((root / "cases").glob("*.json"))
        ]
    )
    exclusive(root / "closed.json", totals)
    require(count == len(probes), "INCOMPLETE")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--live", metavar="SHA256")
    mode.add_argument(
        "--series",
        metavar="SHA256",
        help="One new locked series. All waves must be unused.",
    )
    args = parser.parse_args()
    require(
        not any(os.getenv(k) for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "CI")),
        "NOT_LOCAL",
    )
    for role in ("migrate", "app", "worker", "purge"):
        conn = url(role, True)
        require(
            conn.host == "127.0.0.1"
            and conn.database == "vetra_test"
            and conn.username == "vetra_test_" + role,
            "BAD_DATABASE",
        )
    if args.series:
        from .vee_context.owner_series import WINDOWS, require_complete, verified

        require(sys.stdin.isatty() and sys.stdout.isatty(), "NO_TERMINAL")
        verified(args.series)
        require(
            not (HOME / "started.json").exists()
            and not (HOME / "closed.json").exists(),
            "SEALED",
        )
        require(
            all(
                not (HOME / w / k).exists()
                for w in WINDOWS
                for k in ("started.json", "outbox.sqlite3", "closed.json")
            ),
            "SEALED",
        )
        seal = {"pin": args.series, "windows": []}
        credential = None
        try:
            for wave in WINDOWS:
                with ExitStack() as current:
                    provider = GeminiOwner(args.series, wave=wave)
                    current.callback(provider.close)
                    if credential is None:
                        credential = getpass("Credential (hidden) ")
                        require(credential and credential.isascii(), "NO_CREDENTIAL")
                        exclusive(HOME / "started.json", {"pin": args.series})
                    print("Fresh window", wave, flush=True)
                    exercise(provider, credential)
                    require_complete(provider.root, provider.plan)
                    seal["windows"].append(digest(read(provider.root / "closed.json")))
            exclusive(HOME / "closed.json", seal)
            print("Series complete", digest(seal))
        finally:
            del credential
        return
    if args.live:
        require(sys.stdin.isatty() and sys.stdout.isatty(), "NO_TERMINAL")
        provider = GeminiOwner(args.live)
        try:
            exercise(provider)
        finally:
            provider.close()
    else:
        exercise(Dry())


def exercise(provider, credential=None):
    with ExitStack() as stack:
        tmp = Path(stack.enter_context(TemporaryDirectory()))
        cert, key = certificate(tmp)
        patcher = stack.enter_context(pytest.MonkeyPatch.context())
        flags(patcher)
        enable(patcher)
        for flag in ("EXPLAIN_SIMULATION", "AUTO_MISS"):
            patcher.setenv("VETRA_VEE_" + flag, "0")
        # Never inherit readiness from another window. New private directory
        # makes the very first admission perform all three native checks.
        patcher.setenv("VETRA_ANALYSIS_PROBE_ROOT", str(tmp / "probe"))
        _fixture_probe.cache_clear()
        stack.callback(_fixture_probe.cache_clear)
        if provider.mode == "GEMINI":
            root = provider.root
        else:
            patcher.setenv("VETRA_VEE_RAG", "1")
            root = tmp
        print("Preparing a fresh vetra_test schema", flush=True)
        db = stack.enter_context(contextmanager(conftest.db.__wrapped__)())
        conftest.env.__wrapped__(db)
        use_local_pools(db, patcher, SimpleNamespace(addfinalizer=stack.callback))
        app = create_app(db.app, test=True, vee_rag=provider)
        require(app.state.vee_rag is not None, "NO_ADAPTER")
        record, requests = {}, []
        web = stack.enter_context(transport(app, cert, key, requests, record))
        user = signup(web, "rag-owner")
        operator = stack.enter_context(transport(app, cert, key, requests, record))
        with patch(
            "backend.tests.test_case_investigation.client", return_value=operator
        ):
            operator, _ = staff(db)
        require(ops(operator)["vee"]["sessions"] == 0, "DIRTY_SCHEMA")
        if provider.mode == "GEMINI":
            print("Ready for a single sealed run. Secret input only.", flush=True)
            os.environ["GEMINI_API_KEY"] = credential or getpass("Credential (hidden) ")
            try:
                provider.prepare()
            finally:
                os.environ.pop("GEMINI_API_KEY", None)
            print("New source index complete", flush=True)
        observe(web, operator, user, db, provider, record, requests, root)


if __name__ == "__main__":
    main()
