"""Local HTTPS controller. Raw owner sessions, cookies, test media and proofs stay here."""

import os
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from types import SimpleNamespace

from .pairs import blind, require


def frame(view, utterance, op):
    targets = []
    questions = [(a["edit_question"], a["selections"][0]) for a in view["answers"]]
    if view["question"]:
        questions.append((view["question"], None))
    for question, value in questions:
        q = question["question_id"]
        targets.append(
            {
                "index": len(targets),
                "question": q,
                "current": value,
                "operation": op if q == "Q11" else None,
                "options": [o["code"] for o in question["options"]],
                "allowed": ["ANSWER"] if value is None else ["REPLACE", "RETRACT"],
            }
        )
    return blind({"utterance": utterance, "targets": targets}, "M2")


def describe(view):
    return {
        "facts": [f"{a['question_id']}={a['selections'][0]}" for a in view["answers"]],
        "sources": [f["source"] for f in view["context"]["facts"]],
        "action": view["decision"]["action"],
        "rule": view["decision"]["rule"],
        "question": (view["question"] or {}).get("question_id"),
        "cards": [c["id"] for c in (view["knowledge"] or {}).get("cards", [])],
        "asked": view["asked_count"],
        "missing": bool(view["context"]["missing_progress"]),
        "revision": view["context"]["revision"],
        "version": view["version"],
    }


def issue_list(view):
    return [a["issue"] for a in view["answers"]] + (
        [view["question"]["issue"]] if view["question"] else []
    )


def protocol(web, user, path, current, op, line):
    from backend.tests.test_vee_context_preview import preview

    wire = frame(current, line, op)
    start = perf_counter()
    prediction = preview(web, user, path, current, text=line)
    ms = round((perf_counter() - start) * 1000, 3)
    observed = web.get(path).json()
    require(
        all(
            current[k] == observed[k]
            for k in (
                "version",
                "context",
                "technical",
                "asked_count",
                "answers",
                "question",
                "decision",
                "knowledge",
            )
        ),
        "PREVIEW_MUTATION",
    )
    target = prediction["issue"]
    return wire, {
        "decision": prediction["decision"],
        "intent": prediction["intent"],
        "target": issue_list(current).index(target) if target is not None else -1,
        "selections": prediction["selections"],
        "reason": prediction["reason"],
        "ms": ms,
    }


def proof_for(env, rid, view):
    """Local D08 proof, never a provider payload."""
    from backend.app.storage.db import one
    from backend.app.vee import auto_miss, service
    from backend.app.vee.bundle import load_bundle

    with env.app.begin() as conn:
        row = one(
            conn,
            "SELECT * FROM vee_session_versions WHERE request_id=:r AND version=:v",
            r=rid,
            v=view["version"],
        )
        session = service._decode(row, load_bundle())
        index = session.memory
        proof = {
            "ids": [f.id for f in index.facts],
            "closed": list(map(list, index.closed)),
            "parents": [[list(g) for g in f.parents] for f in index.facts],
        }
        require(len(proof["ids"]) == len(view["answers"]), "PROJECTION_MISMATCH")
        hit, scope = auto_miss.selection(session, load_bundle())
        proof["flags"] = sorted(scope.guidance_signals)
        if session.auto and hit.action == "VERIFY" and not session.open_issue:
            case = one(
                conn, "SELECT * FROM analysis_requests WHERE request_id=:r", r=rid
            )
            catalog = auto_miss.reader(conn, case, session, True)
            lookup = auto_miss.lookup(session, hit, scope, catalog)
            eligibility, _ = auto_miss.eligibility(
                conn, case, session, load_bundle(), lookup, True
            )
            proof["no_card"] = bool(
                lookup and lookup.no_card and eligibility == "ELIGIBLE"
            )
            proof["lookup"] = lookup.reason if lookup else "NOT_RUN"
            proof["eligibility"] = eligibility
        return proof


@contextmanager
def sandbox():
    """Fixtures use a fresh PostgreSQL schema. No contact with any external network."""
    import pytest

    from backend.app.storage.db import url
    from backend.serve import certificate
    from backend.tests import conftest, test_identity_consent
    from backend.tests.test_vee_risk_benchmark import use_local_pools
    from scripts.vee_or24_loopback import transport

    require(__debug__, "ASSERTIONS_REQUIRED")
    for role in ("migrate", "app", "worker", "purge"):
        db = url(role, True)
        require(
            db.host in {"127.0.0.1", "localhost", "::1"}
            and db.database == "vetra_test",
            "NOT_LOCAL_TEST",
        )
    with pytest.MonkeyPatch.context() as patch:
        for name in list(os.environ):
            if (
                name.startswith("VETRA_VEE_")
                or "GEMINI" in name
                or name in ("GOOGLE_API_KEY", "VETRA_CONTEXT_LAB")
            ):
                patch.delenv(name)
        conftest.no_network.__wrapped__(patch)
        with (
            closing(conftest.db.__wrapped__()) as schema,
            TemporaryDirectory() as tmp,
            ExitStack() as stack,
        ):
            env = conftest.env.__wrapped__(next(schema))
            use_local_pools(env, patch, SimpleNamespace(addfinalizer=stack.callback))
            cert, key = certificate(Path(tmp))
            requests = []

            def client(app, *, base_url):
                require(base_url == "https://testserver", "NOT_LOOPBACK")
                return stack.enter_context(
                    transport(app, cert, key, requests, {"views": [], "events": []})
                )

            patch.setattr(test_identity_consent, "TestClient", client)
            yield env, patch, requests


def episode(prefix, change, probe, confirm):
    """The referee supplies the allowed command only after committing first prediction."""
    from backend.app.jobs.runner import run_once
    from backend.tests.test_vee_local_context import option, send
    from backend.tests.test_vee_memory import enable, write
    from backend.tests.test_vee_or24 import setup_auto
    from backend.tests.test_vee_session_api import new_uploaded_case, open_session

    with sandbox() as (env, patch, requests):
        enable(patch)
        profile = prefix["profile"]
        if profile.startswith("AUTO_"):
            web, user, rid, path, view = setup_auto(env, patch, profile[5:])
        else:
            web, user, rid, path = new_uploaded_case(env)
            require(run_once(env.worker), "WORKER")
            view = open_session(web, user, path, profile)
        initial = view
        operation = None
        for step in prefix["steps"]:
            if step in {"Q07", "Q11"}:
                choice = option(view, step)
                if choice["operation"]:
                    operation = choice["operation"]
                view = send(web, user, path, view, "open_context", **choice)
            else:
                view = write(
                    web, user, path, view, "answer", view["question"]["issue"], step
                )
        before = describe(view)
        history = proof_for(env, rid, view)
        change_frame, first = protocol(web, user, path, view, operation, change)
        cmd = confirm(change_frame, first)
        started = perf_counter()
        if cmd:
            verb, target, selections = cmd
            require(
                verb in {"answer", "replace", "retract"}
                and 0 <= target < len(issue_list(view)),
                "UNAUTHORIZED_COMMAND",
            )
            view = write(
                web, user, path, view, verb, issue_list(view)[target], *selections
            )
        wall = (perf_counter() - started) * 1000 if cmd else None
        after = describe(view)
        require(
            view["technical"] == initial["technical"]
            and view["version"] == before["version"] + bool(cmd),
            "TECHNICAL_OR_VERSION_CHANGED",
        )
        require(
            after["action"] != "PAUSE"
            or (
                not after["question"]
                and not after["cards"]
                and view["knowledge_deferred"]
                and view["explanation"] is None
            ),
            "PAUSE_BLOCKED",
        )
        final_proof = proof_for(env, rid, view)
        follow_frame, second = protocol(web, user, path, view, operation, probe)
        loaded = web.get(path).json()
        closed = send(web, user, path, loaded, "finalize")
        reopened = send(web, user, path, closed, "reopen")
        current = proof_for(env, rid, reopened)
        preserved = (
            loaded["context"] == view["context"]
            and loaded["technical"] == view["technical"]
            and describe(loaded) == after
            and reopened["technical"] == view["technical"]
            and reopened["state"] == "STOPPED"
            and not reopened["question"]
            and current["ids"] == final_proof["ids"]
            and current["parents"] == final_proof["parents"]
            and reopened["context"]["facts"] == loaded["context"]["facts"]
            and reopened["asked_count"] == view["asked_count"]
            and not any(r["editable"] for r in closed["context"]["facts"])
        )
        require(preserved, "LIFECYCLE")
        return {
            "before": before,
            "after": after,
            "reload": describe(loaded),
            "history": history,
            "proof": final_proof,
            "request_count": len(requests),
            "lifecycle": preserved,
            "command_ms": round(wall, 3) if wall else None,
            "frames": [change_frame, follow_frame],
            "api": [first, second],
        }
