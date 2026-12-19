from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator


class WorkflowInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    @field_validator("*")
    @classmethod
    def utc_values(cls, value):
        return value.astimezone(UTC) if isinstance(value, datetime) else value


class WorkflowSource(WorkflowInput):
    source_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,60}$")
    rights_ref: str = Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9][A-Za-z0-9:/._-]*$")
    scope: Literal["INTERNAL", "APPROVED_REFERENCE"]
    provider_allowed: bool = Field(strict=True)
    expires_at: AwareDatetime
    feed_id: str | None = Field(default=None, max_length=80)


class WorkflowScan(WorkflowInput):
    source_id: str = Field(min_length=1, max_length=60)
    cursor: str | None = Field(default=None, min_length=1, max_length=200)


class WorkflowDraft(WorkflowInput):
    source_id: str = Field(min_length=1, max_length=60)
    document_id: UUID
    revision_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    topic: str = Field(min_length=1, max_length=40)
    title: str = Field(min_length=1, max_length=120)
    redacted_text: str = Field(min_length=1, max_length=2000)
    required_facts: list[str] = Field(min_length=1, max_length=11)
    excluded_facts: list[str] = Field(max_length=11)
    negative_case: str = Field(min_length=1, max_length=350)
    expires_at: AwareDatetime
    aliases: list[str] = Field(default_factory=list, max_length=11)
    alias_fact: str | None = None
    positive_case: str | None = Field(default=None, min_length=1, max_length=350)
    question_fact: str | None = None
    question: str | None = Field(default=None, min_length=1, max_length=350)

    @field_validator("expires_at")
    @classmethod
    def utc(cls, value):
        return value.astimezone(UTC)


class WorkflowReview(WorkflowInput):
    card_id: UUID
    expected_version: int = Field(strict=True, ge=0, le=2**63 - 1)
    decision: Literal["PRIVACY_PASS", "REJECT", "APPROVE", "RETURN_DRAFT"]
    reason: str = Field(min_length=1, max_length=60, pattern=r"^[A-Z_]+$")
    test_ref: UUID | None = None


class WorkflowCheck(WorkflowInput):
    card_id: UUID
    expected_version: int = Field(strict=True, ge=0, le=2**63 - 1)
    positive_case: str = Field(min_length=1, max_length=350)
    negative_case: str = Field(min_length=1, max_length=350)


class WorkflowBuild(WorkflowInput):
    expected_current: str = Field(min_length=1, max_length=40)
    card_ids: list[UUID] = Field(min_length=1, max_length=100)


class WorkflowPublish(WorkflowBuild):
    manifest_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    question_bank_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    index_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    test_ref: UUID


class WorkflowRevoke(WorkflowInput):
    target_kind: Literal["CARD", "SOURCE", "RELEASE"]
    target_id: str = Field(min_length=1, max_length=60)
    reason: str = Field(min_length=1, max_length=60, pattern=r"^[A-Z_]+$")
    expected_version: int = Field(strict=True, ge=0, le=2**63 - 1)


class WorkflowRollback(WorkflowInput):
    target_release_id: UUID
    expected_current: str = Field(min_length=1, max_length=40)
    reason: str = Field(min_length=1, max_length=60, pattern=r"^[A-Z_]+$")


class WorkflowFeedbackReview(WorkflowInput):
    event_id: UUID
    expected_version: int = Field(strict=True, ge=0, le=2**63 - 1)
    outcome: Literal["REVIEWED", "REJECTED", "NEEDS_RESEARCH"]


class WorkflowEdit(WorkflowInput):
    expected_version: int = Field(strict=True, ge=0, le=2**63 - 1)
    draft: WorkflowDraft


class WorkflowSourceEdit(WorkflowInput):
    expected_version: int = Field(strict=True, ge=0, le=2**63 - 1)
    rights_ref: str = Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9][A-Za-z0-9:/._-]*$")
    scope: Literal["INTERNAL", "APPROVED_REFERENCE"]
    expires_at: AwareDatetime
    enabled: bool = Field(strict=True)


class WorkflowReceipt(WorkflowInput):
    event_id: UUID
    status: str
    version: int | None = None


class WorkflowCard(WorkflowInput):
    card_id: UUID
    version: int
    state: Literal["PENDING_PRIVACY", "DRAFT", "APPROVED", "REJECTED", "PUBLISHED", "REVOKED"]
    topic: str
    source_id: str
    question_id: str | None = None
    expires_at: AwareDatetime | None = None


class WorkflowCardDetail(WorkflowCard):
    draft: WorkflowDraft | None
    test_ref: UUID | None
    privacy_checked: bool
    is_author: bool
    available: bool
    test_passed: bool


class WorkflowDocumentView(WorkflowInput):
    document_id: UUID
    source_id: str
    revision_hash: str
    external_id: str
    redacted_text: str
    privacy_state: str


class WorkflowScanResult(WorkflowInput):
    job_id: UUID
    state: Literal["QUEUED", "RUNNING", "COMPLETED", "FAILED"]
    received: int
    duplicate: int
    quarantined: int


class WorkflowReport(WorkflowInput):
    card_id: UUID
    version: int
    passed: bool
    checks: list[str]
    test_ref: UUID


class WorkflowRelease(WorkflowInput):
    release_id: UUID
    manifest_hash: str
    question_bank_version: str
    index_version: str
    published_at: datetime


class WorkflowReleaseView(WorkflowRelease):
    active: bool


class WorkflowBuildResult(WorkflowInput):
    test_ref: UUID
    expected_current: str
    card_ids: list[UUID]
    manifest_hash: str
    question_bank_hash: str
    index_hash: str
    expires_at: datetime


class WorkflowSourceView(WorkflowSource):
    version: int
    enabled: bool


class WorkflowFeedback(WorkflowInput):
    event_id: UUID
    version: int
    target: str
    reason: str
    review_state: str


class WorkflowTopic(WorkflowInput):
    topic_code: str
    evidence_group: str
    dictionary_version: str
    count: int


class WorkflowConnector(WorkflowInput):
    id: str
    label: str


class WorkflowWorkspace(WorkflowInput):
    sources: list[WorkflowSourceView]
    cards: list[WorkflowCardDetail]
    documents: list[WorkflowDocumentView]
    releases: list[WorkflowReleaseView]
    jobs: list[WorkflowScanResult]
    feedback: list[WorkflowFeedback]
    topics: list[WorkflowTopic]
    current: str
    head_version: int
    truncated: bool
    connectors: list[WorkflowConnector]
    generated_at: datetime
