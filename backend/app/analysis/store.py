"""Transactional admission and pinning for the fixture environment."""

import json
from datetime import timedelta
from uuid import uuid4

from ..access.scope import owner
from ..storage import retention
from ..storage.db import execute, one
from ..storage.transactions import Intent, Problem, emit, lock, mac, now


def accept(
    c,
    a,
    key,
    sha,
    *,
    client_ref=None,
    explain=False,
    verify_bundle=None,
    at=None,
    capacity=16,
    retry_after_s=60,
    received_at=None,
    retention_terms=None,
):
    at = at or now()
    if a.realm != "USER" or "user" not in a.roles:
        raise Problem(403, "USER_REQUIRED")
    intent = Intent(
        c,
        a,
        "POST",
        "analyze",
        key,
        [sha.hex(), client_ref]
        + ([True] if explain else [])
        + (
            [
                {
                    "retention_policy": retention_terms["policy_version"],
                    "retention_notice": retention_terms["notice_version"],
                }
            ]
            if retention_terms
            else []
        ),
    )
    if one(
        c,
        "SELECT 1 FROM erased_intents WHERE actor_key_mac=:actor AND key_digest=:key AND expires_at>:at",
        actor=mac(a.id, a.test),
        key=intent.args["k"],
        at=at,
    ):
        raise Problem(404, "NOT_FOUND")
    if intent.old:
        r = owner(c, a, intent.old.result_id, at=at).request_id
        from ..monitoring.telemetry import case_event, optional

        optional(c, lambda: case_event(c, r, "DUPLICATE"))
        return r
    # Dependency checks precede capacity checks, but retries return the original intent.
    if verify_bundle:
        verify_bundle(c, None)
    lock(c, "admission:fixture")
    if (
        execute(
            c, "SELECT count(*) FROM analysis_requests WHERE state='QUEUED' AND deleted_at IS NULL"
        ).scalar_one()
        >= capacity
    ):
        raise Problem(429, "QUEUE_FULL", retry_after_s=retry_after_s)
    retention_policy = retention.policy(c)
    if (
        retention_terms
        and retention_terms["policy_version"]
        != retention.describe(retention_policy)["policy_version"]
    ):
        raise Problem(409, "RETENTION_POLICY_CHANGED")
    pin = one(
        c,
        """SELECT b.bundle_id,k.release_id,k.question_bank_version,k.index_version,p.case_ttl
    FROM model_pointers m JOIN model_bundles b USING(bundle_id)
    CROSS JOIN retention_policies p LEFT JOIN ku_current_release u ON u.environment='fixture' AND u.locale='vi'
    LEFT JOIN ku_releases k ON k.release_id=u.release_id
    WHERE m.environment='fixture' AND b.synthetic AND p.retention_policy_id=:policy AND p.synthetic_only""",
        policy=retention_policy.retention_policy_id,
    )
    if not pin:
        raise Problem(503, "MISSING_BUNDLE")
    from ..knowledge_releases.service import head

    manual = head(c, a.org)
    if manual:
        pin = dict(pin) | dict(manual)
    if verify_bundle:
        verify_bundle(c, pin["bundle_id"])
    r = uuid4()
    execute(
        c,
        """INSERT INTO analysis_requests(request_id,org_id,owner_id,idempotency_key,digest,source_sha256,
    created_at,deadline,expires_at,synthetic,retention_policy_id,retention_snapshot)
    VALUES(:r,:org,:uid,:key,:digest,:sha,:at,:deadline,:expiry,true,:policy,CAST(:snapshot AS jsonb))""",
        r=r,
        org=a.org,
        uid=a.id,
        key=intent.args["k"],
        digest=intent.digest,
        sha=sha,
        at=at,
        deadline=at + timedelta(minutes=10),
        expiry=at + pin["case_ttl"],
        policy=retention_policy.retention_policy_id,
        snapshot=json.dumps(retention.snapshot(retention_policy, at, at + pin["case_ttl"])),
    )
    execute(
        c,
        """INSERT INTO ku_pins VALUES(:r,:bundle,'policy-4.4',:release,:bank,:idx,'vi','fixture','fallback-1')""",
        r=r,
        bundle=pin["bundle_id"],
        release=pin["release_id"],
        bank=pin["question_bank_version"] or "default-v1",
        idx=pin["index_version"],
    )
    execute(c, "insert into job_leases(request_id,available_at) values(:r,:at)", r=r, at=at)
    intent.save("Accepted", r, r=r)
    emit(c, r, "QUEUED", received_at=received_at)
    return r
