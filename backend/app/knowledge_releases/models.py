"""Bounded, versioned manual content. No provider calls or automatic ingestion."""

from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

from ..verification.vocabulary import CODES


class ManualModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    @field_validator("*")
    @classmethod
    def timestamps(cls, value):
        return value.astimezone(UTC) if isinstance(value, datetime) else value


class WorkflowDocument(ManualModel):
    document_id: UUID
    excerpt: str = Field(min_length=1, max_length=4000)


class ManualSource(ManualModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,60}$")
    host: str = Field(min_length=1, max_length=120, pattern=r"^[A-Za-z0-9.-]+$")
    rights_ref: str = Field(min_length=1, max_length=200)
    rights_scope: Literal["INTERNAL", "REDISTRIBUTE"]
    expires_at: AwareDatetime
    excerpt: str = Field(min_length=1, max_length=4000)
    documents: list[WorkflowDocument] | None = Field(default=None, min_length=1, max_length=100)


class ManualCard(ManualModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,60}$")
    version: int = Field(strict=True, ge=1, le=2**31 - 1)
    source_id: str
    reason_code: str
    action: Literal["PAUSE", "VERIFY", "INSUFFICIENT", "NO_MATCH"]
    text: str = Field(min_length=1, max_length=2000)
    required_codes: list[str] = Field(min_length=1, max_length=11)
    excluded_codes: list[str] = Field(max_length=11)
    aliases: list[str] = Field(max_length=11)
    positive_codes: list[str] = Field(max_length=11)
    negative_codes: list[str] = Field(max_length=11)
    document_id: UUID | None = None

    def matches(self, codes):
        return set(self.required_codes) <= set(codes) and not set(self.excluded_codes) & set(codes)

    @model_validator(mode="after")
    def tested(self):
        for values in (
            self.required_codes,
            self.excluded_codes,
            self.aliases,
            self.positive_codes,
            self.negative_codes,
        ):
            if not set(values) <= CODES or len(set(values)) != len(values):
                raise ValueError("Unknown or duplicate code")
        if self.reason_code not in CODES or set(self.required_codes) & set(self.excluded_codes):
            raise ValueError("Invalid applicability")
        if not self.matches(self.positive_codes) or self.matches(self.negative_codes):
            raise ValueError("Positive and exclusion tests must pass")
        return self


class ManualQuestion(ManualModel):
    code: str
    prompt: str = Field(min_length=1, max_length=350)
    source_id: str
    card_id: str | None = None


class ManualManifest(ManualModel):
    format_version: Literal["manual-v1", "workflow-v1"]
    label: str = Field(min_length=1, max_length=80)
    environment: Literal["fixture"]
    locale: Literal["vi"]
    editor_id: UUID
    reviewer_id: UUID
    expires_at: AwareDatetime
    sources: list[ManualSource] = Field(min_length=1, max_length=50)
    cards: list[ManualCard] = Field(min_length=1, max_length=100)
    questions: list[ManualQuestion] = Field(min_length=1, max_length=11)

    @field_validator("expires_at")
    @classmethod
    def utc(cls, value):
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def linked(self):
        if self.editor_id == self.reviewer_id:
            raise ValueError("Independent reviewer required")
        sources = {s.id for s in self.sources}
        cards = {c.id for c in self.cards}
        if len(sources) != len(self.sources) or len(cards) != len(self.cards):
            raise ValueError("Duplicate identifiers")
        if len({q.code for q in self.questions}) != len(self.questions):
            raise ValueError("Duplicate question")
        if any(c.source_id not in sources for c in self.cards):
            raise ValueError("Unknown source")
        if self.format_version == "workflow-v1":
            docs = {s.id: {d.document_id for d in (s.documents or [])} for s in self.sources}
            if any(c.document_id not in docs[c.source_id] for c in self.cards):
                raise ValueError("Unknown approved document")
        if any(
            q.source_id not in sources
            or q.code not in CODES
            or (q.card_id and q.card_id not in cards)
            for q in self.questions
        ):
            raise ValueError("Unknown question dependency")
        return self


class ManualMatchedCard(ManualModel):
    id: str
    version: int
    text: str
    source_id: str


class ManualKnowledgeView(ManualModel):
    request_id: UUID
    release_id: UUID | None
    question_bank_version: str
    label: str | None
    status: Literal["AVAILABLE", "PARTIAL", "FALLBACK"]
    reason: str | None
    matched_card: ManualMatchedCard | None
    aliases: list[str]
    match: Literal["MATCH", "NONE"]
    generated_at: datetime


class ManualReleaseItem(ManualModel):
    release_id: UUID
    label: str | None
    active: bool
    created_at: datetime
    expires_at: datetime
    status: Literal["AVAILABLE", "PARTIAL", "FALLBACK"]
    reason: str | None
    available_cards: int
    available_questions: int
    synthetic: Literal[True]


class ManualReleaseListing(ManualModel):
    items: list[ManualReleaseItem]
    truncated: bool
    generated_at: datetime
