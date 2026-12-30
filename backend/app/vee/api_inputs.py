"""Translate current, owner-scoped backend records into the Vee session view."""

from dataclasses import replace

from ..content_events.fixtures import EXAMPLES, scenario
from ..evidence.timeline import segments_for
from ..inference.records import recorded
from ..storage.db import one
from ..storage.transactions import Problem
from . import explain
from .engine import Scope
from .ml0 import Segment, extract
from .observations import project

TOPICS = {
    "AUTH": "AUTH_UNCLEAR",
    "PAYMENT": "PAYMENT_GAP",
    "INSTALL": "DEVICE_GAP",
    "SCREEN": "SUPPORT_UNVERIFIED ACCESS_GAP",
}


def initial_scopes(topic):
    if topic is None:
        return ()
    flags = frozenset(("PERSONAL " + TOPICS[topic]).split())
    return (Scope("ACT_CONTEXT", flags=flags),)


def with_current_evidence(c, case, session):
    if session.auto is not None:
        return session  # Server fixture already bound to the pinned input revision.
    if session.explain_profile == explain.PROFILE and explain.payment_fixture(c, case):
        # A checked label from the exact local clip. It never runs ASR/OCR.
        return replace(
            session,
            base=(
                Scope(
                    "ACT_CONTEXT",
                    direct=frozenset({"PAY"}),
                    flags=frozenset({"PERSONAL", "CHECK_GAP"}),
                ),
            ),
        )
    # This project currently exposes only a tightly bounded canonical illustrative
    # OTP segment with validated provenance here. Legacy events lack ENG03_44 scope.
    if not case.synthetic or scenario(case.source_sha256) != "03":
        return session
    for segment in segments_for(c, case.request_id):
        if (segment.source, segment.label) == EXAMPLES["03"]:
            observed = Segment(
                str(segment.evidence_id),
                segment.label,
                segment.source,
                segment.start_ms,
                segment.end_ms,
                approved=True,
            )
            evidence = project(extract([observed], duration_ms=segment.duration_ms))
            if len(evidence) != 1 or evidence[0].direct != {"AUTH"}:
                return session
            scopes = tuple(scope for scope in session.base if scope.action_ref != "ACT_UNKNOWN")
            return replace(
                session,
                base=scopes
                + (
                    replace(
                        evidence[0], action_ref="ACT_OBSERVED", origin_ref=str(segment.evidence_id)
                    ),
                ),
            )
    return session


def technical(c, case):
    row = one(
        c,
        """SELECT k.bundle_id,k.environment,b.model_version,b.transform_version,p.*
        FROM ku_pins k JOIN model_bundles b USING(bundle_id)
        LEFT JOIN p1_assessments p USING(request_id) WHERE k.request_id=:r""",
        r=case.request_id,
    )
    if not row:
        raise Problem(503, "VEE_INPUT_UNAVAILABLE")
    payload = {
        "job_state": case.state,
        "simulated": case.synthetic,
        "bundle_id": row.bundle_id,
        "committed_at": None,
        "detail": None,
        "result": None,
        "reason": case.reason_code,
    }
    if case.state in {"QUEUED", "RUNNING"}:
        return dict(payload, attachment="PENDING")
    if case.state != "COMPLETED" or row.committed_at is None:
        return dict(payload, attachment="UNAVAILABLE", reason=case.reason_code or "P1_UNAVAILABLE")

    snapshot = recorded(c, case.request_id)
    if snapshot is None and row.environment in {"research", "inference-test"}:
        raise Problem(503, "INFERENCE_RESULT_NOT_RECORDED")
    result = (
        snapshot
        if snapshot is not None
        else {
            "mode": row.mode,
            "status": row.status,
            "p1": row.score,
            "strategy": row.strategy,
            "model_version": row.model_version,
            "preprocess_version": row.transform_version,
            "calibration_version": row.calibration_version,
            "reason": row.reason,
        }
    )
    return dict(
        payload,
        attachment="ATTACHED",
        committed_at=row.committed_at,
        detail="SNAPSHOT" if snapshot is not None else "LEGACY",
        result=result,
        reason=row.reason,
    )
