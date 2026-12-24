"""M02, M03, M06 and M09. Each test owns an isolated schema."""

from backend.app.monitoring import vee_trace
from backend.app.storage.db import execute

from .test_analysis_lifecycle import upload
from .test_human_review import finalized
from .test_system_monitoring import MEDIA, PATH, staff
from .test_vee_local_context import send
from .test_vee_monitoring import (
    m01_case,  # noqa: F401
    ops,
)
from .test_vee_session_api import API, open_session


def test_mixed(env, sample):
    owner, user, _, path, final = sample
    op, _ = staff(env)
    finalized(env, handle="legacy")
    reopened = send(owner, user, path, final, "reopen")
    old = ops(op)["vee"]
    assert old["finalized_now"] == 0 and old["finalized_cases"] == 1 and old["stopped"] == 1
    send(owner, user, path, reopened, "finalize")
    rid = upload(owner, user, key="next").json()["request_id"]
    new = "/web" + API + rid
    session = open_session(owner, user, new, "AUTH")
    send(owner, user, new, session, "answer", issue=0, selections=["SKIP"])
    result = ops(op, protocol="V2", vee_state="FINALIZED")
    v = result["vee"]
    assert result["counts"]["cases"] == 3 and result["counts"]["finalizations"] == 1
    assert v["sessions"] == 2 and v["finalizations"] == 2 and v["reopens"] == 1
    assert v["finalized_cases"] == v["never_finalized"] == 1
    assert v["questions"]["issued"] == 2 and v["questions"]["skipped"] == 1
    assert v["questions"]["answered"] == 1
    assert len(result["case_traces"]) == 1
    assert ops(op, protocol="LEGACY")["vee"] == v
    ops(op, status=422, protocol="LEGACY", vee_state="ACTIVE")
    assert op.get(PATH + "/overview?protocol=V2", headers={"Accept": MEDIA}).status_code == 422
    upload(owner, user, key="no-session")
    assert ops(op, protocol="NONE")["vee"]["sessions"] == 2


def test_partial_and_limits(env, sample, monkeypatch):
    web, _ = staff(env)
    with env.migrate.begin() as c:
        execute(c, "ALTER TABLE vee_risk_shadow RENAME TO missing_shadow")
    data = ops(web)
    assert data["partial"] and data["vee"]["shadow"] is None
    assert data["vee"]["finalizations"] == 1
    assert data["vee"]["missing_fields"]["shadow"] == "SOURCE_UNAVAILABLE"
    group = data["vee"]["group_coverage"]["shadow"]
    assert group["observed_cases"] is None and not group["complete"]
    assert data["vee"]["modes"]["shadow"] is None
    assert data["vee"]["group_coverage"]["decisions"]["complete"]
    monkeypatch.setattr(vee_trace, "LIMIT", 4)
    partial = ops(web)
    assert partial["vee"]["questions"] is None
    assert partial["vee"]["finalizations"] == 1 and partial["truncated"]


def test_m11_missing_steps(env, monkeypatch):
    from .test_vee_monitoring import flags, m01

    flags(monkeypatch)
    with env.migrate.begin() as c:
        execute(c, "ALTER TABLE vee_monitoring_steps RENAME TO missing_steps")
    m01(env)
    web, _ = staff(env)
    v = ops(web)["vee"]
    assert v["finalizations"] == 1 and v["knowledge"] is None
    assert v["shadow"]["records"] == 2


def test_m09_timeline_limit_and_legacy(env, sample):
    from uuid import uuid4

    from backend.app.monitoring.vee_steps import insert

    rid = sample[2]
    web, _ = staff(env)
    tid = ops(web)["case_traces"][0]["trace_id"]
    with env.app.begin() as c:
        insert(
            c,
            rid,
            2,
            1,
            uuid4(),
            [
                {
                    "kind": "KNOWLEDGE",
                    "reason": "READ_FAILED",
                    "status": "ERROR",
                    "context": {"purpose": "GUIDANCE", "lookup": "ERROR"},
                }
            ]
            * 201,
        )
    first = ops(web, tid)
    assert first["truncated"] and len(first["events"]) == 200
    assert first["events"] == ops(web, tid)["events"]
    assert first["vee"]["finalizations"] == 1
    assert ops(web)["vee"]["knowledge"]["READ_FAILED"] == 201
    with env.migrate.begin() as c:
        execute(c, "DELETE FROM vee_monitoring_steps")
    v = ops(web)["vee"]
    assert v["questions"] is None and v["missing_fields"]["questions"] == "LEGACY_UNOBSERVED"
    assert v["finalized_now"] == 1 and v["shadow"]["records"] == 2


def test_m03_edits_and_context(env, monkeypatch):
    from .test_vee_local_context import option
    from .test_vee_monitoring import flags
    from .test_vee_session_api import new_uploaded_case

    flags(monkeypatch)
    web, u, _, path = new_uploaded_case(env)
    start = open_session(web, u, path, "SCREEN")
    before = send(web, u, path, start, "answer", issue=0, selections=["YES"])
    send(web, u, path, start, "answer", expected=409, issue=0, selections=["NO"])
    opened = send(web, u, path, before, "open_context", **option(before, "Q11"))
    issue = opened["question"]["issue"]
    done = send(web, u, path, opened, "answer", issue=issue, selections=["DONE"])
    edited = send(web, u, path, done, "replace", issue=issue, selections=["PREPARING"])
    send(web, u, path, edited, "retract", issue=issue)
    op, _ = staff(env)
    v = ops(op)["vee"]
    q = v["questions"]
    assert q["issued"] == q["answered"] == q["context_issued"] == q["context_answered"] == 1
    assert q["edited"] == q["retracted"] == 1
    assert v["shadow"]["revisions"] == 5


def test_m05_kb_failure_and_withdrawal(env, monkeypatch):
    from backend.app.vee import sample_knowledge, service
    from backend.app.vee.engine import Scope

    from .conftest import person
    from .test_vee_monitoring import flags
    from .test_vee_session_api import new_uploaded_case

    flags(monkeypatch)
    scope = Scope("ACT_A", direct=frozenset({"SCREEN_REQUEST", "PRESS"}))
    monkeypatch.setattr(service, "initial_scopes", lambda _: (scope,))
    web, u, _, path = new_uploaded_case(env)
    open_session(web, u, path)
    operator, _ = staff(env)
    tid = ops(operator)["case_traces"][0]["trace_id"]
    assert ops(operator, tid)["vee"]["digest"]["knowledge_reason"] == "PAUSE_FIRST"
    extra = path + "?include_pause_knowledge=true"
    assert web.get(extra).json()["knowledge"]["cards"][0]["id"] == "K35"

    def unavailable(_):
        raise OSError

    with monkeypatch.context() as patch:
        patch.setattr(sample_knowledge, "load_sample_kb", unavailable)
        assert web.get(extra).json()["knowledge"] is None
    with env.migrate.begin() as c:
        publisher = person(c, "publisher")
    with env.app.begin() as c:
        sample_knowledge.revoke(c, publisher, "CARD", "K35", "SOURCE_WITHDRAWN")
    assert web.get(extra).json()["knowledge"] is None
    overview = ops(operator)
    kb = overview["vee"]["knowledge"]
    assert kb["matches"] == kb["READ_FAILED"] == kb["CARD_BLOCKED"] == kb["eligible"] == 1
    assert not kb.get("NO_CARD")
    trace = ops(operator, overview["case_traces"][0]["trace_id"])
    assert "K35" not in str(trace)
    assert trace["vee"]["digest"]["knowledge_reason"] == "CARD_BLOCKED"


def test_m09_distribution():
    from types import SimpleNamespace

    from backend.app.monitoring.vee_metrics import counts

    steps = [
        SimpleNamespace(
            kind="RULE",
            request_id=1,
            version=0,
            context={"rule": "R01", "action": "PAUSE", "transition": True, "winner": True},
            reason="RECORDED",
            duration_ms=ms,
        )
        for ms in [100, 200, 600, None]
    ]
    d = counts(steps)[4]["rule"]
    assert (d["n"], d["missing"], d["p50_ms"], d["p95_ms"]) == (3, 1, 200, 600)


def test_link_cap_is_after_filter(env, sample, monkeypatch):
    from uuid import uuid4

    from backend.app.monitoring import overview

    op, _ = staff(env)
    query = overview.case_rows

    class Row(dict):
        __getattr__ = dict.__getitem__

    size = 21

    def cohort(*args):
        single = query(*args)[0]
        return [
            single,
            *(
                Row(dict(single), request_id=uuid4(), trace_id=uuid4(), case_ref=uuid4())
                for _ in range(size - 1)
            ),
        ]

    monkeypatch.setattr(overview, "case_rows", cohort)
    all_cases = ops(op)
    assert len(all_cases["case_traces"]) == 20 and all_cases["case_traces_truncated"]
    none = ops(op, protocol="NONE")
    assert len(none["case_traces"]) == 20 and not none["case_traces_truncated"]
    assert len(ops(op, protocol="V2")["case_traces"]) == 1
    assert none["vee"]["coverage"]["sessions"]["denominator"] == 21
    size = 5000
    assert ops(op)["vee"]["coverage"]["sessions"]["denominator"] == size
    size += 1
    overflow = ops(op)
    assert overflow["truncated"] and overflow["vee"]["sessions"] is None
    assert overflow["vee"]["missing_fields"]["sessions"] == "SOURCE_LIMIT"


def test_detail_source_limits_and_query_count(monkeypatch):
    from types import SimpleNamespace

    calls = []
    item = SimpleNamespace(request_id=0)

    def result(_, query, *, ids, cap):
        calls.append(query)
        assert cap == 50_001
        return [item] * size if "FROM verification_sessions" in query else []

    monkeypatch.setattr(vee_trace, "rows", result)
    monkeypatch.setattr(vee_trace, "optional", lambda c, run: run())
    size = 50_000
    first = vee_trace.Sources(None, [0])
    assert "legacy" not in first.missing
    n = len(calls)
    size += 1
    second = vee_trace.Sources(None, list(range(5000)))
    assert second.missing["legacy"] == "SOURCE_LIMIT"
    assert len(calls) == n * 2 == 2 * len(vee_trace.QUERIES)


def test_m09_first_pause_uses_version_and_retains_missing():
    from types import SimpleNamespace

    from backend.app.monitoring.vee_metrics import counts

    def rule(rid, version):
        return SimpleNamespace(
            request_id=rid,
            version=version,
            kind="RULE",
            reason="RECORDED",
            context={"winner": True, "transition": True, "action": "PAUSE", "rule": "R01"},
            duration_ms=2,
        )

    def stamp(version, ms):
        return SimpleNamespace(
            request_id=1,
            version=version,
            kind="SESSION",
            reason="PAUSE_SENT",
            context={},
            duration_ms=ms,
        )

    values = counts([rule(1, 3), stamp(3, 800), rule(1, 1), stamp(1, 240), rule(2, 0)])[4]
    assert values["rule"]["p95_ms"] == 2
    assert values["pause_first"] == {
        "p50_ms": 240,
        "p95_ms": 240,
        "n": 1,
        "missing": 1,
        "reason": None,
    }


def test_m05_no_card_expiry_and_pin_do_not_mix(env, monkeypatch, sample):
    from dataclasses import replace

    from backend.app.vee import sample_knowledge
    from backend.app.vee.sample_catalog import CURRENT, load_sample_kb
    from backend.app.vee.step_context import kb_failure

    owner, _, _, path, _ = sample
    op, _ = staff(env)
    tid = ops(op)["case_traces"][0]["trace_id"]
    kb = load_sample_kb(CURRENT)

    def expired(*args):
        kb_failure("EXPIRED", "EXPIRED")
        return None, frozenset()

    for name, value in (
        ("PIN_MISMATCH", replace(kb, digest="wrong")),
        ("EXPIRED", None),
        ("NO_CARD", replace(kb, cards=())),
    ):
        with monkeypatch.context() as patch:
            if value is None:
                patch.setattr(sample_knowledge, "projection", expired)
            else:
                patch.setattr(sample_knowledge, "load_sample_kb", lambda _, v=value: v)
            body = owner.get(path + "?include_pause_knowledge=true").json()
            assert body["decision"]["action"] == "PAUSE" and body["knowledge"] is None
        trace = ops(op, tid)["vee"]["digest"]
        assert trace["knowledge_reason"] == name and not trace["cards"]
    counts = ops(op)["vee"]["knowledge"]
    assert counts["NO_CARD"] == counts["EXPIRED"] == counts["PIN_MISMATCH"] == 1
    assert counts["matches"] == 1 and counts["eligible"] == 2
    assert counts["NEEDS_EVIDENCE"] >= 1


def test_m06_runtime_is_not_history(env, sample, monkeypatch):
    op, _ = staff(env)
    first = ops(op)["vee"]
    assert first["runtime"]["risk"] == "SHADOW"
    monkeypatch.setenv("VETRA_VEE_RISK_SHADOW", "0")
    second = ops(op)["vee"]
    assert second["runtime"]["risk"] == "DISABLED"
    assert second["modes"] == first["modes"]
    assert second["shadow"] == first["shadow"]
    assert second["modes"]["shadow"] == {"SHADOW": 1}
