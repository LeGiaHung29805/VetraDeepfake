"""Organization-scoped editorial commands; published content stays immutable."""

import re
from uuid import UUID, uuid4, uuid5

from fastapi.encoders import jsonable_encoder
from psycopg.types.json import Jsonb

from ..access.scope import staff
from ..decision_policy.rules import decide
from ..knowledge_releases import service as manual
from ..knowledge_releases.models import ManualManifest
from ..knowledge_sources.catalog import adapter, redact
from ..storage.db import execute, one, rows
from ..storage.transactions import Intent, Problem, lock, now
from ..verification.vocabulary import CODES, QUESTIONS
from .models import WorkflowDraft

REASONS = {
    "PRIVACY_CHECKED",
    "TESTS_PASSED",
    "CONTENT_REJECTED",
    "NEEDS_CHANGES",
    "SOURCE_WITHDRAWN",
    "INCORRECT_CONTENT",
    "EXPIRED",
}


def locks(c, a):
    lock(c, manual.key(a.org, "manual-install"))
    lock(c, manual.key(a.org, "manual-head"))


def event(c, a, kind, result, aggregate=None, version=None):
    result = jsonable_encoder(result)
    eid = UUID(result["event_id"]) if result.get("event_id") else uuid4()
    aggregate = aggregate or eid
    execute(
        c,
        "INSERT INTO knowledge_workflow_events(event_id,org_id,aggregate_id,actor_id,kind,version,result) VALUES(:e,:o,:r,:a,:k,:v,:result)",
        e=eid,
        o=a.org,
        r=aggregate,
        a=a.id,
        k=kind,
        v=version,
        result=Jsonb(result),
    )
    return eid, result


def command(c, a, role, path, key, body, operation, method="POST"):
    staff(c, a, role)
    intent = Intent(c, a, method, path, key, body)
    if intent.old:
        saved = one(
            c,
            "SELECT result FROM knowledge_workflow_events WHERE event_id=:e AND org_id=:o",
            e=intent.old.result_id,
            o=a.org,
        )
        if not saved:
            raise Problem(404, "NOT_FOUND")
        return saved.result
    locks(c, a)
    result = operation()
    reference = (
        body.get("card_id")
        or body.get("event_id")
        or result.get("card_id")
        or result.get("job_id")
        or result.get("release_id")
    )
    aggregate = (
        UUID(str(reference)) if reference else uuid5(a.org, str(body.get("source_id") or path))
    )
    eid, result = event(c, a, path, result, aggregate=aggregate, version=result.get("version"))
    intent.save("KNOWLEDGE", eid, result.get("version"))
    return result


def source(c, a, sid, *, live=False):
    s = one(
        c,
        """SELECT s.*,r.public_id,r.feed_id,r.org_id FROM knowledge_source_registry r
        JOIN ku_sources s USING(source_id) WHERE r.org_id=:o AND r.public_id=:id""",
        o=a.org,
        id=sid,
    )
    if not s:
        raise Problem(404, "NOT_FOUND")
    if live and (
        s.status != "APPROVED"
        or not s.rights_ref.strip()
        or s.expires_at <= now()
        or one(
            c,
            "SELECT 1 FROM ku_revocations WHERE target_kind='SOURCE' AND target_id=:id AND effective_at<=clock_timestamp() LIMIT 1",
            id=s.source_id,
        )
    ):
        raise Problem(409, "SOURCE_UNAVAILABLE")
    return s


def source_view(s):
    return {
        "source_id": s.public_id,
        "rights_ref": s.rights_ref,
        "scope": "INTERNAL" if s.rights_scope == "INTERNAL" else "APPROVED_REFERENCE",
        "provider_allowed": s.provider_allowed,
        "expires_at": s.expires_at,
        "feed_id": s.feed_id,
        "version": s.version,
        "enabled": s.status == "APPROVED",
    }


def register(c, a, b):
    feed = adapter(b.feed_id or "fixture-guidance-v1")
    if b.expires_at <= now() or b.rights_ref.upper() in (
        "NONE",
        "PENDING",
        "UNVERIFIED",
        "MISSING",
    ):
        raise Problem(422, "INVALID_RIGHTS")
    sid = manual.key(a.org, b.source_id)
    if one(c, "SELECT 1 FROM ku_sources WHERE source_id=:s", s=sid):
        raise Problem(409, "SOURCE_EXISTS")
    execute(
        c,
        "INSERT INTO ku_sources(source_id,host,owner,rights_ref,rights_scope,provider_allowed,expires_at,status) VALUES(:s,:h,:a,:r,:scope,:p,:exp,'APPROVED')",
        s=sid,
        h=feed.host,
        a=a.id,
        r=b.rights_ref,
        scope="INTERNAL" if b.scope == "INTERNAL" else "REDISTRIBUTE",
        p=b.provider_allowed,
        exp=b.expires_at,
    )
    execute(
        c,
        "INSERT INTO knowledge_source_registry(source_id,org_id,public_id,feed_id) VALUES(:s,:o,:id,:f)",
        s=sid,
        o=a.org,
        id=b.source_id,
        f=b.feed_id or "fixture-guidance-v1",
    )
    execute(c, "INSERT INTO ku_cursors(source_id) VALUES(:s)", s=sid)
    return {"event_id": str(uuid4()), "status": "REGISTERED", "version": 0}


def edit_source(c, a, sid, b):
    s = source(c, a, sid)
    if s.version != b.expected_version:
        raise Problem(409, "VERSION_CONFLICT")
    if b.expires_at <= now() or b.rights_ref.upper() in (
        "NONE",
        "PENDING",
        "UNVERIFIED",
        "MISSING",
    ):
        raise Problem(422, "INVALID_RIGHTS")
    execute(
        c,
        "UPDATE ku_sources SET rights_ref=:r,rights_scope=:scope,expires_at=:e,status=:s,version=version+1 WHERE source_id=:id",
        r=b.rights_ref,
        scope="INTERNAL" if b.scope == "INTERNAL" else "REDISTRIBUTE",
        e=b.expires_at,
        s="APPROVED" if b.enabled else "SUSPENDED",
        id=s.source_id,
    )
    return {"event_id": str(uuid4()), "status": "UPDATED", "version": s.version + 1}


def enqueue(c, a, b):
    s = source(c, a, b.source_id, live=True)
    cursor = one(
        c, "SELECT checkpoint FROM ku_cursors WHERE source_id=:s", s=s.source_id
    ).checkpoint
    if b.cursor is not None and b.cursor != cursor:
        raise Problem(409, "CURSOR_CONFLICT")
    if (
        one(
            c,
            "SELECT count(*) n FROM knowledge_scan_jobs WHERE org_id=:o AND state IN ('QUEUED','RUNNING')",
            o=a.org,
        ).n
        >= 32
    ):
        raise Problem(429, "QUEUE_FULL")
    jid = execute(
        c,
        "INSERT INTO knowledge_scan_jobs(org_id,source_id,actor_id,state,cursor,source_version) VALUES(:o,:s,:a,'QUEUED',:cursor,:v) RETURNING job_id",
        o=a.org,
        s=s.source_id,
        a=a.id,
        cursor=cursor,
        v=s.version,
    ).scalar_one()
    return {"job_id": str(jid), "state": "QUEUED", "received": 0, "duplicate": 0, "quarantined": 0}


def scan_view(c, a, jid):
    r = one(
        c,
        "SELECT * FROM knowledge_scan_jobs WHERE org_id=:o AND job_id=:j AND expires_at>clock_timestamp()",
        o=a.org,
        j=jid,
    )
    if not r:
        raise Problem(404, "NOT_FOUND")
    return {k: r[k] for k in ("job_id", "state", "received", "duplicate", "quarantined")}


def codes(value):
    if value == "NONE":
        return []
    parts = re.split(r"[,;\s]+", value.strip())
    if not parts or any(p not in CODES for p in parts) or len(parts) != len(set(parts)):
        raise Problem(422, "STRUCTURED_CODES_REQUIRED")
    return parts


def validate_draft(b):
    if (
        b.topic not in CODES
        or not set(b.required_facts) <= CODES
        or not set(b.excluded_facts) <= CODES
        or not set(b.aliases) <= CODES
    ):
        raise Problem(422, "UNKNOWN_CODE")
    if len(set(b.required_facts)) != len(b.required_facts) or set(b.required_facts) & set(
        b.excluded_facts
    ):
        raise Problem(422, "INVALID_APPLICABILITY")
    if b.alias_fact and b.alias_fact not in CODES:
        raise Problem(422, "UNKNOWN_CODE")
    if b.question_fact and b.question_fact not in QUESTIONS:
        raise Problem(422, "UNKNOWN_QUESTION")
    for value in (b.title, b.redacted_text, b.question or ""):
        if redact(value) != value:
            raise Problem(422, "REDACTION_REQUIRED")
    codes(b.negative_case)
    if b.positive_case:
        codes(b.positive_case)


def card(c, a, cid):
    row = one(
        c,
        """SELECT w.*,p.version,p.editor_id,p.reviewer_id,p.review_state FROM knowledge_workflow_cards w
        JOIN ku_proposals p ON p.proposal_id=w.card_id WHERE w.org_id=:o AND w.card_id=:id""",
        o=a.org,
        id=cid,
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    return row


def card_view(row):
    draft = row.draft
    result = {
        "card_id": str(row.card_id),
        "version": row.version,
        "state": row.review_state,
        "topic": draft["topic"],
        "source_id": draft["source_id"],
        "expires_at": draft["expires_at"],
    }
    code = draft.get("question_fact")
    if code:
        result["question_id"] = "q-" + code.lower()
    return result


def create_card(c, a, value):
    b = WorkflowDraft.model_validate(value)
    validate_draft(b)
    s = source(c, a, b.source_id, live=True)
    d = one(
        c,
        "SELECT * FROM ku_documents WHERE document_id=:id AND source_id=:s",
        id=b.document_id,
        s=s.source_id,
    )
    if not d or d.revision_hash.hex() != b.revision_hash:
        raise Problem(422, "DOCUMENT_MISMATCH")
    if b.expires_at <= now() or b.expires_at > s.expires_at:
        raise Problem(422, "INVALID_EXPIRY")
    old = one(
        c,
        "SELECT card_id FROM knowledge_workflow_cards WHERE org_id=:o AND document_id=:d",
        o=a.org,
        d=d.document_id,
    )
    if old:
        raise Problem(409, "USE_EDIT_EXISTING_CARD")
    cid = execute(
        c,
        "INSERT INTO ku_proposals(document_id,version,editor_id,applicability,contraindications,evidence_refs,review_state) VALUES(:d,0,:e,:yes,:no,:refs,'PENDING_PRIVACY') RETURNING proposal_id",
        d=d.document_id,
        e=a.id,
        yes=Jsonb(b.required_facts),
        no=Jsonb(b.excluded_facts),
        refs=Jsonb([str(d.document_id)]),
    ).scalar_one()
    execute(
        c,
        "INSERT INTO knowledge_workflow_cards(card_id,org_id,source_id,document_id,draft) VALUES(:id,:o,:s,:d,:body)",
        id=cid,
        o=a.org,
        s=s.source_id,
        d=d.document_id,
        body=Jsonb(b.model_dump(mode="json")),
    )
    return card_view(card(c, a, cid))


def edit_card(c, a, cid, b):
    old = card(c, a, cid)
    if old.version != b.expected_version:
        raise Problem(409, "VERSION_CONFLICT")
    if old.review_state == "REVOKED":
        raise Problem(409, "CARD_REVOKED")
    validate_draft(b.draft)
    if (
        str(b.draft.document_id) != str(old.document_id)
        or b.draft.source_id != old.draft["source_id"]
    ):
        raise Problem(422, "IMMUTABLE_PROVENANCE")
    s = source(c, a, b.draft.source_id, live=True)
    if b.draft.expires_at <= now() or b.draft.expires_at > s.expires_at:
        raise Problem(422, "INVALID_EXPIRY")
    execute(
        c,
        "UPDATE ku_proposals SET version=version+1,editor_id=:e,reviewer_id=NULL,review_state='PENDING_PRIVACY',applicability=:yes,contraindications=:no WHERE proposal_id=:id",
        id=cid,
        e=a.id,
        yes=Jsonb(b.draft.required_facts),
        no=Jsonb(b.draft.excluded_facts),
    )
    execute(
        c,
        "UPDATE knowledge_workflow_cards SET draft=:body,privacy_reviewer_id=NULL,test_ref=NULL,tested_version=NULL WHERE card_id=:id",
        id=cid,
        body=Jsonb(b.draft.model_dump(mode="json")),
    )
    return card_view(card(c, a, cid))


def check(c, a, b):
    row = card(c, a, b.card_id)
    if (
        row.version != b.expected_version
        or row.review_state != "DRAFT"
        or not row.privacy_reviewer_id
    ):
        raise Problem(409, "NOT_READY_FOR_TEST")
    source(c, a, row.draft["source_id"], live=True)
    d = WorkflowDraft.model_validate(row.draft)
    pos, neg = codes(b.positive_case), codes(b.negative_case)
    matches = lambda v: set(d.required_facts) <= set(v) and not set(d.excluded_facts) & set(v)
    positive, negative = matches(pos), not matches(neg)
    draft = row.draft | {"positive_case": b.positive_case, "negative_case": b.negative_case}
    ref = execute(
        c,
        "INSERT INTO proposal_tests(proposal_id,version,input_hash,positive,negative,passed) VALUES(:id,:v,:h,:p,:n,:ok) RETURNING test_ref",
        id=row.card_id,
        v=row.version,
        h=manual.digest(draft),
        p=positive,
        n=negative,
        ok=positive and negative,
    ).scalar_one()
    execute(
        c,
        "UPDATE knowledge_workflow_cards SET draft=:draft,test_ref=:ref,tested_version=:v WHERE card_id=:id",
        id=row.card_id,
        draft=Jsonb(draft),
        ref=ref,
        v=row.version,
    )
    return {
        "card_id": str(row.card_id),
        "version": row.version,
        "passed": positive and negative,
        "checks": [
            "POSITIVE_PASS" if positive else "POSITIVE_FAIL",
            "EXCLUSION_PASS" if negative else "EXCLUSION_FAIL",
        ],
        "test_ref": str(ref),
    }


def review(c, a, b):
    row = card(c, a, b.card_id)
    if row.version != b.expected_version:
        raise Problem(409, "VERSION_CONFLICT")
    if row.editor_id == a.id:
        raise Problem(403, "INDEPENDENT_REVIEWER_REQUIRED")
    if b.reason not in REASONS:
        raise Problem(422, "REASON_CODE_REQUIRED")
    source(c, a, row.draft["source_id"], live=True)
    if b.decision == "PRIVACY_PASS":
        if row.review_state != "PENDING_PRIVACY":
            raise Problem(409, "INVALID_TRANSITION")
        execute(
            c,
            "UPDATE ku_documents SET privacy_state='APPROVED' WHERE document_id=:d",
            d=row.document_id,
        )
        execute(
            c,
            "UPDATE knowledge_workflow_cards SET privacy_reviewer_id=:a WHERE card_id=:id",
            a=a.id,
            id=row.card_id,
        )
        state = "DRAFT"
    elif b.decision == "APPROVE":
        if row.review_state != "DRAFT" or not b.test_ref or b.test_ref != row.test_ref:
            raise Problem(409, "VALID_TEST_REQUIRED")
        report = one(
            c,
            "SELECT * FROM proposal_tests WHERE test_ref=:t AND proposal_id=:id",
            t=b.test_ref,
            id=row.card_id,
        )
        if (
            not report
            or not report.passed
            or report.version != row.tested_version
            or report.input_hash != manual.digest(row.draft)
        ):
            raise Problem(409, "STALE_TEST")
        state = "APPROVED"
    elif b.decision == "REJECT":
        if row.review_state in ("PUBLISHED", "REVOKED"):
            raise Problem(409, "INVALID_TRANSITION")
        state = "REJECTED"
    else:
        if row.review_state not in ("APPROVED", "REJECTED", "DRAFT"):
            raise Problem(409, "INVALID_TRANSITION")
        execute(
            c,
            "UPDATE knowledge_workflow_cards SET test_ref=NULL,tested_version=NULL WHERE card_id=:id",
            id=row.card_id,
        )
        state = "DRAFT" if row.privacy_reviewer_id else "PENDING_PRIVACY"
    execute(
        c,
        "UPDATE ku_proposals SET review_state=:s,version=version+1,reviewer_id=:a WHERE proposal_id=:id",
        s=state,
        a=a.id,
        id=row.card_id,
    )
    return card_view(card(c, a, row.card_id))


def parse_current(value):
    try:
        return None if value == "NONE" else UUID(value)
    except ValueError:
        raise Problem(422, "INVALID_CURRENT") from None


def current(c, a):
    row = one(
        c,
        "SELECT * FROM manual_release_heads WHERE org_id=:o AND environment='fixture' AND locale='vi'",
        o=a.org,
    )
    return (row.release_id, row.version) if row else (None, -1)


def approved(c, a, cid):
    row = card(c, a, cid)
    if (
        row.review_state not in ("APPROVED", "PUBLISHED")
        or not row.privacy_reviewer_id
        or not row.reviewer_id
        or row.reviewer_id == row.editor_id
    ):
        raise Problem(409, "CARD_NOT_APPROVED")
    s = source(c, a, row.draft["source_id"], live=True)
    if WorkflowDraft.model_validate(row.draft).expires_at <= now():
        raise Problem(409, "CARD_EXPIRED")
    for actor, role in ((row.editor_id, "editor"), (row.reviewer_id, "reviewer")):
        if not one(
            c,
            "SELECT 1 FROM principals p JOIN role_grants g USING(principal_id,org_id) WHERE p.principal_id=:a AND p.org_id=:o AND p.realm='STAFF' AND p.status='ACTIVE' AND g.role=:r AND g.revoked_at IS NULL AND g.valid_from<=now()",
            a=actor,
            o=a.org,
            r=role,
        ):
            raise Problem(409, "APPROVAL_REVOKED")
    report = one(
        c,
        "SELECT * FROM proposal_tests WHERE test_ref=:r AND proposal_id=:id",
        r=row.test_ref,
        id=row.card_id,
    )
    if (
        not report
        or not report.passed
        or report.version != row.tested_version
        or report.input_hash != manual.digest(row.draft)
    ):
        raise Problem(409, "STALE_TEST")
    doc = one(
        c,
        "SELECT * FROM ku_documents WHERE document_id=:d AND source_id=:s",
        d=row.document_id,
        s=s.source_id,
    )
    if (
        not doc
        or doc.privacy_state != "APPROVED"
        or doc.revision_hash.hex() != row.draft["revision_hash"]
    ):
        raise Problem(409, "SOURCE_UNAVAILABLE")
    return row, s, doc


def capture(c, a, b):
    expected = parse_current(b.expected_current)
    head, version = current(c, a)
    if expected != head:
        raise Problem(409, "HEAD_CONFLICT")
    if len(set(b.card_ids)) != len(b.card_ids):
        raise Problem(422, "DUPLICATE_CARD")
    selected = [approved(c, a, cid) for cid in sorted(b.card_ids, key=str)]
    return selected, expected, version


def prepare(selected, expected, version):
    refs = []
    sources = {}
    cards = []
    questions = {
        code: {
            "code": code,
            "prompt": prompt,
            "source_id": selected[0][1].public_id,
            "card_id": None,
        }
        for code, prompt in QUESTIONS.items()
    }
    for row, s, doc in selected:
        d = WorkflowDraft.model_validate(row.draft)
        source_value = {
            "id": s.public_id,
            "host": s.host,
            "rights_ref": s.rights_ref,
            "rights_scope": s.rights_scope,
            "expires_at": s.expires_at.isoformat(),
            "excerpt": doc.redacted_body,
            "documents": [],
        }
        sources.setdefault(s.public_id, source_value)["documents"].append(
            {"document_id": str(doc.document_id), "excerpt": doc.redacted_body}
        )
        cid = str(row.card_id)
        card_version = row.published_version if row.review_state == "PUBLISHED" else row.version
        aliases = sorted(set(d.aliases + ([d.alias_fact] if d.alias_fact else [])))
        cards.append(
            {
                "id": cid,
                "version": card_version,
                "source_id": s.public_id,
                "reason_code": d.topic,
                "action": decide([], dict.fromkeys(d.required_facts, "YES"))[0],
                "text": d.redacted_text,
                "required_codes": d.required_facts,
                "excluded_codes": d.excluded_facts,
                "aliases": aliases,
                "positive_codes": codes(d.positive_case or "NONE"),
                "negative_codes": codes(d.negative_case),
                "document_id": str(doc.document_id),
            }
        )
        if d.question_fact:
            previous = questions[d.question_fact]
            if previous["card_id"] and previous["prompt"] != (
                d.question or QUESTIONS[d.question_fact]
            ):
                raise Problem(409, "QUESTION_CONFLICT")
            if not previous["card_id"]:
                questions[d.question_fact] = {
                    "code": d.question_fact,
                    "prompt": d.question or QUESTIONS[d.question_fact],
                    "source_id": s.public_id,
                    "card_id": cid,
                }
        refs.append(
            {
                "card_id": cid,
                "version": row.version,
                "hash": manual.digest(row.draft).hex(),
                "test_ref": str(row.test_ref),
                "source_version": s.version,
                "document_id": str(doc.document_id),
            }
        )
    manifest = ManualManifest.model_validate(
        {
            "format_version": "workflow-v1",
            "label": "Bộ hướng dẫn " + now().strftime("%Y%m%d-%H%M%S"),
            "environment": "fixture",
            "locale": "vi",
            "editor_id": str(selected[0][0].editor_id),
            "reviewer_id": str(selected[0][0].reviewer_id),
            "expires_at": min(
                [WorkflowDraft.model_validate(x[0].draft).expires_at for x in selected]
                + [x[1].expires_at for x in selected]
            ),
            "sources": list(sources.values()),
            "cards": cards,
            "questions": list(questions.values()),
        }
    )
    manifest = manual.manifest_payload(manifest)
    if len(manual.canonical(manifest)) > 250000:
        raise Problem(422, "MANIFEST_SIZE")
    return {"manifest": manifest, "refs": refs, "expected": expected, "version": version}


def save_build(c, a, prepared):
    m = prepared["manifest"]
    mh = manual.digest(m)
    qh = manual.digest(m["questions"])
    ih = manual.digest([(x["id"], x["aliases"]) for x in m["cards"]])
    build = (
        execute(
            c,
            "INSERT INTO knowledge_release_builds(org_id,publisher_id,expected_current,head_version,card_refs,manifest,manifest_hash,question_hash,index_hash) VALUES(:o,:a,:e,:v,:refs,:m,:mh,:qh,:ih) RETURNING build_id,expires_at",
            o=a.org,
            a=a.id,
            e=prepared["expected"],
            v=prepared["version"],
            refs=Jsonb(prepared["refs"]),
            m=Jsonb(m),
            mh=mh,
            qh=qh,
            ih=ih,
        )
        .mappings()
        .one()
    )
    return {
        "test_ref": str(build.build_id),
        "expected_current": str(prepared["expected"]) if prepared["expected"] else "NONE",
        "card_ids": [r["card_id"] for r in prepared["refs"]],
        "manifest_hash": mh.hex(),
        "question_bank_hash": qh.hex(),
        "index_hash": ih.hex(),
        "expires_at": build.expires_at,
    }


def release_view(c, a, rid):
    row = one(
        c,
        "SELECT r.* FROM ku_releases r JOIN manual_release_manifests m USING(release_id) WHERE m.org_id=:o AND r.release_id=:r",
        o=a.org,
        r=rid,
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    return release_data(row)


def release_data(row):
    return {
        "release_id": str(row.release_id),
        "manifest_hash": row.manifest_hash.hex(),
        "question_bank_version": row.question_bank_version,
        "index_version": row.index_version,
        "published_at": row.published_at,
    }


def publish(c, a, b):
    built = one(
        c,
        "SELECT * FROM knowledge_release_builds WHERE build_id=:id AND org_id=:o AND publisher_id=:a AND expires_at>clock_timestamp()",
        id=b.test_ref,
        o=a.org,
        a=a.id,
    )
    if not built:
        raise Problem(409, "BUILD_EXPIRED")
    head, version = current(c, a)
    if (head, version) != (built.expected_current, built.head_version) or parse_current(
        b.expected_current
    ) != head:
        raise Problem(409, "HEAD_CONFLICT")
    if sorted(map(str, b.card_ids)) != sorted(r["card_id"] for r in built.card_refs) or (
        b.manifest_hash,
        b.question_bank_hash,
        b.index_hash,
    ) != (built.manifest_hash.hex(), built.question_hash.hex(), built.index_hash.hex()):
        raise Problem(409, "BUILD_MISMATCH")
    selected = []
    for ref in built.card_refs:
        row, s, doc = approved(c, a, UUID(ref["card_id"]))
        if (
            row.version != ref["version"]
            or manual.digest(row.draft).hex() != ref["hash"]
            or str(row.test_ref) != ref["test_ref"]
            or s.version != ref["source_version"]
        ):
            raise Problem(409, "BUILD_STALE")
        selected.append((row, s, doc))
    manifest = manual.manifest_payload(ManualManifest.model_validate(built.manifest))
    if (
        manual.digest(manifest) != built.manifest_hash
        or manual.digest(manifest["questions"]) != built.question_hash
        or manual.digest([(x["id"], x["aliases"]) for x in manifest["cards"]]) != built.index_hash
    ):
        raise Problem(409, "BUILD_MISMATCH")
    # Lock source rights after the pure build and validate them again before swap.
    rows(
        c,
        "SELECT source_id FROM ku_sources WHERE source_id=ANY(:ids) ORDER BY source_id FOR SHARE",
        ids=sorted({s.source_id for _, s, _ in selected}),
    )
    for ref in built.card_refs:
        approved(c, a, UUID(ref["card_id"]))
    existing = one(
        c,
        "SELECT r.release_id FROM ku_releases r JOIN manual_release_manifests m USING(release_id) WHERE r.manifest_hash=:h AND m.org_id=:o",
        h=built.manifest_hash,
        o=a.org,
    )
    if existing:
        manual.activate(c, a, existing.release_id, head)
        return release_view(c, a, existing.release_id)
    rid = uuid4()
    bank = "workflow-v1:" + built.manifest_hash.hex()
    execute(
        c,
        "INSERT INTO ku_releases(release_id,parent_id,manifest_hash,kb_hash,questions_hash,index_hash,question_bank_version,index_version) VALUES(:r,:parent,:h,:kb,:qh,:ih,:b,:b)",
        r=rid,
        parent=head,
        h=built.manifest_hash,
        kb=manual.digest(manifest["cards"]),
        qh=built.question_hash,
        ih=built.index_hash,
        b=bank,
    )
    for (row, s, doc), item in zip(selected, manifest["cards"], strict=True):
        cid = manual.key(a.org, item["id"])
        prior = one(
            c,
            "SELECT approved_text,source_revision FROM knowledge_base WHERE card_id=:id AND version=:v",
            id=cid,
            v=item["version"],
        )
        if prior and (
            prior.approved_text != item["text"] or prior.source_revision != doc.document_id
        ):
            raise Problem(409, "IMMUTABLE_CARD")
        if not prior:
            execute(
                c,
                "INSERT INTO knowledge_base VALUES(:id,:v,:reason,'vi',:text,:doc,:exp,:yes,:no,:aliases)",
                id=cid,
                v=item["version"],
                reason=item["reason_code"],
                text=item["text"],
                doc=doc.document_id,
                exp=manifest["expires_at"],
                yes=item["required_codes"],
                no=item["excluded_codes"],
                aliases=item["aliases"],
            )
        execute(c, "INSERT INTO release_items VALUES(:r,:id,:v)", r=rid, id=cid, v=item["version"])
        execute(
            c,
            "UPDATE ku_proposals SET review_state='PUBLISHED',version=version+1 WHERE proposal_id=:id",
            id=row.card_id,
        )
        execute(
            c,
            "UPDATE knowledge_workflow_cards SET published_version=:v WHERE card_id=:id",
            v=item["version"],
            id=row.card_id,
        )
    for q in manifest["questions"]:
        execute(
            c,
            "INSERT INTO question_bank VALUES(:id,:v,:rule,:pr,:prompt,:answers)",
            id="q-" + q["code"].lower(),
            v=bank,
            rule=q["code"],
            pr=Jsonb({"source_id": q["source_id"], "card_id": q["card_id"]}),
            prompt=q["prompt"],
            answers=Jsonb({"YES": "YES", "NO": "NO", "UNKNOWN": "UNKNOWN"}),
        )
    execute(
        c,
        "INSERT INTO manual_release_manifests(release_id,org_id,format_version,payload,publisher_id,expires_at) VALUES(:r,:o,'workflow-v1',:m,:a,:e)",
        r=rid,
        o=a.org,
        m=Jsonb(manifest),
        a=a.id,
        e=manifest["expires_at"],
    )
    manual.activate(c, a, rid, head)
    return release_view(c, a, rid)


def revoke(c, a, b):
    if b.reason not in {"SOURCE_WITHDRAWN", "INCORRECT_CONTENT", "EXPIRED"}:
        raise Problem(422, "REASON_CODE_REQUIRED")
    if b.target_kind == "CARD":
        row = card(c, a, UUID(b.target_id))
        if row.version != b.expected_version:
            raise Problem(409, "VERSION_CONFLICT")
        manual.revoke(c, a, "CARD", b.target_id, b.reason)
        execute(
            c,
            "UPDATE ku_proposals SET review_state='REVOKED',version=version+1 WHERE proposal_id=:id",
            id=row.card_id,
        )
        version = row.version + 1
    elif b.target_kind == "SOURCE":
        s = source(c, a, b.target_id)
        if s.version != b.expected_version:
            raise Problem(409, "VERSION_CONFLICT")
        manual.revoke(c, a, "SOURCE", b.target_id, b.reason)
        execute(
            c,
            "UPDATE ku_sources SET status='SUSPENDED',version=version+1 WHERE source_id=:id",
            id=s.source_id,
        )
        version = s.version + 1
    else:
        _, version = current(c, a)
        if version != b.expected_version:
            raise Problem(409, "VERSION_CONFLICT")
        manual.revoke(c, a, "RELEASE", UUID(b.target_id), b.reason)
    return {"event_id": str(uuid4()), "status": "REVOKED", "version": version}


def rollback(c, a, b):
    if b.reason not in REASONS:
        raise Problem(422, "REASON_CODE_REQUIRED")
    manual.activate(c, a, b.target_release_id, parse_current(b.expected_current))
    return release_view(c, a, b.target_release_id)


def feedback(c, a, b):
    row = one(
        c,
        "SELECT f.* FROM feedback_events f JOIN analysis_requests r USING(request_id) WHERE f.event_id=:id AND r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp() AND f.expires_at>clock_timestamp() FOR UPDATE OF f",
        id=b.event_id,
        o=a.org,
    )
    if not row:
        raise Problem(404, "NOT_FOUND")
    if row.version != b.expected_version:
        raise Problem(409, "VERSION_CONFLICT")
    execute(
        c,
        "UPDATE feedback_events SET review_state=:s,version=version+1 WHERE event_id=:id",
        s=b.outcome,
        id=row.event_id,
    )
    return {"event_id": str(uuid4()), "status": b.outcome, "version": row.version + 1}


def listing(c, a):
    from ..access.consent import topics

    permitted = next(
        (r for r in ("editor", "reviewer", "publisher", "operator") if r in a.roles), None
    )
    staff(c, a, permitted)
    sources = rows(
        c,
        "SELECT s.*,r.public_id,r.feed_id FROM knowledge_source_registry r JOIN ku_sources s USING(source_id) WHERE org_id=:o ORDER BY r.created_at DESC,source_id LIMIT 101",
        o=a.org,
    )
    cards = rows(
        c,
        """SELECT w.*,p.version,p.editor_id,p.reviewer_id,p.review_state,coalesce(t.passed,false) test_passed,
        (s.status='APPROVED' AND s.expires_at>clock_timestamp() AND s.rights_ref<>'' AND NOT EXISTS
        (SELECT FROM ku_revocations v WHERE v.target_kind='SOURCE' AND v.target_id=s.source_id AND v.effective_at<=clock_timestamp())) source_live
        FROM knowledge_workflow_cards w JOIN ku_proposals p ON p.proposal_id=w.card_id
        JOIN ku_sources s USING(source_id) LEFT JOIN proposal_tests t ON t.test_ref=w.test_ref
        WHERE w.org_id=:o ORDER BY w.created_at DESC,w.card_id LIMIT 101""",
        o=a.org,
    )
    releases = rows(
        c,
        "SELECT r.* FROM manual_release_manifests m JOIN ku_releases r USING(release_id) WHERE m.org_id=:o ORDER BY m.created_at DESC,r.release_id LIMIT 101",
        o=a.org,
    )
    jobs = rows(
        c,
        "SELECT job_id,state,received,duplicate,quarantined FROM knowledge_scan_jobs WHERE org_id=:o AND expires_at>clock_timestamp() ORDER BY created_at DESC,job_id LIMIT 21",
        o=a.org,
    )
    fs = rows(
        c,
        "SELECT f.event_id,f.version,f.target,f.reason,f.review_state FROM feedback_events f JOIN analysis_requests r USING(request_id) WHERE r.org_id=:o AND r.deleted_at IS NULL AND r.expires_at>clock_timestamp() AND f.expires_at>clock_timestamp() ORDER BY f.event_id DESC LIMIT 101",
        o=a.org,
    )
    documents = rows(
        c,
        """SELECT d.document_id,r.public_id source_id,d.revision_hash,d.external_id,d.redacted_body redacted_text,d.privacy_state
        FROM ku_documents d JOIN knowledge_source_registry r USING(source_id) JOIN ku_sources s USING(source_id)
        WHERE r.org_id=:o AND s.status='APPROVED' AND s.expires_at>clock_timestamp()
        AND NOT EXISTS(SELECT FROM ku_revocations v WHERE v.target_kind='SOURCE' AND v.target_id=s.source_id AND v.effective_at<=clock_timestamp())
        ORDER BY d.document_id DESC LIMIT 101""",
        o=a.org,
    )
    head, version = current(c, a)
    result_cards = []
    content_reader = bool(set(a.roles) & {"editor", "reviewer"})
    for row in cards[:100]:
        available = row.review_state != "REVOKED" and row.source_live
        visible = available and (content_reader or row.review_state in ("APPROVED", "PUBLISHED"))
        result_cards.append(
            card_view(row)
            | {
                "draft": row.draft if visible else None,
                "test_ref": str(row.test_ref) if row.test_ref else None,
                "privacy_checked": row.privacy_reviewer_id is not None,
                "is_author": row.editor_id == a.id,
                "available": visible,
                "test_passed": row.test_passed,
            }
        )
    topic_rows = topics(c, a) if "editor" in a.roles else []
    return {
        "sources": [source_view(r) for r in sources[:100]],
        "cards": result_cards,
        "documents": [
            dict(d, revision_hash=d.revision_hash.hex())
            for d in documents[:100]
            if content_reader or d.privacy_state == "APPROVED"
        ],
        "releases": [release_data(r) | {"active": r.release_id == head} for r in releases[:100]],
        "jobs": [dict(r) for r in jobs[:20]],
        "feedback": [dict(x) for x in fs[:100]],
        "topics": [dict(x) for x in topic_rows],
        "current": str(head) if head else "NONE",
        "head_version": version,
        "truncated": len(sources) > 100
        or len(cards) > 100
        or len(releases) > 100
        or len(fs) > 100
        or len(documents) > 100,
        "connectors": [{"id": "fixture-guidance-v1", "label": "Bộ nguồn tổng hợp có kiểm soát"}],
        "generated_at": now(),
    }
