from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest

from backend.app.analysis.service import assessment
from backend.app.analysis.store import accept
from backend.app.history.replay import context, snapshot
from backend.app.jobs.leases import claim, complete
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem
from backend.app.verification.store import apply, start
from backend.tests.fakes.inference import result


def opened(env, mode="B3", manual=False):
    with env.app.begin() as c:
        r = accept(c, env.a, uuid4().hex, bytes(32))
    with env.worker.begin() as c:
        complete(c, claim(c, "fixture"), result(mode) if mode else None)
    with env.app.begin() as c:
        start(c, env.a, r, manual=manual)
    return r


def turn(env, r, v, op, event=None, **kw):
    with env.app.begin() as c:
        return apply(c, env.a, r, event or uuid4().hex, v, op, **kw)


def test_db03(env):
    r = opened(env)
    p = turn(env, r, 0, "propose", answers={"PRESS": "YES"})
    args = {"proposal": p["id"], "action": "PAUSE"}
    first = turn(env, r, 1, "confirm", "evt", **args)
    assert turn(env, r, 1, "confirm", "evt", **args) == first
    with env.app.begin() as c:
        fact = context(c, env.a, r)["facts"][0]["fact_id"]
    turn(env, r, 2, "finalize")
    turn(env, r, 3, "reopen", revision=2)
    turn(env, r, 4, "retract", fact=fact, action="VERIFY")
    turn(env, r, 5, "finalize")
    with env.app.begin() as c:
        ctx = context(c, env.a, r)
        assert (ctx["version"], ctx["revision"], ctx["facts"]) == (6, 4, [])
        assert snapshot(c, env.a, r, 2)["action"] == "PAUSE"
        assert snapshot(c, env.a, r, 4)["action"] == "VERIFY"
        assert execute(c, "select score from p1_assessments").scalar_one() == 0.79
        assert execute(c, "select count(*) from finalizations").scalar_one() == 2


def test_db05(env):
    r = opened(env)

    def submit(k):
        try:
            turn(env, r, 0, "propose", event=k, answers={"DUBBED": "YES"})
            return 200
        except Problem as e:
            return e.status

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(submit, ["a", "b"])) == [200, 409]
    with pytest.raises(RuntimeError), env.app.begin() as c:
        apply(c, env.a, r, "stop", 1, "stop")
        raise RuntimeError
    turn(env, r, 1, "stop", "stop")
    with pytest.raises(Problem, match="CONFLICT"):
        turn(env, r, 1, "skip", "stop")


def test_db04_dependency_order(env):
    from sqlalchemy.exc import DBAPIError

    r = opened(env)
    ids = []
    for index, code in enumerate(["DUBBED", "REPOST", "DISCLOSE", "AUTH"]):
        p = turn(env, r, index * 2, "propose", answers={code: "YES"})
        turn(
            env,
            r,
            index * 2 + 1,
            "confirm",
            proposal=p["id"],
            parents=ids[-1:] if index < 3 else [],
        )
        with env.app.begin() as c:
            ids.append(context(c, env.a, r)["facts"][-1]["fact_id"])
    with pytest.raises(DBAPIError), env.app.begin() as c:
        execute(
            c,
            "INSERT INTO fact_dependencies VALUES(:r,:later,:earlier)",
            r=r,
            later=ids[2],
            earlier=ids[0],
        )
    turn(env, r, 8, "retract", fact=ids[0])
    p = turn(env, r, 9, "propose", answers={"DUBBED": "UNKNOWN"})
    turn(env, r, 10, "confirm", proposal=p["id"])
    with env.app.begin() as c:
        result = context(c, env.a, r)
        assert result["revision"] == 7
        assert [(item["code"], item["value"]) for item in result["facts"]] == [
            ("AUTH", "YES"),
            ("DUBBED", "UNKNOWN"),
        ]


def test_ct02_ct03(env):
    import json
    from pathlib import Path

    from jsonschema import Draft202012Validator

    schema = next(
        (Path(__file__).parents[2] / "specs/backend").glob("009-*/contracts/context.schema.json")
    )
    validator = Draft202012Validator(json.loads(schema.read_text(encoding="utf8")))
    r = opened(env, manual=True)
    turn(env, r, 0, "finalize")
    with env.app.begin() as c:
        out = context(c, env.a, r)
        validator.validate(out)
        assert out["asked_count"] == 0
        r2 = accept(c, env.a, "next", bytes(32))
    with env.worker.begin() as c:
        complete(c, claim(c, "test"), result())
    with env.app.begin() as c:
        start(c, env.a, r2, question=("Q1", "PAY", "PRESS"))
        validator.validate(context(c, env.a, r2))
    with pytest.raises(Problem):
        turn(env, r2, 0, "quick", question="Q2", value="NO")
    turn(env, r2, 0, "skip", next_question=("Q2", "PRESS", "PAY"))
    turn(env, r2, 1, "quick", question="Q2", value="UNKNOWN", next_question=("Q3", "AUTH", "PAY"))
    with pytest.raises(Problem, match="QUESTION_LIMIT"):
        turn(env, r2, 2, "skip", next_question=("Q4", "APP", "PAY"))
    turn(env, r2, 2, "stop")
    turn(env, r2, 3, "propose", answers={"APP": "NO"})
    with env.app.begin() as c:
        ctx = context(c, env.a, r2)
        validator.validate(ctx)
        assert ctx["stopped"] and ctx["asked_count"] == 3


@pytest.mark.parametrize("mode", ["B1", "B2", "NONE"])
def test_unscored(env, mode):
    r = opened(env, mode)
    with env.app.begin() as c:
        assert snapshot(c, env.a, r, 1)["score"] is None
        expected = {"B1": "PARTIAL_VISUAL", "B2": "PARTIAL_AUDIO", "NONE": "ABSTAIN"}
        assert assessment(c, env.a, r)["vee_state"] == expected[mode]


def test_failed_and_pending(env):
    with env.app.begin() as c:
        r = accept(c, env.a, "pending", bytes(32))
    with pytest.raises(Problem), env.app.begin() as c:
        start(c, env.a, r)
    with env.worker.begin() as c:
        complete(c, claim(c, "offline"), None)
    with pytest.raises(Problem), env.app.begin() as c:
        start(c, env.a, r)
