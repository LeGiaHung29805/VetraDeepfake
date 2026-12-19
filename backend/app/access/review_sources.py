"""Shared source eligibility for grants, review commands and retention maintenance."""

from ..storage.db import rows
from ..verification.vocabulary import CODES, VALUES


def confirmed_rows(c, r, revision):
    return [
        f
        for f in rows(
            c,
            """SELECT f.fact_code,f.value,CASE WHEN t.op='quick' THEN t.question_id END question_id,
            CASE WHEN t.op='quick' THEN q.prompt END prompt,p.question_bank_version
        FROM decision_facts d JOIN fact_versions f USING(request_id,fact_id)
        JOIN verification_turns t USING(request_id,session_id,turn_id)
            JOIN ku_pins p USING(request_id)
            LEFT JOIN question_bank q ON q.question_id=t.question_id AND q.version=p.question_bank_version
        WHERE d.request_id=:r AND d.revision=:v AND f.effective_until IS NULL
        AND t.op IN ('quick','confirm') ORDER BY f.fact_code""",
            r=r,
            v=revision,
        )
        if f.fact_code in CODES and f.value in VALUES
    ]


class Sources:
    """A media adapter must prove live bytes are available before this is enabled."""

    def media_available(self, c, r):
        return False

    def available(self, c, r, revision):
        grants = {
            s.scope
            for s in rows(
                c, "SELECT scope FROM consent_scopes WHERE request_id=:r AND enabled", r=r
            )
        }
        return {
            "chat": "chat" in grants and bool(confirmed_rows(c, r, revision)),
            "media": "media" in grants and self.media_available(c, r),
        }


SOURCES = Sources()
