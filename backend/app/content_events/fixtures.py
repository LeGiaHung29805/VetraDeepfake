"""Illustrative segments only. No recognition or inference is performed here."""

from ..analysis.service import FIXTURES, TIMELINE
from ..evidence.timeline import VERSION, segments_for
from ..storage.db import execute, one, rows
from .rules import classify

EXAMPLES = {
    "01": ("ASR", "Chuyển tiền giúp chị"),
    "02": ("OCR", "Phim tạo bằng AI"),
    "03": ("ASR", "Đọc mã OTP"),
    "10": ("ASR", "Đoạn phỏng vấn"),
    "14": ("OCR", "Đặt phí để khôi phục tài khoản"),
}


def scenario(digest):
    return FIXTURES.get(digest.hex(), "")[:2]


def evidence(c, r, digest):
    example = EXAMPLES.get(scenario(digest))
    if not example:
        return
    clip = TIMELINE["clips"][digest.hex()]
    span = clip["segment"]
    source, caption = example
    if not span or source != span["source"] or not clip["illustrative"]:
        raise ValueError("Inconsistent example")
    execute(
        c,
        """INSERT INTO evidence_items(request_id,source,start_ms,end_ms,duration_ms,label,quality_codes,
     extractor_version,illustrative,xai_meta)
     VALUES(:r,:source,:start_ms,:end_ms,:duration,:caption,ARRAY['ILLUSTRATIVE'],:v,true,
            jsonb_build_object('source_sha256',CAST(:digest AS text)))""",
        r=r,
        **span,
        duration=clip["duration_ms"],
        digest=digest.hex(),
        caption=caption,
        v=VERSION,
    )


def observations_for(c, r):
    """Keep stored v1 observations for policy only. Never promote them to v2 targets."""
    segments = segments_for(c, r)
    if segments:
        return segments
    return rows(
        c,
        """SELECT e.* FROM evidence_items e JOIN analysis_requests a USING(request_id)
        WHERE request_id=:r AND a.synthetic AND e.illustrative
        AND e.extractor_version='fixture-content-v1' AND e.xai_meta IS NULL
        AND e.source IN ('ASR','OCR') ORDER BY start_ms,evidence_id""",
        r=r,
    )


def ingest(c, case):
    r = case.request_id
    if one(c, "SELECT 1 FROM content_events WHERE request_id=:r LIMIT 1", r=r):
        return
    for segment in observations_for(c, r):
        for code, polarity in classify(segment["label"], segment["source"]):
            event = execute(
                c,
                """INSERT INTO content_events(request_id,source,label,polarity,start_ms,end_ms,extractor_version)
            VALUES(:r,:source,:code,:polarity,:start_ms,:end_ms,:v) RETURNING event_id""",
                r=r,
                code=code,
                polarity=polarity,
                v=segment.extractor_version,
                start_ms=segment.start_ms,
                end_ms=segment.end_ms,
                source=segment.source,
            ).scalar_one()
            if segment["evidence_id"]:
                execute(
                    c,
                    "INSERT INTO event_evidence VALUES(:r,:event,:id)",
                    r=r,
                    event=event,
                    id=segment["evidence_id"],
                )
