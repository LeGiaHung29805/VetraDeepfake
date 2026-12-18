from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from backend.app.access import consent
from backend.app.storage.db import execute
from backend.app.storage.transactions import Problem

from .test_context_store import opened, turn


def test_parallel_consent(env):
    r = opened(env)
    sync = Barrier(2)

    def write(scope):
        try:
            with env.app.begin() as c:
                sync.wait(timeout=5)
                consent.put(c, env.a, r, scope, True, 0, consent.NOTICE, scope)
                return 200
        except Problem as e:
            return e.status

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(write, ["chat", "media"])) == [200, 409]
    with env.app.begin() as c:
        assert len(consent.read(c, env.a, r)["history"]) == 1


def test_ct06_ct07(env):
    r = opened(env)
    opts = {"share_codes": True, "notice": consent.NOTICE, "topic": "PAY", "consent_version": 0}
    turn(env, r, 0, "finalize", "event", **opts)
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM topic_contributions").scalar_one() == 1
        consent.put(c, env.a, r, "share_codes", False, 1, consent.NOTICE, "withdraw")
    turn(env, r, 0, "finalize", "event", **opts)
    turn(env, r, 1, "reopen", revision=1)
    with pytest.raises(Problem, match="CONSENT_CONFLICT"):
        turn(env, r, 2, "finalize", **opts)
    turn(env, r, 2, "finalize", share_codes=True)
    with env.app.begin() as c:
        assert execute(c, "SELECT count(*) FROM topic_contributions").scalar_one() == 0
        assert not consent.read(c, env.a, r)["scopes"]["share_codes"]


def test_media_grant_cannot_be_replayed_as_new(env):
    r = opened(env)
    with env.app.begin() as c:
        consent.put(c, env.a, r, "media", True, 0, consent.NOTICE, "k")
        consent.put(c, env.a, r, "media", False, 1, consent.NOTICE, "k2")
        consent.put(c, env.a, r, "media", True, 0, consent.NOTICE, "k")
        assert not consent.read(c, env.a, r)["scopes"]["media"]
