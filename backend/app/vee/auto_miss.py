"""One-shot, server-pinned EXPLAIN for synthetic STANDARD sessions."""

import hashlib
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from time import perf_counter_ns

from sqlalchemy.exc import SQLAlchemyError

from ..monitoring import vee_steps as monitor
from ..storage.db import execute, one
from ..storage.transactions import Problem, now
from . import auto_inputs, explain, flex, retrieval
from .engine import evaluate
from .step_context import current as observation
from .step_context import note

log = logging.getLogger(__name__)
_NOT_DELIVERED = object()
_simulator = ThreadPoolExecutor(max_workers=4, thread_name_prefix="vee-simulation")


def reader(c, case, state, enabled):
    return retrieval.Reader(c, case, enabled, state.sample_kb_digest)


def selection(state, bundle):
    scopes = state.project(bundle)
    hit = evaluate(bundle, scopes)[0]
    scope = next(s for s in scopes if s.action_ref == hit.action_ref)
    # Q07 changes the independent source hint, never the trusted action or KB key.
    return hit, guidance_scope(scope)


def guidance_scope(scope):
    if not scope.contexts:
        return scope
    return replace(
        scope, contexts=frozenset(item for item in scope.contexts if item[0] != "ACCESS")
    )


def lookup(state, hit, scope, catalog, *, extra=False):
    if (hit.action == "PAUSE" and not extra) or (state.open_issue and state.open_issue.active):
        return None
    if hit.action not in {"VERIFY", "PAUSE"}:
        return None
    return catalog.lookup(
        guidance_scope(scope),
        hit.action,
        hit.rule,
        state.auto.get("lookup"),
        revision=state.auto["evidence_revision"],
    )


def _support_key(state, scope):
    """Bind this explanation to the occurrences used by auto_inputs, never to UI version."""
    facts = [
        (fact.id, fact.event, fact.question, fact.operation, fact.code, fact.parents)
        for fact in state.memory.facts
        if fact.action_ref == scope.action_ref and fact.question != "Q07"
    ]
    value = (scope.action_ref, scope.origin_ref, facts)
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def prepare(state, bundle, catalog, previous=None):
    """Make the cache proof part of the same immutable version as the command."""
    hit, scope = selection(state, bundle)
    meta = state.auto.copy()
    if state.memory:
        meta["context_support"] = _support_key(state, scope)
    if previous is not None:
        old, before = selection(previous, bundle)
        if (
            (batch := observation.get())
            and hit.action == "PAUSE"
            and hit == old
            and scope == before
        ):
            batch.repeat_pause = True
        if (hit, scope, meta["source_revision"]) != (
            old,
            before,
            previous.auto["source_revision"],
        ) or meta.get("context_support") != previous.auto.get("context_support"):
            meta.update(evidence_revision=state.version, guidance_revision=state.version)
    state = replace(state, auto=meta)
    proof = lookup(state, hit, scope, catalog)
    if proof and proof.status in {"MATCH", "MISS", "HINT"}:
        snapshot = proof.snapshot()
        if previous and meta.get("lookup") and not proof.reused:
            meta["guidance_revision"] = state.version
        meta["lookup"] = snapshot
        if (
            proof.status == "HINT"
            and proof.complete
            and not proof.reused
            and not state.open_issue
            and hit.rule == "R11"
            and "Q05" not in state.seen
            and not state.finalized
            and not state.stopped
        ):
            # 005 may suggest a gap once. Only 004 may issue an active question.
            suggested = tuple(
                replace(item, flags=item.flags | {"ORIGIN_GAP"})
                if item.action_ref == hit.action_ref
                else item
                for item in state.base
            )
            offered = replace(state, base=suggested)._offer(
                bundle, action_ref=hit.action_ref, select_cards=lambda *_: ()
            )
            if offered.open_issue and offered.open_issue.question_id == "Q05":
                state = replace(offered, base=state.base)
    elif not state.open_issue:
        meta.pop("lookup", None)
    return state, proof


def withdrawn(c, case):
    return one(c, "SELECT 1 FROM vee_explain_withdrawals WHERE request_id=:r", r=case.request_id)


def eligibility(c, case, state, bundle, proof, enabled, *, pending=False):
    pin = state.auto
    hit, scope = selection(state, bundle)
    if hit.action == "PAUSE":
        return "PAUSE", None
    if state.stopped:
        return "USER_STOP", None
    if not pending and state.finalized:
        return "ALREADY_FINALIZED", None
    if not pending and state.open_issue:
        return "OPEN_QUESTION", None
    if withdrawn(c, case):
        return "SOURCE_REVOKED", None
    if not enabled or not auto_inputs.enabled():
        return "DISABLED", None
    if (
        pin["mode"] != auto_inputs.MODE
        or pin["format"] != flex.FORMAT
        or not flex.compatible(pin["pin"])
    ):
        return "INVALID_OR_UNAVAILABLE", None
    if hit.action != "VERIFY":
        return "NOT_VERIFY", None
    if proof is None:
        return "NOT_RUN", None
    if proof.status in {"REVOKED", "QUARANTINE", "EXPIRED"}:
        return "SOURCE_REVOKED", None
    if not (
        proof.complete and proof.no_card and proof.status == "MISS" and proof.reason == "NO_CARD"
    ):
        return "NEEDS_EVIDENCE" if proof.status == "MISS" else proof.status, None
    if (scope.signals | scope.flags) & {
        "CONFLICT",
        "PENDING",
        "NO_RIGHTS",
        "REVIEW_SCOPE",
        "CLOSED",
    }:
        return "CONFLICT", None
    if state.memory and pin.get("context_support") != _support_key(state, scope):
        return "STALE_REVISION", None
    data = auto_inputs.payload(state, scope)
    return ("ELIGIBLE", data) if data else ("NEEDS_EVIDENCE", None)


def reserve(c, case, state, bundle, proof, enabled, defer):
    reason, data = eligibility(c, case, state, bundle, proof, enabled)
    if data and (not defer or explain.attempt(c, case)):
        reason, data = ("ALREADY_RESERVED" if defer else "DISABLED"), None
    note(
        "EXPLAIN", reason, "OK" if data else "SKIPPED", mode="SIMULATION" if enabled else "DISABLED"
    )
    if data and explain.reserve(c, case, state, data[0], "SUCCESS", fixture=auto_inputs.MODE):
        defer()


def check(c, case, state, bundle, row, enabled, proof):
    if row.fixture != auto_inputs.MODE or not state.auto:
        return "STALE_REVISION", None
    reason, data = eligibility(c, case, state, bundle, proof, enabled, pending=True)
    if not data:
        return (reason if reason in {"DISABLED", "SOURCE_REVOKED"} else "STALE_REVISION"), None
    original = one(
        c,
        """SELECT state->'auto' AS pin FROM vee_session_versions
        WHERE request_id=:r AND version=:v""",
        r=case.request_id,
        v=row.version,
    )
    keys = (
        "source",
        "pin",
        "observed",
        "source_revision",
        "evidence_revision",
        "guidance_revision",
    )
    if (
        not original
        or not original.pin
        or data[0] != row.source_issue
        or original.pin.get("context_support") != state.auto.get("context_support")
        or any(original.pin.get(key) != state.auto[key] for key in keys)
    ):
        return "STALE_REVISION", None
    if row.status != "ACCEPTED" and now() >= explain._deadline(row):
        return "TIMEOUT", None
    return None, data[1]


def _references(state, scope, observation):
    # A corrected fact may have a newer event than an unchanged later answer.
    # Resolve via the original issue and code in the same order as auto_inputs.payload.
    by_issue = {
        (f.issue, f.question, f.code): f.id
        for f in state.memory.facts
        if f.action_ref == scope.action_ref
    }
    refs = {"E1": observation}
    for answer in state.answers:
        issue = answer.issue
        if issue.action_ref != scope.action_ref or issue.question_id == "Q07":
            continue
        if len(answer.codes) != 1:
            raise ValueError("INVALID_GROUNDING")
        key = (issue.number, issue.question_id, answer.codes[0])
        if key not in by_issue:
            raise ValueError("INVALID_GROUNDING")
        refs[f"U{len(refs)}"] = by_issue[key]
    return refs


def _supported(state, bundle, payload, texts):
    """Use the same event traversal as auto_inputs.payload. Never accept wire-supplied IDs."""
    if not state.memory:
        return flex.validate_saved(payload, texts)
    _, scope = selection(state, bundle)
    snapshot = _support_key(state, scope)
    observation = "base:" + str(state.auto["source_revision"]) + ":" + scope.action_ref
    refs = _references(state, scope, observation)
    active = {
        observation,
        *(fact.id for fact in state.memory.facts if fact.action_ref == scope.action_ref),
    }
    evidence = flex.supports(
        payload, texts, refs, state.auto.get("context_support"), active, snapshot
    )
    if not evidence or any(item.verdict != "SUPPORTED" for item in evidence):
        raise ValueError("INVALID_GROUNDING")
    return texts


def project(c, case, state, bundle, enabled, proof, *, transition=False):
    if state.version == 0:  # No command or source update has been committed.
        return None
    row = explain.attempt(c, case)
    if not row:
        return None
    if row.status == "FALLBACK":
        return {"status": "FALLBACK", "reason": row.reason}
    reason, payload = check(c, case, state, bundle, row, enabled, proof)
    if reason:
        # Reads cannot close an attempt. A command invalidating its evidence can.
        if transition and reason != "TIMEOUT":
            explain._fallback(c, case, row, reason)
        return {"status": "FALLBACK", "reason": reason}
    if row.status != "ACCEPTED":
        return {"status": "PENDING"}
    try:
        sentences = _supported(state, bundle, payload, list(row.variants))
    except (TypeError, ValueError):
        if transition:
            explain._fallback(c, case, row, "INVALID_GROUNDING")
        return {"status": "FALLBACK", "reason": "INVALID_GROUNDING"}
    if row.used_at is None:
        execute(
            c,
            """UPDATE vee_explain_attempts SET used_at=clock_timestamp()
            WHERE request_id=:r AND status='ACCEPTED' AND used_at IS NULL""",
            r=case.request_id,
        )
    return {"status": "READY", "sentences": sentences}


def _active(c, case, state, bundle, status):
    row = explain.attempt(c, case)
    if not row or row.status != status:
        return None
    catalog = reader(c, case, state, auto_inputs.enabled())
    proof = lookup(state, *selection(state, bundle), catalog)
    reason, payload = check(c, case, state, bundle, row, True, proof)
    if reason:
        explain._fallback(c, case, row, reason)
        return None
    return row, payload


def claim(c, case, state, bundle):
    active = _active(c, case, state, bundle, "RESERVED")
    if not active:
        return None
    _row, payload = active
    claimed = one(
        c,
        """UPDATE vee_explain_attempts SET status='DISPATCHED',
            dispatched_at=clock_timestamp() WHERE request_id=:r AND status='RESERVED'
            AND clock_timestamp()<least(expires_at,:expiry) RETURNING *""",
        expiry=case.expires_at,
        r=case.request_id,
    )
    return (claimed, payload) if claimed else None


def finish(c, case, state, bundle, payload, result, failure):
    # Do not take the timestamp of the final write before a contended row lock.
    one(
        c,
        "SELECT request_id FROM vee_explain_attempts WHERE request_id=:r FOR UPDATE",
        r=case.request_id,
    )
    active = _active(c, case, state, bundle, "DISPATCHED")
    if not active:
        return
    row, current = active
    if payload != current:
        failure = "STALE_REVISION"
    if not failure:
        try:
            result = _supported(state, bundle, current, result)
        except (TypeError, ValueError):
            failure = "INVALID_GROUNDING"
    if failure:
        explain._fallback(c, case, row, failure)
        return
    # Check the database clock at the final write, not just at adapter return.
    accepted = one(
        c,
        """WITH stamp AS MATERIALIZED (SELECT clock_timestamp() AS t)
        UPDATE vee_explain_attempts SET status='ACCEPTED', variants=CAST(:out AS text[]),
        completed_at=stamp.t FROM stamp WHERE request_id=:r AND status='DISPATCHED'
        AND received_at IS NOT NULL AND stamp.t < :deadline AND stamp.t < :expiry RETURNING request_id""",
        r=case.request_id,
        out=result,
        deadline=explain._deadline(row),
        expiry=case.expires_at,
    )
    if not accepted:
        explain._fallback(c, case, row, "TIMEOUT")
    return bool(accepted)


def _receive(db, context, row, payload):
    """The local adapter has received the input. No receipt for a queued task."""
    with db.begin() as c:
        case, state, bundle = context(c)
        active = _active(c, case, state, bundle, "DISPATCHED")
        if not active or payload != active[1]:
            return _NOT_DELIVERED
        received = one(
            c,
            """UPDATE vee_explain_attempts SET received_at=clock_timestamp()
            WHERE request_id=:r AND status='DISPATCHED' AND received_at IS NULL
            AND clock_timestamp() < least(:deadline,:expiry) RETURNING request_id""",
            expiry=case.expires_at,
            r=case.request_id,
            deadline=explain._deadline(row),
        )
        if not received:
            raise TimeoutError
    return flex.simulate(payload)


def dispatch(db, context, claimed):
    """Claim is committed. Never retry an ambiguous send, even after a process restart."""
    row, payload = claimed
    try:
        started = perf_counter_ns()
        failure = result = None
        try:
            if not auto_inputs.enabled():
                failure = "DISABLED"
            elif not explain.remaining(row):
                failure = "TIMEOUT"
            else:
                pending = _simulator.submit(_receive, db, context, row, payload)
                try:
                    raw = pending.result(timeout=explain.remaining(row))
                finally:
                    pending.cancel()
                if raw is _NOT_DELIVERED:
                    return
                if not explain.remaining(row):
                    failure = "TIMEOUT"
                else:
                    # No database lock during validation. A newer owner command may
                    # invalidate this result before the final transactional recheck.
                    with db.begin() as c:
                        active = _active(c, *context(c), "DISPATCHED")
                        if not active or payload != active[1]:
                            return
                    result = flex.validate(payload, raw)
        except TimeoutError:
            failure = "TIMEOUT"
        except ValueError as exc:
            failure = (
                str(exc) if str(exc) in {"SCHEMA_INVALID", "INVALID_GROUNDING"} else "ADAPTER_ERROR"
            )
        except Exception:  # noqa: BLE001  # No adapter content or exception text in telemetry.
            failure = "ADAPTER_ERROR"
        elapsed = (perf_counter_ns() - started) // 1_000_000
        with db.begin() as c:
            accepted = finish(c, *context(c), payload, result, failure)
        if accepted:
            monitor.record_background("EXPLAIN", "SIMULATION", elapsed)
    except (Problem, SQLAlchemyError):
        log.info("VEE_AUTO_RESULT_UNAVAILABLE")
