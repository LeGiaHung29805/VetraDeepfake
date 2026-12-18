"""Canonical timeline used by the owner manifest, verification and feedback."""

from ..analysis.service import TIMELINE
from ..storage.db import rows

VERSION = TIMELINE["version"]


def segments_for(c, r):
    """Resolve only the exact snapshot. Earlier timelines remain readable as history."""
    candidates = rows(
        c,
        """SELECT e.*,encode(a.source_sha256,'hex') digest FROM evidence_items e
        JOIN analysis_requests a USING(request_id)
        WHERE request_id=:r AND a.synthetic AND e.illustrative AND e.extractor_version=:v
          AND e.xai_meta->>'source_sha256'=encode(a.source_sha256,'hex')
        ORDER BY start_ms,evidence_id""",
        r=r,
        v=VERSION,
    )
    valid = []
    for row in candidates:
        clip = TIMELINE["clips"].get(row.digest)
        if not clip or row.duration_ms != clip["duration_ms"] or row.asset_id is not None:
            continue
        if clip["segment"] == {
            "source": row.source,
            "start_ms": row.start_ms,
            "end_ms": row.end_ms,
        }:
            valid.append(row)
    # Each v2 clip has at most one segment. Ambiguous IDs must not be guessed.
    return valid if len(valid) == 1 else []
