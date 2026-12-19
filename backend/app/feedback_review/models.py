from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

Version = Annotated[int, Field(ge=0)]
State = Literal["PENDING", "ASSIGNED", "CLOSED", "CANCELLED"]
OutcomeCode = Literal["AGREE", "FLAG_ERROR", "INSUFFICIENT"]
Reason = Literal[
    "VERIFY_SOURCE", "MISSING_SIGNAL", "WRONG_CONTEXT", "SECRET_REQUEST", "PAYMENT_REQUEST"
]


class HumanReviewProjection(BaseModel):
    model_config = ConfigDict(extra="forbid")


class HumanReviewOutcome(HumanReviewProjection):
    outcome: OutcomeCode
    reason: Reason
    resolved_at: datetime


class HumanReviewQueueItem(HumanReviewProjection):
    review_id: UUID
    revision: Version
    state: State
    version: Version
    created_at: datetime


class HumanReview(HumanReviewQueueItem):
    closed_at: datetime | None
    cancel_reason: str | None
    outcome: HumanReviewOutcome | None


class HumanReviewSources(HumanReviewProjection):
    chat: bool
    media: bool


class HumanReviewEligibility(HumanReviewProjection):
    can_request: bool
    reason: Literal["READY", "NOT_FINALIZED", "NO_VIEWABLE_SOURCE", "ALREADY_REQUESTED"]
    sources: HumanReviewSources


class HumanReviewHistory(HumanReviewProjection):
    items: list[HumanReview]
    truncated: bool
    revision: Version | None
    session_version: Version | None
    eligibility: HumanReviewEligibility


class HumanReviewQueue(HumanReviewProjection):
    items: list[HumanReviewQueueItem]
    truncated: bool


class HumanReviewFact(HumanReviewProjection):
    question_id: str | None
    question: str
    fact_code: str
    value: Literal["YES", "NO", "UNKNOWN"]


class HumanReviewConversation(HumanReviewProjection):
    review_id: UUID
    revision: Version
    version: Version
    items: list[HumanReviewFact]
    question_bank_version: str
