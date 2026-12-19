"""Manual-v1 installation is an offline publisher operation; serving is read-only."""

import hashlib
import json
from dataclasses import dataclass
from uuid import UUID, uuid4

from psycopg.types.json import Jsonb
from sqlalchemy.exc import SQLAlchemyError

from ..access.scope import owner, staff
from ..storage.db import execute, one, rows
from ..storage.transactions import Problem, emit, lock, now
from ..verification.vocabulary import QUESTIONS
from .models import ManualManifest


def canonical(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str
    ).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).digest()


def card_payload(card):
    value = card.model_dump(mode="json")
    if value.get("document_id") is None:
        value.pop("document_id", None)
    return value


def manifest_payload(manifest):
    value = manifest.model_dump(mode="json")
    value["cards"] = [card_payload(c) for c in manifest.cards]
    for source in value["sources"]:
        if source.get("documents") is None:
            source.pop("documents", None)
    return value


def key(org, name):
    return f"manual:{org}:{name}"


def approvals(c, a, manifest):
    staff(c, a, "publisher")
    for uid, role in ((manifest.editor_id, "editor"), (manifest.reviewer_id, "reviewer")):
        if not one(
            c,
            """SELECT g.principal_id FROM role_grants g JOIN principals p USING(principal_id,org_id)
            WHERE g.principal_id=:p AND g.org_id=:o AND g.role=:role AND p.realm='STAFF' AND p.status='ACTIVE'
            AND g.valid_from<=now() AND g.revoked_at IS NULL""",
            p=uid,
            o=a.org,
            role=role,
        ):
            raise Problem(409, "INVALID_APPROVAL")


def install(c, a, value, expected_current):
    m = ManualManifest.model_validate(value)
    payload = manifest_payload(m)
    if m.format_version != "manual-v1":
        raise Problem(422, "WORKFLOW_PUBLICATION_REQUIRED")
    if len(canonical(payload)) > 250000:
        raise Problem(422, "MANIFEST_SIZE")
    approvals(c, a, m)
    if m.expires_at <= now() or any(s.expires_at <= now() for s in m.sources):
        raise Problem(422, "SOURCE_EXPIRED")
    h = digest(payload)
    existing = one(
        c,
        "SELECT r.release_id,m.org_id FROM ku_releases r JOIN manual_release_manifests m USING(release_id) WHERE manifest_hash=:h",
        h=h,
    )
    if existing:
        if existing.org_id != a.org:
            raise Problem(404, "NOT_FOUND")
        return existing.release_id
    lock(c, key(a.org, "manual-install"))
    lock(c, key(a.org, "manual-head"))
    # Recheck after waiting for another publisher with the same manifest.
    existing = one(c, "SELECT release_id FROM ku_releases WHERE manifest_hash=:h", h=h)
    if existing:
        return existing.release_id
    documents = {}
    for source in m.sources:
        sid = key(a.org, source.id)
        execute(
            c,
            """INSERT INTO ku_sources(source_id,host,owner,rights_ref,rights_scope,expires_at,status)
            VALUES(:s,:host,:owner,:rights,:scope,:exp,'APPROVED') ON CONFLICT DO NOTHING""",
            s=sid,
            host=source.host,
            owner=m.editor_id,
            rights=source.rights_ref,
            scope=source.rights_scope,
            exp=source.expires_at,
        )
        row = one(c, "SELECT * FROM ku_sources WHERE source_id=:s FOR SHARE", s=sid)
        if (
            (row.host, row.rights_ref, row.rights_scope)
            != (source.host, source.rights_ref, source.rights_scope)
            or row.status != "APPROVED"
            or row.expires_at <= now()
        ):
            raise Problem(409, "SOURCE_UNAVAILABLE")
        sha = digest(source.excerpt)
        execute(
            c,
            """INSERT INTO ku_documents(source_id,external_id,revision_hash,fingerprint,redacted_body,privacy_state)
            VALUES(:s,:id,:h,:h,:body,'APPROVED') ON CONFLICT DO NOTHING""",
            s=sid,
            id=source.id,
            h=sha,
            body=source.excerpt,
        )
        documents[source.id] = one(
            c,
            "SELECT document_id FROM ku_documents WHERE source_id=:s AND external_id=:id AND revision_hash=:h",
            s=sid,
            id=source.id,
            h=sha,
        ).document_id
    for card in m.cards:
        cid = key(a.org, card.id)
        prior = one(
            c,
            "SELECT * FROM knowledge_base WHERE card_id=:id AND version=:v",
            id=cid,
            v=card.version,
        )
        if prior:
            approval = one(
                c,
                """SELECT item FROM manual_release_manifests m,
                LATERAL jsonb_array_elements(m.payload->'cards') item
                WHERE m.org_id=:o AND item->>'id'=:id AND item->>'version'=:v LIMIT 1""",
                o=a.org,
                id=card.id,
                v=str(card.version),
            )
            if not approval or approval.item != card_payload(card):
                raise Problem(409, "IMMUTABLE_CARD")
            if (
                prior.approved_text,
                prior.reason_code,
                prior.source_revision,
                list(prior.required_codes),
                list(prior.excluded_codes),
                list(prior.aliases),
            ) != (
                card.text,
                card.reason_code,
                documents[card.source_id],
                card.required_codes,
                card.excluded_codes,
                card.aliases,
            ):
                raise Problem(409, "IMMUTABLE_CARD")
        else:
            proposal = execute(
                c,
                """INSERT INTO ku_proposals(document_id,version,editor_id,reviewer_id,applicability,contraindications,evidence_refs,review_state)
                VALUES(:doc,:v,:e,:r,:yes,:no,:refs,'APPROVED') RETURNING proposal_id""",
                doc=documents[card.source_id],
                v=card.version,
                e=m.editor_id,
                r=m.reviewer_id,
                yes=Jsonb(card.required_codes),
                no=Jsonb(card.excluded_codes),
                refs=Jsonb([card.source_id]),
            ).scalar_one()
            execute(
                c,
                "INSERT INTO proposal_tests(proposal_id,version,input_hash,positive,negative,passed) VALUES(:p,:v,:h,true,true,true)",
                p=proposal,
                v=card.version,
                h=digest(card_payload(card)),
            )
            execute(
                c,
                """INSERT INTO knowledge_base VALUES(:id,:v,:reason,:locale,:text,:doc,:exp,:yes,:no,:aliases)""",
                id=cid,
                v=card.version,
                reason=card.reason_code,
                locale=m.locale,
                text=card.text,
                doc=documents[card.source_id],
                exp=m.expires_at,
                yes=card.required_codes,
                no=card.excluded_codes,
                aliases=card.aliases,
            )
    release = uuid4()
    bank = "manual-v1:" + h.hex()
    execute(
        c,
        """INSERT INTO ku_releases(release_id,parent_id,manifest_hash,kb_hash,questions_hash,index_hash,question_bank_version,index_version)
        VALUES(:r,:parent,:h,:kb,:q,:idx,:bank,:bank)""",
        r=release,
        parent=expected_current,
        h=h,
        kb=digest(payload["cards"]),
        q=digest(payload["questions"]),
        idx=digest([(x.id, x.aliases) for x in m.cards]),
        bank=bank,
    )
    for card in m.cards:
        execute(
            c,
            "INSERT INTO release_items VALUES(:r,:id,:v)",
            r=release,
            id=key(a.org, card.id),
            v=card.version,
        )
    for q in m.questions:
        execute(
            c,
            "INSERT INTO question_bank VALUES(:id,:v,:rule,:p,:prompt,:answers)",
            id="q-" + q.code.lower(),
            v=bank,
            rule=q.code,
            p=Jsonb({"source_id": q.source_id, "card_id": q.card_id}),
            prompt=q.prompt,
            answers=Jsonb({"YES": "YES", "NO": "NO", "UNKNOWN": "UNKNOWN"}),
        )
    execute(
        c,
        """INSERT INTO manual_release_manifests(release_id,org_id,format_version,payload,publisher_id,expires_at)
        VALUES(:r,:o,'manual-v1',:payload,:p,:exp)""",
        r=release,
        o=a.org,
        payload=Jsonb(payload),
        p=a.id,
        exp=m.expires_at,
    )
    activate(c, a, release, expected_current)
    return release


@dataclass
class Bundle:
    release: UUID
    manifest: ManualManifest
    cards: list
    questions: dict
    blocked: set
    status: str
    reason: str | None
    sources_valid: bool


def _read(c, org, release):
    row = one(
        c,
        """SELECT m.*,r.manifest_hash,r.kb_hash,r.questions_hash,r.index_hash,r.question_bank_version
        FROM manual_release_manifests m JOIN ku_releases r USING(release_id) WHERE m.org_id=:o AND m.release_id=:r""",
        o=org,
        r=release,
    )
    if not row:
        return None
    m = ManualManifest.model_validate(row.payload)
    payload = manifest_payload(m)
    h = digest(payload)
    if (
        h != row.manifest_hash
        or digest(payload["cards"]) != row.kb_hash
        or digest(payload["questions"]) != row.questions_hash
        or digest([(x.id, x.aliases) for x in m.cards]) != row.index_hash
        or row.question_bank_version != m.format_version + ":" + h.hex()
    ):
        return None
    revoked = {
        (x.target_kind, x.target_id)
        for x in rows(
            c,
            """SELECT target_kind,target_id FROM ku_revocations
        WHERE effective_at<=clock_timestamp() AND ((target_kind='RELEASE' AND target_id=:r)
        OR (target_kind='SOURCE' AND target_id=ANY(:sources)) OR (target_kind='CARD' AND target_id=ANY(:cards)))""",
            r=str(release),
            sources=[key(org, s.id) for s in m.sources],
            cards=[key(org, k.id) for k in m.cards],
        )
    }
    source_rows = rows(
        c,
        """SELECT s.*,d.document_id,d.external_id,d.revision_hash,d.redacted_body,d.privacy_state
        FROM ku_sources s JOIN ku_documents d USING(source_id)
        WHERE s.source_id=ANY(:ids) AND d.revision_hash=ANY(:hashes)""",
        ids=[key(org, s.id) for s in m.sources],
        hashes=[digest(d.excerpt) for s in m.sources for d in (s.documents or [s])],
    )
    valid_sources = {
        s.id
        for s in m.sources
        if all(
            any(
                x.source_id == key(org, s.id)
                and x.redacted_body == doc.excerpt
                and (not s.documents or x.document_id == doc.document_id)
                and x.host == s.host
                and x.rights_ref == s.rights_ref
                and x.rights_scope == s.rights_scope
                and x.status == "APPROVED"
                and x.expires_at > now()
                and s.expires_at > now()
                and x.privacy_state == "APPROVED"
                and x.revision_hash == digest(doc.excerpt)
                and ("SOURCE", key(org, s.id)) not in revoked
                for x in source_rows
            )
            for doc in (s.documents or [s])
        )
    }
    reason = (
        "RELEASE_REVOKED"
        if ("RELEASE", str(release)) in revoked
        else "RELEASE_EXPIRED"
        if min(m.expires_at, row.expires_at) <= now()
        else None
    )
    actual = rows(
        c,
        """SELECT k.* FROM release_items i JOIN knowledge_base k USING(card_id,version) WHERE i.release_id=:r""",
        r=release,
    )
    cards = [
        card
        for card in m.cards
        if not reason
        and card.source_id in valid_sources
        and ("CARD", key(org, card.id)) not in revoked
        and any(
            x.card_id == key(org, card.id)
            and any(
                d.document_id == x.source_revision
                and d.source_id == key(org, card.source_id)
                and (
                    d.document_id == card.document_id
                    if card.document_id
                    else d.revision_hash
                    == digest(next(s.excerpt for s in m.sources if s.id == card.source_id))
                )
                for d in source_rows
            )
            and x.version == card.version
            and x.expires_at > now()
            and x.approved_text == card.text
            and x.reason_code == card.reason_code
            and list(x.required_codes) == card.required_codes
            and list(x.excluded_codes) == card.excluded_codes
            and list(x.aliases) == card.aliases
            for x in actual
        )
    ]
    active = {card.id for card in cards}
    blocked = {q.code for q in m.questions if q.card_id and q.card_id not in active}
    questions = {
        q.code: q.prompt
        for q in m.questions
        if not reason and q.code not in blocked and q.source_id in valid_sources
    }
    bank = rows(
        c,
        "SELECT question_id,prompt FROM question_bank WHERE version=:v",
        v=row.question_bank_version,
    )
    if {(q.question_id, q.prompt) for q in bank} != {
        ("q-" + q.code.lower(), q.prompt) for q in m.questions
    }:
        return None
    questions = {
        code: prompt
        for code, prompt in questions.items()
        if any(q.question_id == "q-" + code.lower() and q.prompt == prompt for q in bank)
    }
    complete = len(cards) == len(m.cards) and len(questions) == len(m.questions)
    return Bundle(
        release,
        m,
        cards,
        questions,
        blocked,
        "AVAILABLE" if complete else "PARTIAL",
        reason or (None if complete else "CONTENT_UNAVAILABLE"),
        len(valid_sources) == len(m.sources),
    )


def read(c, org, release):
    if release is None:
        return None
    try:
        with c.begin_nested():
            return _read(c, org, release)
    except (SQLAlchemyError, ValueError, TypeError):
        return None


def pinned(c, r):
    row = one(
        c,
        "SELECT p.*,a.org_id FROM ku_pins p JOIN analysis_requests a USING(request_id) WHERE request_id=:r",
        r=r,
    )
    if not row:
        return None
    return read(c, row.org_id, row.release_id)


def head(c, org):
    try:
        with c.begin_nested():
            return one(
                c,
                "SELECT h.release_id,r.question_bank_version,r.index_version FROM manual_release_heads h JOIN ku_releases r USING(release_id) WHERE h.org_id=:o AND h.environment='fixture' AND h.locale='vi'",
                o=org,
            )
    except SQLAlchemyError:
        return None


def activate(c, a, release, expected):
    staff(c, a, "publisher")
    lock(c, key(a.org, "manual-head"))
    old = one(
        c,
        "SELECT * FROM manual_release_heads WHERE org_id=:o AND environment='fixture' AND locale='vi' FOR UPDATE",
        o=a.org,
    )
    if str(old.release_id if old else None) != str(expected):
        raise Problem(409, "HEAD_CONFLICT")
    bundle = read(c, a.org, release)
    if (
        not bundle
        or not bundle.sources_valid
        or bundle.reason in ("RELEASE_REVOKED", "RELEASE_EXPIRED")
    ):
        raise Problem(409, "RELEASE_UNAVAILABLE")
    # Hold rights rows until the atomic pointer swap; a withdrawal must serialize.
    rows(
        c,
        "SELECT source_id FROM ku_sources WHERE source_id=ANY(:ids) FOR SHARE",
        ids=[key(a.org, s.id) for s in bundle.manifest.sources],
    )
    bundle = read(c, a.org, release)
    if not bundle or not bundle.sources_valid:
        raise Problem(409, "SOURCE_UNAVAILABLE")
    if old and old.release_id == release:
        return release
    execute(
        c,
        """INSERT INTO manual_release_heads VALUES(:o,'fixture','vi',:r,0)
        ON CONFLICT(org_id,environment,locale) DO UPDATE SET release_id=excluded.release_id,version=manual_release_heads.version+1""",
        o=a.org,
        r=release,
    )
    emit(c, release, "KNOWLEDGE_ACTIVATED", release)
    return release


def revoke(c, a, kind, target, reason):
    staff(c, a, "publisher")
    if kind not in ("CARD", "SOURCE", "RELEASE") or reason not in (
        "SOURCE_WITHDRAWN",
        "INCORRECT_CONTENT",
        "EXPIRED",
    ):
        raise Problem(422, "INVALID_REVOCATION")
    lock(c, key(a.org, "manual-head"))
    if kind == "RELEASE":
        if not one(
            c,
            "SELECT release_id FROM manual_release_manifests WHERE org_id=:o AND release_id=:r",
            o=a.org,
            r=target,
        ):
            raise Problem(404, "NOT_FOUND")
        target = str(target)
    else:
        target = key(a.org, target)
        table, column = (
            ("ku_sources", "source_id") if kind == "SOURCE" else ("knowledge_base", "card_id")
        )
        if not one(c, f"SELECT {column} FROM {table} WHERE {column}=:id LIMIT 1", id=target):
            raise Problem(404, "NOT_FOUND")
    execute(
        c,
        "INSERT INTO ku_revocations(target_kind,target_id,reason,effective_at,actor_id) VALUES(:k,:id,:reason,clock_timestamp(),:a)",
        k=kind,
        id=target,
        reason=reason,
        a=a.id,
    )


def question(c, r, code):
    bundle = pinned(c, r)
    if bundle:
        if code in bundle.blocked:
            return None
        return bundle.questions.get(code, QUESTIONS.get(code))
    return QUESTIONS.get(code)


def match(c, r, reasons, action):
    bundle = pinned(c, r)
    if bundle:
        for card in sorted(bundle.cards, key=lambda x: x.id):
            if card.action == action and card.matches(reasons):
                return key(
                    one(c, "SELECT org_id FROM analysis_requests WHERE request_id=:r", r=r).org_id,
                    card.id,
                ), card.version
    return None


def snapshot_card(c, r, revision):
    row = one(
        c,
        "SELECT d.card_id,d.card_version,a.org_id FROM decision_snapshots d JOIN analysis_requests a USING(request_id) WHERE request_id=:r AND revision=:v",
        r=r,
        v=revision,
    )
    bundle = pinned(c, r)
    if row and bundle:
        return next(
            (
                card
                for card in bundle.cards
                if key(row.org_id, card.id) == row.card_id and card.version == row.card_version
            ),
            None,
        )
    return None


def owner_view(c, a, r):
    owner(c, a, r, write=False)
    pin = one(c, "SELECT * FROM ku_pins WHERE request_id=:r", r=r)
    bundle = pinned(c, r)
    current = one(c, "SELECT current_revision FROM verification_sessions WHERE request_id=:r", r=r)
    card = snapshot_card(c, r, current.current_revision) if current else None
    return {
        "request_id": r,
        "release_id": pin.release_id,
        "question_bank_version": pin.question_bank_version,
        "label": bundle.manifest.label if bundle else None,
        "status": bundle.status if bundle else "FALLBACK",
        "reason": bundle.reason
        if bundle
        else ("NOT_CONFIGURED" if pin.release_id is None else "UNAVAILABLE"),
        "matched_card": {
            "id": card.id,
            "version": card.version,
            "text": card.text,
            "source_id": card.source_id,
        }
        if card
        else None,
        "aliases": sorted(
            {alias for item in (bundle.cards if bundle else []) for alias in item.aliases}
        ),
        "match": "MATCH" if card else "NONE",
        "generated_at": now(),
    }


def listing(c, a):
    allowed = next(
        (role for role in ("operator", "editor", "reviewer", "publisher") if role in a.roles), None
    )
    staff(c, a, allowed)
    data = rows(
        c,
        """SELECT m.release_id,m.created_at,m.expires_at,h.release_id active FROM manual_release_manifests m
        LEFT JOIN manual_release_heads h ON h.org_id=m.org_id AND h.release_id=m.release_id
        WHERE m.org_id=:o ORDER BY m.created_at DESC,m.release_id DESC LIMIT 101""",
        o=a.org,
    )
    items = []
    for row in data[:100]:
        b = read(c, a.org, row.release_id)
        items.append(
            {
                "release_id": row.release_id,
                "label": b.manifest.label if b else None,
                "active": row.active is not None,
                "created_at": row.created_at,
                "expires_at": row.expires_at,
                "status": b.status if b else "FALLBACK",
                "reason": b.reason if b else "UNAVAILABLE",
                "available_cards": len(b.cards) if b else 0,
                "available_questions": len(b.questions) if b else 0,
                "synthetic": True,
            }
        )
    return {"items": items, "truncated": len(data) > 100, "generated_at": now()}
