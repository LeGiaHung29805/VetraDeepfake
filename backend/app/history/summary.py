"""Shared export allowlist. Callers must authorize and lock the case separately."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class CaseExportSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")
    case_ref: UUID
    synthetic: bool
    scenario_code: str | None
    model_id: UUID
    release_id: UUID | None
    p1: float | None
    revision: int | None
    decision: Literal["VERIFY", "PAUSE", "NO_MATCH", "INSUFFICIENT"] | None
    review_state: str | None


def columns(scenario):
    # Both SQL projection and response validation are allowlists. Never SELECT *.
    return f"""a.case_ref,a.synthetic,{scenario} scenario_code,
        p.bundle_id model_id,p.release_id,
        (SELECT score FROM p1_assessments WHERE request_id=a.request_id) p1,
        d.revision,d.action decision,
        (SELECT state FROM case_reviews WHERE request_id=a.request_id AND revision=d.revision
            ORDER BY created_at DESC,review_id DESC LIMIT 1) review_state"""
