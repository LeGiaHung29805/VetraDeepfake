"""Optional paired first-action timing. Fresh requests, synthetic OTP and pending P1."""

import json
import os
from pathlib import Path
from time import perf_counter_ns

import pytest
from fastapi.testclient import TestClient
from scripts.vee_pause_stability import p95_delta_pct
from sqlalchemy import create_engine

from backend.app.content_events.fixtures import evidence
from backend.app.main import create_app
from backend.app.storage.db import execute, one
from backend.app.vee import explain_response, sample_knowledge

from .test_analysis_lifecycle import upload
from .test_identity_consent import client, signup
from .test_vee_explain_benchmark import ResponseTimer, summary
from .test_vee_risk_shadow import FLAG, history
from .test_vee_session_api import API, open_session


def use_local_pools(env, monkeypatch, request):
    # Match the local server pool while retaining pytest's isolated search path.
    for name in ("app", "worker", "purge"):
        pool = create_engine(
            getattr(env, name).url,
            pool_pre_ping=True,
            hide_parameters=True,
            connect_args={
                "connect_timeout": 5,
                "options": f"-c search_path={env.schema} -c timezone=UTC -c lock_timeout=5000 -c statement_timeout=15000",
            },
        )
        request.addfinalizer(pool.dispose)
        monkeypatch.setattr(env, name, pool)


@pytest.mark.skipif(os.getenv("VETRA_RISK_BENCH") != "1", reason="opt-in paired latency")
def test_pending_pause(env, monkeypatch, request):
    comparison = os.getenv("VETRA_BENCH_OBSERVATIONS") == "1"
    pooled = os.getenv("VETRA_RISK_POOL") == "1"
    # The timed app (including its background jobs) uses the selected engine.
    # Keep unrelated provisioning and cleanup outside it and outside the timer.
    fresh = env.app
    use_local_pools(env, monkeypatch, request)
    db = env.app if pooled else fresh
    n = int(os.getenv("VETRA_RISK_PAIRS", "160"))
    assert n >= 40
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLE_KB", "1")
    enrollment = client(env)
    user = signup(enrollment, "risk-timing")
    timer = ResponseTimer(create_app(db, test=True))
    connect = db.connect
    costs = []
    probe = os.getenv("VETRA_RISK_PROBE") == "1"
    config_ms = []
    sql_ms = []
    if probe:
        from sqlalchemy import event

        from backend.app.storage import db as storage

        original_env = storage.dotenv_values

        def read_env(*args, **kwargs):
            before = perf_counter_ns()
            value = original_env(*args, **kwargs)
            if timer.last_ms is None:
                config_ms.append((perf_counter_ns() - before) / 1_000_000)
            return value

        def before_sql(conn, cursor, statement, params, context, many):
            context.vee_start = perf_counter_ns()

        def after_sql(conn, cursor, statement, params, context, many):
            if timer.last_ms is None:
                sql_ms.append((perf_counter_ns() - context.vee_start) / 1_000_000)

        monkeypatch.setattr(storage, "dotenv_values", read_env)
        event.listen(db, "before_cursor_execute", before_sql)
        event.listen(db, "after_cursor_execute", after_sql)
        request.addfinalizer(lambda: event.remove(db, "before_cursor_execute", before_sql))
        request.addfinalizer(lambda: event.remove(db, "after_cursor_execute", after_sql))

    def measured_connect(*args, **kwargs):
        start = perf_counter_ns()
        connection = connect(*args, **kwargs)
        if timer.last_ms is None:
            costs.append((perf_counter_ns() - start) / 1_000_000)
        return connection

    monkeypatch.setattr(db, "connect", measured_connect)
    web = TestClient(timer, base_url="https://testserver")
    web.cookies.update(enrollment.cookies)
    samples = {"V2": [], "SHADOW": []}
    calls = []
    original = sample_knowledge.projection

    def observe(*args):
        calls.append("KB")
        return original(*args)

    async def unexpected(*args):
        calls.append("EXPLAIN")
        raise AssertionError("Unexpected EXPLAIN")

    monkeypatch.setattr(sample_knowledge, "projection", observe)
    monkeypatch.setattr(explain_response, "generate", unexpected)
    for i in range(n + 5):
        pair = []
        for mode in ("V2", "SHADOW") if i % 2 else ("SHADOW", "V2"):
            monkeypatch.setenv(FLAG, "1" if comparison or mode == "SHADOW" else "0")
            monkeypatch.setenv("VETRA_VEE_MONITORING", "0" if comparison and mode == "V2" else "1")
            response = upload(enrollment, user, "03-voice.mp4", key=f"risk-{mode}-{i}")
            assert response.status_code == 202, response.text
            rid = response.json()["request_id"]
            with env.worker.begin() as c:
                digest = one(
                    c, "SELECT source_sha256 FROM analysis_requests WHERE request_id=:r", r=rid
                )
                evidence(c, rid, digest.source_sha256)
            calls.clear()
            costs.clear()
            config_ms.clear()
            sql_ms.clear()
            timer.last_ms = None
            data = open_session(web, user, "/web" + API + rid)
            assert data["decision"]["action"] == "PAUSE"
            assert data["technical"]["attachment"] == "PENDING"
            assert data["question"] is None and data["asked_count"] == 0
            assert calls == [] and data["knowledge"] is None and data["knowledge_deferred"]
            assert timer.last_ms is not None and costs
            measurement = {
                "response": timer.last_ms,
                "connections": len(costs),
                "checkout": sum(costs),
                "checkout_ms": costs.copy(),
                "position": len(pair) + 1,
                "other": timer.last_ms - sum(costs),
            }
            if probe:
                measurement.update(
                    config_reads=len(config_ms),
                    config_ms=sum(config_ms),
                    sql_count=len(sql_ms),
                    sql_ms=sum(sql_ms),
                )
            data.pop("request_id")
            pair.append(data)
            assert len(history(env, rid)) == int(comparison or mode == "SHADOW")
            with env.app.begin() as c:
                assert bool(
                    one(c, "SELECT 1 FROM vee_monitoring_steps WHERE request_id=:r LIMIT 1", r=rid)
                ) == (not comparison or mode == "SHADOW")
            # Dispose only this synthetic case in pytest's private schema.
            with env.purge.begin() as c:
                execute(c, "DELETE FROM analysis_requests WHERE request_id=:r", r=rid)
            if i >= 5:
                samples[mode].append(measurement)
        assert pair[0] == pair[1]
    result = {}
    for mode, data in samples.items():
        result[mode] = summary([r["response"] for r in data])
        result[mode]["checkout"] = summary([r["checkout"] for r in data])
        result[mode]["other"] = summary([r["other"] for r in data])
        counts = {r["connections"] for r in data}
        assert counts == {1}  # live recovery check and authenticated Vee share one transaction
        result[mode]["connections"] = counts.pop()
    path = (
        Path(__file__).parents[2]
        / "artifacts/vee-risk"
        / ("pooled.json" if pooled else "pause.json")
    )
    if comparison:
        path = path.with_name("observations-" + path.name)
    if tag := os.getenv("VETRA_RISK_RUN"):
        assert tag.isascii() and tag.replace("-", "").isalnum()
        path = path.parent / tag / path.name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    path.with_suffix(".samples.json").write_text(
        json.dumps(samples, indent=2) + "\n", encoding="utf8"
    )
    print(
        "comparison: Shadow on, observations off/on" if comparison else "comparison: V2/Shadow",
        result,
    )
    delta = p95_delta_pct(result["V2"]["p95_ms"], result["SHADOW"]["p95_ms"])
    print("M001-04 P95 delta %", delta)
    assert delta <= 10, result


def test_scoped_rp_http_storage(env, monkeypatch, request):
    """Inject pre-labelled facts only. Use real POSTs for the session and Q11."""
    from backend.app.vee import risk, service

    from .test_vee_local_context import send
    from .test_vee_risk import CASES, scoped_evidence

    use_local_pools(env, monkeypatch, request)
    monkeypatch.setenv("VETRA_VEE_V2_SAMPLES", "1")
    monkeypatch.setenv(FLAG, "1")
    web = client(env)
    user = signup(web, "risk-snapshots")
    original = risk.score
    timings = []
    records = []

    def timed(snapshot):
        start = perf_counter_ns()
        result = original(snapshot)
        timings.append((perf_counter_ns() - start) / 1_000_000)
        return result

    monkeypatch.setattr(risk, "score", timed)
    for case in CASES:
        if case["progress"] == "PARTIAL":
            continue
        scope = scoped_evidence(case)
        monkeypatch.setattr(service, "initial_scopes", lambda _, scope=scope: (scope,))
        upload_result = upload(web, user, key=case["id"])
        assert upload_result.status_code == 202
        rid = upload_result.json()["request_id"]
        path = "/web" + API + rid
        current = open_session(web, user, path)
        expected = case["expected"]
        assert current["technical"]["attachment"] == "PENDING"
        assert current["decision"]["rule"] == expected["rule"]
        if expected["band"] == "HIGH":
            assert current["decision"]["action"] == "PAUSE" and current["question"] is None
        progress = case["progress"]
        if progress != "UNASKED":
            if current["question"]:
                current = send(web, user, path, current, "stop")
            opened = send(
                web,
                user,
                path,
                current,
                "open_context",
                question_id="Q11",
                operation=case["operation"],
                action_ref=scope.action_ref,
            )
            question = opened["question"]
            assert "PARTIAL" not in {option["code"] for option in question["options"]}
            if case["id"] in {"RP01", "RP09"}:
                send(
                    web,
                    user,
                    path,
                    opened,
                    "answer",
                    expected=422,
                    issue=question["issue"],
                    selections=["PARTIAL"],
                )
            current = send(
                web, user, path, opened, "answer", issue=question["issue"], selections=[progress]
            )
        stored = history(env, rid)
        assert len(stored) == (1 if progress == "UNASKED" else 2), case["id"]
        last = stored[-1]
        assert (
            last.snapshot["progress"] == progress
            and last.snapshot["operation"] == case["operation"]
        )
        assert {k: last.result[k] for k in expected} == expected, case["id"]
        assert "risk" not in str(current).lower()
        records.append({"id": case["id"], **last.result})
        with env.purge.begin() as c:
            execute(c, "DELETE FROM analysis_requests WHERE request_id=:r", r=rid)
    assert len(records) == 34
    assert summary(timings)["p95_ms"] <= 50
    print("RP HTTP", len(records), summary(timings))
    if os.getenv("VETRA_RISK_BENCH") == "1":
        path = Path(__file__).parents[2] / "artifacts/vee-risk/rp.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(records, indent=2) + "\n", encoding="utf8")
