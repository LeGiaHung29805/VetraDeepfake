"""M01: one HTTP case, including a delayed P1 and an idempotent finalization."""

import pytest

from backend.app.jobs.runner import run_once

from .test_system_monitoring import PATH, read, staff
from .test_vee_local_context import send
from .test_vee_session_api import auth_headers, cmd_payload, new_uploaded_case, open_session

MEDIA = "application/vnd.vetra.ops-v3+json"


def ops(web, trace=None, status=200, **params):
    url = PATH + ("/traces/" + trace if trace else "/overview")
    res = web.get(
        url, params={} if trace else {"synthetic": True, **params}, headers={"Accept": MEDIA}
    )
    assert res.status_code == status, res.text[:200]
    if status == 200:
        assert res.headers["content-type"].startswith(MEDIA)
        assert res.headers["vary"] == "Accept" and "no-store" in res.headers["cache-control"]
    return res.json()


def flags(monkeypatch):
    for key in ("V2_SAMPLES", "V2_SAMPLE_KB", "RISK_SHADOW", "EXPLAIN_SIMULATION", "MONITORING"):
        monkeypatch.setenv("VETRA_VEE_" + key, "1")
    monkeypatch.setenv("VETRA_VEE_PUBLISHED_KB", "0")


def m01(env):
    web, user, rid, path = new_uploaded_case(env)
    initial = open_session(web, user, path, "AUTH")
    assert initial["decision"]["rule"] == "R13"
    assert initial["question"]["question_id"] == "Q01"
    first = send(web, user, path, initial, "answer", issue=0, selections=["READ"])
    assert first["technical"]["attachment"] == "PENDING"
    assert first["knowledge_deferred"] and first["decision"]["rule"] == "R01"
    extra = web.get(path + "?include_pause_knowledge=true").json()
    assert extra["knowledge"]["cards"][0]["id"] == "K06"
    assert run_once(env.worker)
    current = web.get(path).json()
    assert current["technical"]["attachment"] == "ATTACHED"
    payload = cmd_payload(current, "finalize")
    headers = auth_headers(user)
    for _ in range(2):
        result = web.post(path + "/commands", json=payload, headers=headers).json()
        assert result["state"] == "FINALIZED" and result["version"] == 2
        assert result["technical"] == current["technical"]
    return web, user, rid, path, result


@pytest.fixture(name="sample")
def m01_case(env, monkeypatch):
    flags(monkeypatch)
    return m01(env)


def test_m01_trace(env, sample):
    web, _ = staff(env)
    old = read(web, synthetic=True)
    assert old["counts"]["finalizations"] == old["counts"]["kb_matches"] == 0
    tid = old["case_traces"][0]["trace_id"]
    assert len(read(web, "/traces/" + tid)["events"]) == 3
    trace = ops(web, tid)
    assert trace["vee"]["state"] == "FINALIZED"
    assert trace["vee"]["revision"] == 1
    events = [e for e in trace["events"] if e["stage"] == "VEE"]
    digest = trace["vee"]["digest"]
    assert digest["first_rule"] == "R13" and digest["latest_rule"] == "R01"
    assert digest["shadow_results"] == {"r0 NA": 1, "r1 RANGE": 1}
    assert digest["cards"] == ["K06"] and digest["replayed"]
    assert digest["pause_attachment"] == "PENDING" and digest["questions"] == ["Q01"]
    assert trace["vee"]["decision_version"] == 2 and trace["vee"]["decision_at"]
    assert any(e["reason"] == "PAUSE_SENT" and e["duration_ms"] is not None for e in events)
    reasons = [e["reason"] for e in events]
    assert reasons.count("RESUMED") == 1
    assert reasons.count("FINALIZED") == reasons.count("ISSUED") == 1
    assert (
        reasons.index("ANSWERED") < reasons.index("PAUSE_FIRST") < reasons.index("PRIMARY_ELIGIBLE")
    )
    assert [e["context"]["result"] for e in events if e["reason"] == "SAVED"] == ["NA", "RANGE"]
    assert "K06" in str(events) and "NOT_PILOT" in reasons
    for private in ("READ", "ACT_CONTEXT", "snapshot", "payload_mac", "selections", str(sample[2])):
        assert private not in str(trace)


def test_m01_overview(env, sample):
    web, _ = staff(env)
    d = ops(web)["vee"]
    assert d["sessions"] == d["finalizations"] == d["finalized_cases"] == 1
    assert d["questions"]["issued"] == d["questions"]["answered"] == 1
    assert d["knowledge"]["matches"] == 1
    assert d["shadow"]["records"] == 2 and d["shadow"]["scored_records"] == 1
    assert d["explain"]["reserved"] == d["explain"]["provider_calls"] == 0
    assert d["latency"]["pause_first"]["n"] == 1
    assert d["latency"]["question"]["n"] == 1
    assert d["latency"]["SHADOW"]["n"] == 2
    assert d["latency"]["PAUSE_EXTRA"]["n"] == 1
    assert d["modes"]["shadow"] == {"SHADOW": 1}
    assert d["modes"]["knowledge"] == {"TEST_R8": 1}
    assert d["modes"]["explain"] == {"NOT_PILOT": 1}
    assert d["explain"]["cost"] is d["explain"]["tokens"] is None
    assert d["missing_fields"]["explain.tokens"] == "NOT_MEASURED"
    assert all(
        x["observed_cases"] == x["expected_cases"] == 1 for x in d["group_coverage"].values()
    )
    assert ops(web, synthetic=False)["vee"]["sessions"] == 0
