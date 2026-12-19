"""Lease-fenced scan worker: claim, fetch outside SQL, atomically save checkpoint."""

import re
import unicodedata
from datetime import timedelta

from ..access.scope import staff
from ..knowledge_releases import service as manual
from ..knowledge_review import workflow
from ..storage.db import execute, one
from ..storage.transactions import Actor, Problem, now
from .catalog import adapter, redact


def run_once(database):
    with database.begin() as c:
        execute(
            c,
            "UPDATE knowledge_scan_jobs SET state='FAILED',error_code='LEASE_EXHAUSTED' WHERE state='RUNNING' AND lease_until<=clock_timestamp() AND attempt>=3",
        )
        job = one(
            c,
            """SELECT * FROM knowledge_scan_jobs WHERE expires_at>clock_timestamp() AND attempt<3
            AND (state='QUEUED' OR (state='RUNNING' AND lease_until<=clock_timestamp()))
            ORDER BY created_at,job_id LIMIT 1 FOR UPDATE SKIP LOCKED""",
        )
        if not job:
            return False
        generation = job.generation + 1
        execute(
            c,
            "UPDATE knowledge_scan_jobs SET state='RUNNING',generation=:g,attempt=attempt+1,lease_until=:e WHERE job_id=:j",
            j=job.job_id,
            g=generation,
            e=now() + timedelta(seconds=60),
        )
        registry = one(
            c,
            "SELECT public_id,feed_id FROM knowledge_source_registry WHERE source_id=:s AND org_id=:o",
            s=job.source_id,
            o=job.org_id,
        )
    try:
        documents, checkpoint = adapter(registry.feed_id).fetch(job.cursor)
        if len(documents) > 20 or len(checkpoint) > 200:
            raise Problem(422, "CONNECTOR_LIMIT")
        with database.begin() as c:
            a = Actor(job.actor_id, job.org_id, "STAFF", ("editor",))
            workflow.locks(c, a)
            live = one(
                c, "SELECT * FROM knowledge_scan_jobs WHERE job_id=:j FOR UPDATE", j=job.job_id
            )
            if (
                live.state != "RUNNING"
                or live.generation != generation
                or live.lease_until <= now()
            ):
                return True
            staff(c, a, "editor")
            s = workflow.source(c, a, registry.public_id, live=True)
            if s.version != job.source_version:
                raise Problem(409, "SOURCE_CHANGED")
            cursor = one(
                c, "SELECT checkpoint FROM ku_cursors WHERE source_id=:s", s=s.source_id
            ).checkpoint
            if cursor != job.cursor:
                raise Problem(409, "CURSOR_CHANGED")
            duplicates = quarantined = 0
            for document in documents:
                if (
                    not re.fullmatch(r"[A-Za-z0-9_-]{1,120}", document.external_id)
                    or len(document.text) > 4000
                ):
                    raise Problem(422, "CONNECTOR_LIMIT")
                body = redact(document.text)
                title = redact(document.title)[:120]
                h = manual.digest(body)
                fingerprint = manual.digest(
                    re.sub(r"\W+", "", unicodedata.normalize("NFKC", body).casefold())
                )
                prior = one(
                    c,
                    "SELECT document_id FROM ku_documents WHERE source_id=:s AND external_id=:id AND revision_hash=:h",
                    s=s.source_id,
                    id=document.external_id,
                    h=h,
                )
                if prior:
                    duplicates += 1
                    continue
                near = one(
                    c,
                    "SELECT 1 FROM ku_documents WHERE source_id=:s AND fingerprint=:f LIMIT 1",
                    s=s.source_id,
                    f=fingerprint,
                )
                private = body != document.text or title != document.title
                did = execute(
                    c,
                    "INSERT INTO ku_documents(source_id,external_id,revision_hash,fingerprint,redacted_body,privacy_state) VALUES(:s,:id,:h,:f,:body,:state) RETURNING document_id",
                    s=s.source_id,
                    id=document.external_id,
                    h=h,
                    f=fingerprint,
                    body=body,
                    state="QUARANTINED" if near or private else "PENDING_PRIVACY",
                ).scalar_one()
                if near or private:
                    quarantined += 1
                    continue
                workflow.create_card(
                    c,
                    a,
                    {
                        "source_id": s.public_id,
                        "document_id": did,
                        "revision_hash": h.hex(),
                        "topic": "FIRST",
                        "title": title,
                        "redacted_text": body,
                        "required_facts": ["FIRST", "PRESS"],
                        "excluded_facts": [],
                        "positive_case": "FIRST,PRESS",
                        "negative_case": "FIRST",
                        "expires_at": min(s.expires_at, now() + timedelta(days=7)),
                        "aliases": ["FIRST"],
                        "alias_fact": "FIRST",
                        "question_fact": "FIRST",
                        "question": "Đây có phải lần đầu bạn giao dịch với người nhận này không?",
                    },
                )
            execute(
                c,
                "UPDATE ku_cursors SET checkpoint=:next WHERE source_id=:s",
                next=checkpoint,
                s=s.source_id,
            )
            execute(
                c,
                "UPDATE knowledge_scan_jobs SET state='COMPLETED',received=:r,duplicate=:d,quarantined=:q,lease_until=NULL WHERE job_id=:j AND generation=:g",
                j=job.job_id,
                g=generation,
                r=len(documents),
                d=duplicates,
                q=quarantined,
            )
            workflow.event(
                c,
                a,
                "SCAN_COMPLETED",
                {"job_id": str(job.job_id), "state": "COMPLETED"},
                aggregate=job.job_id,
            )
    except (Problem, ValueError, OSError) as exc:
        code = exc.code if isinstance(exc, Problem) else "CONNECTOR_UNAVAILABLE"
        with database.begin() as c:
            execute(
                c,
                "UPDATE knowledge_scan_jobs SET state='FAILED',error_code=:e,lease_until=NULL WHERE job_id=:j AND generation=:g AND state='RUNNING'",
                j=job.job_id,
                g=generation,
                e=code,
            )
    return True
