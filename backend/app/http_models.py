"""Closed response models for the foundation HTTP extensions."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class Output(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Registration(Output):
    user_id: UUID
    display_name: str


class Profile(Output):
    id: UUID
    display_name: str
    capabilities: list[
        Literal["user", "case_reviewer", "editor", "reviewer", "publisher", "operator"]
    ]
    expires_at: datetime
    csrf_token: str = Field(min_length=1)


class ConsentValues(Output):
    media: bool
    chat: bool
    training: bool
    share_codes: bool


class ConsentReceipt(Output):
    receipt_id: UUID
    scope: Literal["media", "chat", "training", "share_codes"]
    enabled: bool
    version: int = Field(ge=0)
    notice_version: str
    changed_at: datetime


class Consents(Output):
    version: int = Field(ge=0)
    scopes: ConsentValues
    history: list[ConsentReceipt]
    notice_version: str


class ConsentChange(Output):
    version: int = Field(ge=0)
    enabled: bool
    receipt_id: UUID | None


class Revision(Output):
    revision: int = Field(ge=1)
    parent_revision: int | None = Field(default=None, ge=1)
    action: str
    reason_codes: list[str]
    policy_version: str
    release_id: UUID | None = None
    finalized_at: datetime | None = None
    evidence_ids: list[UUID]
    changed_fact_codes: list[str]
    availability: Literal["AVAILABLE", "EXPIRED"]


class Revisions(Output):
    items: list[Revision]
    next_cursor: str | None = None


class RetentionNotice(Output):
    policy_id: str
    policy_version: str
    notice_version: str
    synthetic_only: bool
    starts_at: Literal["ACCEPTANCE"] = "ACCEPTANCE"
    session_starts_at: Literal["SESSION_START"] = "SESSION_START"
    media_ttl_s: int = Field(gt=0)
    session_ttl_s: int = Field(gt=0)
    case_ttl_s: int = Field(gt=0)
    deletion_ttl_s: int = Field(gt=0)
    backup_ttl_s: int = Field(ge=0)
    receipt_ttl_s: int = Field(gt=0)


class CaseRetention(Output):
    policy_id: str
    policy_version: str
    notice_version: str
    accepted_at: datetime
    media_expires_at: datetime
    session_expires_at: datetime | None
    session_ttl_s: int = Field(gt=0)
    case_expires_at: datetime
    media_available: bool


class DeletionStatus(Output):
    event_id: UUID
    status: Literal["REQUESTED", "PURGING", "RETRY_WAIT", "BLOCKED", "VERIFIED"]
    vee_state: Literal["CANCELLED", "DELETION_PENDING", "DELETION_DONE"]
    requested_at: datetime
    deadline: datetime
    updated_at: datetime
    receipt_expires_at: datetime
    backup_expires_at: datetime
    attempts: int = Field(ge=0)
    overdue: bool
    next_attempt_at: datetime | None
    online_verified_at: datetime | None
    error_code: Literal["OBJECT_UNAVAILABLE", "OBJECTS_REMAIN", "DEADLINE_EXCEEDED"] | None


class Deletions(Output):
    items: list[DeletionStatus]
    next_cursor: str | None = None
