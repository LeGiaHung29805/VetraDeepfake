"""Transactional Vee v2 session persistence for an authorized analysis case."""

import asyncio
import hmac
import json
from dataclasses import fields, replace
from functools import cache, partial
from time import perf_counter_ns
from uuid import uuid5

from sqlalchemy.exc import SQLAlchemyError

from ..access.auth import bearer
from ..access.scope import owner
from ..monitoring import vee_steps as monitor
from ..storage.db import execute, one
from ..storage.transactions import Intent, Problem, mac, now
from . import (
    auto_inputs,
    auto_miss,
    context_memory,
    context_preview,
    explain,
    explain_response,
    published_knowledge,
    risk,
    sample_knowledge,
)
from .api_inputs import initial_scopes, technical, with_current_evidence
from .api_models import VeePreviewResult, VeeSessionView
from .bundle import PROFILE, load_bundle
from .context_questions import OPERATIONS, SOURCE_HINTS, question_for_issue
from .engine import Scope, changes_primary_card, evaluate
from .protocol import require_protocol
from .session import Answer, Issue, Session

SCOPE_SETS = ("direct", "negated", "confirmed", "denied", "flags")


@cache
def _field_names(cls):
    return tuple(f.name for f in fields(cls))


def _record(record):
    # Snapshot only declared fields. No deep copy of immutable evidence or
    # lookup results is needed for synchronous JSON serialization.
    if type(record) not in (
        Session,
        Scope,
        Answer,
        Issue,
        context_memory.Fact,
        context_memory.Memory,
    ):
        raise TypeError("Unexpected session record")
    return {key: getattr(record, key) for key in _field_names(type(record))}


def _encode(state):
    result = _record(state)
    result["base"] = [_record(scope) for scope in state.base]
    for key in (
        "sample_kb_digest",
        "published_kb_id",
        "explain_profile",
        "auto",
        "risk_policy",
        "risk_revision",
        "memory",
        "issue_support",
    ):
        if result[key] is None:
            result.pop(key)
    for scope in result["base"]:
        if scope["origin_ref"] is None:
            scope.pop("origin_ref")
        if not scope["same_payment"]:
            scope.pop("same_payment")
        for name in (*SCOPE_SETS, "contexts"):
            scope[name] = sorted(scope[name])
    result["seen"] = sorted(state.seen)
    return json.dumps(result, ensure_ascii=False, default=_record, separators=(",", ":"))


def _decode(row, bundle):
    if row.bundle_digest != bundle.digest:
        raise Problem(409, "VEE_BUNDLE_UNAVAILABLE")
    raw = row.state
    try:
        base = tuple(
            Scope(
                **(
                    dict(item)
                    | {name: frozenset(item[name]) for name in SCOPE_SETS}
                    | {"contexts": frozenset(map(tuple, item["contexts"]))}
                )
            )
            for item in raw["base"]
        )
        if raw["version"] != row.version or raw["bundle_digest"] != row.bundle_digest:
            raise ValueError("Inconsistent session row")
        if "auto" in raw:
            pin = raw["auto"]
            if (
                not isinstance(pin, dict)
                or not {
                    "mode",
                    "format",
                    "pin",
                    "source",
                    "observed",
                    "topic",
                    "source_revision",
                    "evidence_revision",
                    "guidance_revision",
                }
                <= pin.keys()
                or pin["source"] not in auto_inputs.FIXTURES
                or any(
                    type(pin[k]) is not int or pin[k] < 0
                    for k in ("source_revision", "evidence_revision", "guidance_revision")
                )
                or not isinstance(pin.get("lookup", {}), dict)
            ):
                raise ValueError("Inconsistent fixture pin")
        state = Session(
            **(
                raw
                | {
                    "base": base,
                    "memory": context_memory.restore(raw["memory"]) if "memory" in raw else None,
                    "issue_support": tuple(tuple(group) for group in raw["issue_support"])
                    if "issue_support" in raw
                    else None,
                    "seen": frozenset(raw["seen"]),
                    "open_issue": Issue(**raw["open_issue"]) if raw["open_issue"] else None,
                    "answers": tuple(
                        Answer(Issue(**item["issue"]), tuple(item["codes"]))
                        for item in raw["answers"]
                    ),
                }
            )
        )
        context_memory.validate(state, bundle)
        return state
    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
        raise Problem(503, "VEE_SESSION_INVALID") from None


def _latest(c, request_id):
    return one(
        c,
        """SELECT * FROM vee_session_versions WHERE request_id=:r
        ORDER BY version DESC LIMIT 1""",
        r=request_id,
    )


def _save(c, request_id, state, *, event=None, fingerprint=None):
    execute(
        c,
        """INSERT INTO vee_session_versions(request_id,version,bundle_digest,state,client_event_id,payload_mac)
        VALUES(:r,:v,:bundle,CAST(:state AS jsonb),:event,:fingerprint)""",
        r=request_id,
        v=state.version,
        bundle=state.bundle_digest,
        state=_encode(state),
        event=event,
        fingerprint=fingerprint,
    )


def _owner(c, actor, request_id, *, write, starting=False):
    case = owner(c, actor, request_id, write=write)
    # The case may have expired during a lock wait.
    if not case or case.expires_at <= now():
        raise Problem(404, "NOT_FOUND")
    if starting:
        require_protocol(c, request_id, v2=True)
    elif not one(c, "SELECT to_regclass('vee_session_versions') AS relation").relation:
        raise Problem(503, "VEE_SCHEMA_UPGRADE_REQUIRED")
    return case


def _advice(hit):
    return {key: getattr(hit, key) for key in ("action_ref", "action", "rule", "template", "text")}


def _question(questions, issue):
    row = question_for_issue(questions, issue)
    return {
        "issue": issue.number,
        "action_ref": issue.action_ref,
        "question_id": issue.question_id,
        "active": issue.active,
        **{
            key: row[key]
            for key in (
                "prompt",
                "reason",
                "help",
                "min_choices",
                "max_choices",
                "exclusive",
            )
        },
        "options": [
            {"code": option["code"], "label": option["label"]} for option in row["options"]
        ],
    }


def _sample_reader(c, case, state, enabled):
    # Use one rights snapshot for both the hypothetical choices and the rendered cards.
    if state.auto:
        return auto_miss.reader(c, case, state, enabled)
    return cache(partial(sample_knowledge.projection, c, case, enabled, state.sample_kb_digest))


def _sample_card_ids(sample_reader, scope, action):
    kb, revoked = sample_reader()
    return tuple(card["id"] for card in kb.select(scope, action, revoked)) if kb else ()


def _active_question_visible(issue, question, winner, scope, select_cards):
    if winner.action == "PAUSE":
        return False
    return not (issue and issue.active and question["card_gates"]) or (
        issue.action_ref == winner.action_ref
        and changes_primary_card(scope, winner.action, question, select_cards)
    )


def _current(c, case, state, bundle):
    observed = with_current_evidence(c, case, state)
    if not state.memory:
        return observed
    return context_memory.effective(observed, bundle).recheck_issue(bundle)


def _bound(c, case, actor, state, bundle, body, select_cards):
    if not state.memory:
        if getattr(body, "binding", None) is not None:
            raise Problem(409, "VEE_CONTEXT_UNAVAILABLE", current=state.version)
        return
    issue = state.open_issue
    visible = True
    if issue and issue.active:
        q = question_for_issue({r["id"]: r for r in bundle.questions}, issue)
        # Active PAUSE issues were already closed by _current. Only the three
        # card-gated targets need a second visibility check against the catalog.
        if q["card_gates"]:
            scopes = state.project(bundle)
            winner = evaluate(bundle, scopes)[0]
            scope = next(s for s in scopes if s.action_ref == winner.action_ref)
            visible = _active_question_visible(issue, q, winner, scope, select_cards)
    expected = context_memory.binding(
        case, state, technical(c, case), actor.test, active_visible=visible
    )
    if not body.binding or not hmac.compare_digest(body.binding, expected):
        raise Problem(409, "VEE_CONTEXT_CHANGED", current=state.version)
    return visible


def _view(
    c,
    case,
    bundle,
    state,
    *,
    test=False,
    accepted=None,
    defer_risk=None,
    sample_kb=False,
    published_kb=False,
    explain_enabled=False,
    sample_reader=None,
    prepared=None,
    include_pause_knowledge=False,
    opening_base=None,
):
    if opening_base is None:
        current = _current(c, case, state, bundle)
    else:
        # Only the first response in the locked transaction may reuse its
        # already validated observation. It never enters persisted answers.
        current = replace(state, base=opening_base)
        if current.memory:
            current = context_memory.effective(current, bundle).recheck_issue(bundle)
    if state.memory:
        state = current
    rule_started = perf_counter_ns()
    scopes = current.project(bundle)
    hits = evaluate(bundle, scopes)
    rule_ms = (perf_counter_ns() - rule_started) // 1_000_000
    rule_time = now()
    winner = hits[0]
    scope = next(item for item in scopes if item.action_ref == winner.action_ref)
    if sample_reader is None:
        sample_reader = _sample_reader(c, case, state, sample_kb and not published_kb)
    lookup_started = perf_counter_ns()
    knowledge = None
    # Urgent reads and all writes return local advice first. Only an explicit
    # second read may wait on the card catalog or its revocation lock.
    early_pause = winner.action == "PAUSE" and not include_pause_knowledge
    deferred = False
    proof = None
    if early_pause:
        deferred = (published_kb and state.published_kb_id is not None) or (
            sample_kb and not published_kb and state.sample_kb_digest is not None
        )
    elif current.auto:
        proof = (
            prepared
            if prepared is not None
            else auto_miss.lookup(
                current, winner, scope, sample_reader, extra=include_pause_knowledge
            )
        )
        knowledge = sample_reader.render(proof)
        if not proof and (batch := monitor.current.get()):
            batch.lookup = ("NOT_RUN", "NOT_NEEDED")
    elif state.published_kb_id is not None:
        knowledge = published_knowledge.projection(
            c, case, published_kb, state.published_kb_id, scope, winner.action
        )
    else:
        kb, revoked = sample_reader()
        cards = (
            kb.select(scope, winner.action, revoked, observation=monitor.current.get())
            if kb
            else []
        )
        if cards:
            knowledge = {
                "release": kb.release,
                "cards": [
                    {key: card[key] for key in ("id", "version", "title", "guidance")}
                    | {"references": [dict(kb.references[sid]) for sid in card["sources"]]}
                    for card in cards
                ],
            }
    lookup_ms = (perf_counter_ns() - lookup_started) // 1_000_000
    if current.auto:
        lookup_ms = sample_reader.lookup_ms if proof else None
    questions = {row["id"]: row for row in bundle.questions}
    issue = state.open_issue
    active_visible = _active_question_visible(
        issue,
        questions[issue.question_id] if issue else None,
        winner,
        scope,
        partial(_sample_card_ids, sample_reader),
    )
    question = (
        _question(questions, issue) if issue and (active_visible or not issue.active) else None
    )
    scope_order = {scope.action_ref: i for i, scope in enumerate(scopes, 1)}
    context = current.context_options(bundle, active_visible=active_visible, scopes=scopes)
    repeated = {
        operation
        for _, _, operation in context
        if operation and sum(item[2] == operation for item in context) > 1
    }
    options = [
        {
            "question_id": qid,
            "action_ref": ref,
            "operation": operation,
            "label": (
                "Kiểm tra nguồn video"
                if operation is None
                else "Cập nhật tiến độ "
                + OPERATIONS[operation]
                + (f" · Việc {scope_order[ref]}" if operation in repeated else "")
            ),
        }
        for qid, ref, operation in context
    ]
    access = next(
        (answer.codes[0] for answer in state.answers if answer.issue.question_id == "Q07"), None
    )
    technical_view = technical(c, case)
    memory = None
    if current.memory:
        memory = context_memory.details(current, bundle, scopes=scopes)
        memory["binding"] = context_memory.binding(
            case,
            current,
            technical_view,
            test,
            active_visible=active_visible if issue and issue.active else True,
        )
    value = VeeSessionView(
        context=memory,
        request_id=case.request_id,
        profile=PROFILE,
        bundle_digest=bundle.digest,
        version=state.version,
        accepted_version=accepted,
        state="FINALIZED" if state.finalized else "STOPPED" if state.stopped else "ACTIVE",
        asked_count=state.asked,
        technical=technical_view,
        knowledge=knowledge,
        knowledge_deferred=deferred,
        explanation=auto_miss.project(
            c,
            case,
            current,
            bundle,
            explain_enabled,
            proof,
            transition=accepted is not None and accepted == state.version,
        )
        if current.auto
        else explain.project(c, case, current, bundle, explain_enabled),
        decision=_advice(hits[0]),
        decisions=[_advice(hit) for hit in hits],
        question=question,
        context_options=options,
        source_hint=SOURCE_HINTS.get(access),
        answers=[
            {
                "issue": a.issue.number,
                "question_id": a.issue.question_id,
                "action_ref": a.issue.action_ref,
                "selections": a.codes,
                "edit_question": None if state.finalized else _question(questions, a.issue),
            }
            for a in state.answers
            if a.codes != ("SKIP",)
        ],
    )
    if case.expires_at <= now():
        raise Problem(404, "NOT_FOUND")
    try:
        monitor.decision(state, value, hits, scope_order, rule_ms, rule_time, active_visible)
        if not (proof and proof.reused):
            monitor.guidance(
                state,
                winner.action,
                knowledge,
                include_pause_knowledge,
                deferred,
                lookup_ms,
                scope_order[winner.action_ref],
                at=proof.checked_at if proof else None,
            )
    except Exception:  # noqa: BLE001  # Keep telemetry failures out of the owner response.
        monitor.log.warning("VEE_OBSERVATION_INVALID")
    if defer_risk and state.risk_policy == risk.POLICY:
        defer_risk(current, scopes, hits)
    elif (
        accepted is not None
        and (batch := monitor.current.get())
        and batch.transition
        and (state.version == 0 or state.risk_revision == state.version)
    ):
        monitor.note(
            "SHADOW", "DISABLED" if state.risk_policy else "NOT_PINNED", "SKIPPED", mode="DISABLED"
        )
    return value


def read(
    c,
    actor,
    request_id,
    *,
    sample_kb=False,
    published_kb=False,
    explain_enabled=False,
    include_pause_knowledge=False,
):
    case = _owner(c, actor, request_id, write=False)
    row = _latest(c, request_id)
    if row is None:
        raise Problem(404, "VEE_SESSION_NOT_FOUND")
    bundle = load_bundle()
    return _view(
        c,
        case,
        bundle,
        _decode(row, bundle),
        test=actor.test,
        include_pause_knowledge=include_pause_knowledge,
        sample_kb=sample_kb,
        published_kb=published_kb,
        explain_enabled=explain_enabled,
    )


def start(
    c,
    actor,
    request_id,
    key,
    topic,
    *,
    context_enabled=False,
    defer_risk=None,
    sample_kb=False,
    published_kb=False,
    explain_enabled=False,
):
    case = _owner(c, actor, request_id, write=True, starting=True)
    intent = Intent(c, actor, "POST", "vee/v2/start", key, [request_id, topic])
    bundle = load_bundle()
    base = initial_scopes(topic) or (Scope("ACT_UNKNOWN"),)
    row = _latest(c, request_id)
    sample_reader = None
    prepared = None
    opening_base = None
    if row is None:
        pin_risk = defer_risk is not None and case.synthetic
        pilot = (
            explain_enabled
            and auto_inputs.pilot_allowed()
            and topic == "PAYMENT"
            and explain.ready(c)
            and explain.payment_fixture(c, case)
        )
        seed = Session(
            bundle.digest,
            base,
            memory=context_memory.Memory() if context_enabled and case.synthetic else None,
            explain_profile=explain.PROFILE if pilot else None,
            risk_policy=risk.POLICY if pin_risk else None,
            risk_revision=0 if pin_risk else None,
            sample_kb_digest=sample_knowledge.new_pin(
                c, case, sample_kb and not published_kb and not pilot
            ),
            published_kb_id=published_knowledge.new_pin(c, case, published_kb),
        )
        if explain_enabled and sample_kb and not published_kb:
            seed = auto_inputs.bind(c, case, topic, seed)
        sample_reader = _sample_reader(c, case, seed, sample_kb and not published_kb)
        observed = with_current_evidence(c, case, seed)
        if observed is not seed and not seed.explain_profile and not seed.auto:
            opening_base = observed.base
        opened = observed._offer(bundle, partial(_sample_card_ids, sample_reader))
        state = replace(
            seed,
            open_issue=opened.open_issue,
            issue_support=opened.issue_support,
            asked=opened.asked,
            seen=opened.seen,
        )
        if state.auto:
            state, prepared = auto_miss.prepare(state, bundle, sample_reader)
        _save(c, request_id, state)
        if batch := monitor.current.get():
            batch.transition = True
    else:
        state = _decode(row, bundle)
        same_start = state.auto["topic"] == topic if state.auto else state.base == base
        if not same_start:
            raise Problem(409, "VEE_SESSION_ALREADY_STARTED", current=state.version)
    if not intent.old:
        intent.save("VEE_SESSION", request_id, 0, request_id)
    return _view(
        c,
        case,
        bundle,
        state,
        test=actor.test,
        accepted=0,
        opening_base=opening_base,
        prepared=prepared,
        defer_risk=defer_risk if row is None else None,
        sample_kb=sample_kb,
        published_kb=published_kb,
        explain_enabled=explain_enabled,
        sample_reader=sample_reader,
    )


def preview(c, actor, request_id, key, body, *, sample_kb=False):
    if not key or len(key) > 200:
        raise Problem(400, "INVALID_KEY")
    case = _owner(c, actor, request_id, write=False)
    row = _latest(c, request_id)
    if not row:
        raise Problem(404, "VEE_SESSION_NOT_FOUND")
    bundle = load_bundle()
    state = _decode(row, bundle)
    if not state.memory or not case.synthetic:
        raise Problem(409, "VEE_CONTEXT_UNAVAILABLE", current=state.version)
    if body.bundle_digest != state.bundle_digest:
        raise Problem(409, "VEE_BUNDLE_MISMATCH", current=state.version)
    if body.expected_version != state.version:
        raise Problem(409, "VEE_STALE_VERSION", current=state.version)
    if state.finalized:
        raise Problem(409, "VEE_FINALIZED", current=state.version)
    current = _current(c, case, state, bundle)
    select_cards = partial(_sample_card_ids, _sample_reader(c, case, state, sample_kb))
    visible = _bound(c, case, actor, current, bundle, body, select_cards)
    proposal = context_preview.propose(current, body, visible)
    if proposal.decision != "BLOCK":
        context_preview.KEYS.check(actor, request_id, key, body)
    impact = None
    if proposal.decision == "SUGGEST":
        command_body = context_preview.command(body, proposal)
        after = _apply(command_body, current, bundle, select_cards, preview=True)
        impact = context_preview.impact(current, after, bundle, proposal.issue)
    result = VeePreviewResult(
        decision=proposal.decision,
        reason=proposal.reason,
        intent=proposal.intent,
        issue=proposal.issue,
        selections=proposal.selections,
        version=current.version,
        binding=body.binding,
        impact=impact,
        spans=proposal.spans,
    )
    if case.expires_at <= now():
        raise Problem(404, "NOT_FOUND")
    return result


def command(
    c,
    actor,
    request_id,
    key,
    body,
    *,
    sample_kb=False,
    published_kb=False,
    explain_enabled=False,
    defer=None,
    defer_risk=None,
):
    case = _owner(c, actor, request_id, write=True)
    row = _latest(c, request_id)
    if row is None:
        raise Problem(404, "VEE_SESSION_NOT_FOUND")
    bundle = load_bundle()
    state = _decode(row, bundle)
    payload = body.model_dump(mode="json")
    if payload.get("binding") is None:
        payload.pop("binding", None)  # Preserve legacy idempotency fingerprints.
    if body.op == "finalize" and body.explain is None:
        # An older V2 client can replay an already recorded FINALIZE.
        payload.pop("explain")
    if "selections" in payload:
        # Preserve repeated choices for validation. Only selection order is immaterial.
        payload["selections"] = sorted(payload["selections"])
    intent = Intent(c, actor, "POST", "vee/v2/commands", key, [request_id, payload])
    fingerprint = mac(payload, actor.test)
    prior = one(
        c,
        """SELECT version,payload_mac FROM vee_session_versions
        WHERE request_id=:r AND client_event_id=:e""",
        r=request_id,
        e=body.client_event_id,
    )
    if prior:
        if not hmac.compare_digest(prior.payload_mac, fingerprint):
            raise Problem(409, "VEE_EVENT_CONFLICT", current=state.version)
        if not intent.old:
            intent.save("VEE_SESSION", request_id, prior.version, request_id)
        # An idempotent POST projects the latest owner view without another business observation.
        if batch := monitor.current.get():
            batch.revision = state.risk_revision
            monitor.note("SESSION", "RESUMED", "SKIPPED", mode="V2")
        token = monitor.current.set(None)
        try:
            return _view(
                c,
                case,
                bundle,
                state,
                test=actor.test,
                accepted=prior.version,
                sample_kb=sample_kb,
                published_kb=published_kb,
                explain_enabled=explain_enabled,
            )
        finally:
            monitor.current.reset(token)
    if intent.old:
        raise Problem(503, "VEE_SESSION_INVALID")
    if body.bundle_digest != state.bundle_digest:
        raise Problem(409, "VEE_BUNDLE_MISMATCH", current=state.version)
    if body.expected_version != state.version:
        raise Problem(409, "VEE_STALE_VERSION", current=state.version)
    current = _current(c, case, state, bundle)
    pilot = (
        body.op == "finalize"
        and body.explain is not None
        and defer is not None
        and explain.can_reserve(c, case, current, bundle, explain_enabled)
    )
    sample_reader = _sample_reader(c, case, state, sample_kb and not published_kb)
    select_cards = partial(_sample_card_ids, sample_reader)
    if body.op in {"answer", "replace", "retract"}:
        _bound(c, case, actor, current, bundle, body, select_cards)
    monitor.command(state, body)
    updated = _apply(body, current, bundle, select_cards)
    updated = context_memory.materialize(state, current, updated)
    updated = replace(updated, base=state.base)
    changed = state.risk_policy == risk.POLICY and risk.evidence_answers(
        state
    ) != risk.evidence_answers(updated)
    if changed:
        # Advance even when disabled, so an old score cannot be resurrected.
        updated = replace(updated, risk_revision=updated.version)
    prepared = None
    if updated.auto:
        if body.op in {"answer", "replace"} and technical(c, case)["attachment"] != "ATTACHED":
            raise Problem(409, "VEE_TECHNICAL_PENDING", current=state.version)
        if body.op in {"replace", "retract"} and updated.answers != state.answers:
            updated = updated._offer(bundle, partial(_sample_card_ids, sample_reader))
        updated, prepared = auto_miss.prepare(updated, bundle, sample_reader, state)
    _save(c, request_id, updated, event=body.client_event_id, fingerprint=fingerprint)
    if (
        updated.auto
        and body.op in {"answer", "replace"}
        and state.answers != updated.answers
        and updated.auto["evidence_revision"] == updated.version
        and body.selections != ["SKIP"]
    ):
        auto_miss.reserve(c, case, updated, bundle, prepared, explain_enabled, defer)
    intent.save("VEE_SESSION", request_id, updated.version, request_id)
    if pilot:
        monitor.note("EXPLAIN", "ELIGIBLE", mode="SIMULATION")
    if (
        body.op == "finalize"
        and body.explain
        and not pilot
        and state.explain_profile
        and (not explain_enabled or defer is None)
    ):
        monitor.note(
            "EXPLAIN",
            "INELIGIBLE" if explain_enabled else "DISABLED",
            "SKIPPED",
            mode="SIMULATION" if explain_enabled else "DISABLED",
        )
    if pilot and explain.reserve(
        c, case, updated, explain.evidence_issue(current, bundle), body.explain
    ):
        defer()
    return _view(
        c,
        case,
        bundle,
        updated,
        test=actor.test,
        accepted=updated.version,
        prepared=prepared,
        defer_risk=defer_risk if changed else None,
        sample_kb=sample_kb,
        published_kb=published_kb,
        explain_enabled=explain_enabled,
        sample_reader=sample_reader,
    )


def update_evidence(
    c,
    actor,
    request_id,
    source_revision,
    *,
    support=False,
    pressure=False,
    defer=None,
    defer_risk=None,
):
    """Trusted fixture producer only, never a public route or a client command.

    The local producer can add the verified support label or a same-work PRESS
    signal. It cannot synthesize a confirmation, a target rule or a callback.
    """
    case = _owner(c, actor, request_id, write=True)
    bundle = load_bundle()
    row = _latest(c, request_id)
    if row is None or type(source_revision) is not int or source_revision < 1:
        raise Problem(409, "VEE_STALE_VERSION")
    state = _decode(row, bundle)
    if not (
        state.auto
        and auto_inputs.enabled()
        and sample_knowledge.allowed(c, case, True)
        and state.auto["source"] in {"SCREEN_ONLY", "SCREEN_GAP", "SCREEN", "INSTALL_GAP"}
    ):
        raise Problem(404, "NOT_FOUND")
    if source_revision <= state.auto["source_revision"]:
        return None
    base = state.base[0]
    observation = "SUPPORT_INTRO" if support else state.auto["observed"]
    if pressure:
        base = replace(base, direct=base.direct | {"PRESS"})
    if observation == state.auto["observed"] and base == state.base[0]:
        return None
    meta = dict(state.auto, source_revision=source_revision, observed=observation)
    updated = replace(state, base=(base, *state.base[1:]), auto=meta, version=state.version + 1)
    if updated.memory:
        updated = context_memory.effective(updated, bundle).recheck_issue(bundle)
    if updated.result(bundle)[0].action == "PAUSE":
        updated = replace(updated, open_issue=None, issue_support=None)
    if state.risk_policy and base != state.base[0]:
        updated = replace(updated, risk_revision=updated.version)
    catalog = _sample_reader(c, case, updated, True)
    updated, proof = auto_miss.prepare(updated, bundle, catalog, state)
    _save(
        c,
        request_id,
        updated,
        event=uuid5(case.request_id, f"vee-evidence:{source_revision}"),
        fingerprint=mac(["EVIDENCE_UPDATE", source_revision, support, pressure], actor.test),
    )
    if batch := monitor.current.get():
        batch.transition = True
    if not updated.finalized and technical(c, case)["attachment"] == "ATTACHED":
        auto_miss.reserve(c, case, updated, bundle, proof, True, defer)
    return _view(
        c,
        case,
        bundle,
        updated,
        test=actor.test,
        accepted=updated.version,
        sample_kb=True,
        explain_enabled=True,
        sample_reader=catalog,
        prepared=proof,
        defer_risk=defer_risk if state.risk_revision != updated.risk_revision else None,
    )


def _dispatch_context(c, token, test, request_id):
    actor = bearer(c, token, test)
    case = _owner(c, actor, request_id, write=False)
    row = _latest(c, request_id)
    if row is None:
        raise Problem(404, "VEE_SESSION_NOT_FOUND")
    bundle = load_bundle()
    return case, _current(c, case, _decode(row, bundle), bundle), bundle


def dispatch_explain(db, token, test, request_id):
    try:

        def context(c):
            return _dispatch_context(c, token, test, request_id)

        with db.begin() as c:
            case, state, bundle = context(c)
            if state.auto:
                claim = auto_miss.claim(c, case, state, bundle)
            else:
                row = explain.claim(c, case, state, bundle)
        if state.auto:
            if claim:
                auto_miss.dispatch(db, context, claim)
            return
        if row is None:
            return
        data = explain_response.payload()

        async def run_fixture():
            return await asyncio.wait_for(
                explain_response.generate(data, row.scenario), timeout=explain.remaining(row)
            )

        try:
            started = perf_counter_ns()
            variants, reason = explain_response.validate(data, asyncio.run(run_fixture()))
            elapsed = (perf_counter_ns() - started) // 1_000_000
        except TimeoutError:
            variants, reason = None, "TIMEOUT"
        except (TypeError, ValueError):
            variants, reason = None, "ADAPTER_ERROR"
        with db.begin() as c:
            explain.finish(c, *_dispatch_context(c, token, test, request_id), variants, reason)
        if reason is None:
            monitor.record_background("EXPLAIN", "SIMULATION", elapsed)
    except (Problem, SQLAlchemyError):
        # A closed authorization context cannot publish. The stored attempt expires.
        return


def withdraw_explain(
    c, actor, request_id, *, sample_kb=False, published_kb=False, explain_enabled=False
):
    case = _owner(c, actor, request_id, write=True)
    row = _latest(c, request_id)
    if row is None or not explain_enabled:
        raise Problem(404, "NOT_FOUND")
    bundle = load_bundle()
    state = _decode(row, bundle)
    if state.auto:
        execute(
            c,
            """INSERT INTO vee_explain_withdrawals(request_id)
            VALUES(:r) ON CONFLICT DO NOTHING""",
            r=case.request_id,
        )
    elif state.explain_profile != explain.PROFILE or not explain.ready(c):
        raise Problem(404, "NOT_FOUND")
    explain.withdraw(c, case)
    return _view(
        c,
        case,
        bundle,
        state,
        test=actor.test,
        sample_kb=sample_kb,
        published_kb=published_kb,
        explain_enabled=explain_enabled,
    )


def _apply(body, state, bundle, select_cards, *, preview=False):
    if body.op == "reopen":
        if not state.finalized:
            raise Problem(409, "VEE_NOT_FINALIZED", current=state.version)
        return state.reopen(bundle, body.expected_version)
    if state.finalized:
        raise Problem(409, "VEE_FINALIZED", current=state.version)
    issue = state.open_issue
    active_visible = True
    if body.op in ("open_context", "answer") and issue and issue.active:
        question = next(row for row in bundle.questions if row["id"] == issue.question_id)
        scopes = state.project(bundle)
        winner = evaluate(bundle, scopes)[0]
        scope = next(item for item in scopes if item.action_ref == winner.action_ref)
        active_visible = _active_question_visible(issue, question, winner, scope, select_cards)
    if body.op == "open_context":
        choice = (body.question_id, body.action_ref, body.operation)
        try:
            return state.open_context(
                bundle,
                body.expected_version,
                choice,
                active_visible=active_visible,
            )
        except ValueError:
            raise Problem(409, "VEE_CONTEXT_UNAVAILABLE", current=state.version) from None
    if body.op == "replace":
        try:
            if state.memory and not any(
                a.issue.number == body.issue and a.codes != ("SKIP",) for a in state.answers
            ):
                raise Problem(409, "VEE_ANSWER_NOT_ACTIVE", current=state.version)
            return state.edit_answer(
                bundle,
                body.expected_version,
                body.issue,
                body.selections,
                event=body.client_event_id,
            )
        except ValueError:
            raise Problem(422, "VEE_INVALID_SELECTION") from None
    if body.op == "answer":
        if not issue or issue.number != body.issue or not active_visible:
            raise Problem(409, "VEE_ISSUE_CLOSED", current=state.version)
        try:
            return state.answer(
                bundle,
                body.expected_version,
                body.issue,
                body.selections,
                select_cards=select_cards,
                event=body.client_event_id,
                offer=not preview,
            )
        except ValueError:
            raise Problem(422, "VEE_INVALID_SELECTION") from None
    if body.op == "retract":
        try:
            return state.retract(
                bundle, body.expected_version, body.issue, event=body.client_event_id
            )
        except ValueError:
            raise Problem(409, "VEE_ANSWER_NOT_ACTIVE", current=state.version) from None
    if body.op == "stop":
        return state.stop(bundle, body.expected_version)
    return state.finalize(bundle, body.expected_version)
