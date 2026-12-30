"""Closed contracts for Vee v2; separate from the frozen ENG03 verification API."""

import unicodedata
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, field_validator, model_validator

from ..inference.result import TechnicalWire

Version = Annotated[int, Field(strict=True, ge=0, le=2**63 - 1)]
Action = Literal["PAUSE", "VERIFY", "INSUFFICIENT", "NO_MATCH"]
Operation = Literal["AUTH", "PAY", "FIRST", "INSTALL_REQUEST", "SCREEN_REQUEST"]
Code = Annotated[str, Field(min_length=1, max_length=40, pattern=r"^[A-Z][A-Z0-9_]*$")]


class VeeData(BaseModel):
    model_config = ConfigDict(extra="forbid")


class VeeStart(VeeData):
    # Opens a question about a user's concern. The topic itself asserts no positive fact.
    topic: Literal["AUTH", "PAYMENT", "INSTALL", "SCREEN"] | None = None


class VeeCommand(VeeData):
    expected_version: Version
    client_event_id: UUID
    bundle_digest: Annotated[str, Field(pattern="^[a-f0-9]{64}$")]


Binding = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]


class VeeAnswerInput(VeeCommand):
    binding: Binding | None = None
    op: Literal["answer", "replace"]
    issue: Version
    selections: list[Code] = Field(min_length=1, max_length=5)


class VeeContextInput(VeeCommand):
    op: Literal["open_context"]
    question_id: Literal["Q07", "Q11"]
    action_ref: Code
    operation: Operation | None = None


class VeeRetractInput(VeeCommand):
    binding: Binding | None = None
    op: Literal["retract"]
    issue: Version


class VeeStateInput(VeeCommand):
    op: Literal["stop", "reopen"]


ExplainScenario = Literal["SUCCESS", "BAD_GROUNDING", "TIMEOUT"]


class VeeFinalizeInput(VeeCommand):
    op: Literal["finalize"]
    explain: ExplainScenario | None = None


VeeCommandInput = Annotated[
    VeeAnswerInput | VeeContextInput | VeeRetractInput | VeeStateInput | VeeFinalizeInput,
    Field(discriminator="op"),
]


class VeeLegacyTechnical(VeeData):
    mode: Literal["B1", "B2", "B3", "NONE"]
    status: Literal["OK", "DEGRADED", "ABSTAIN"]
    p1: FiniteFloat | None = Field(ge=0, le=1)
    strategy: str | None
    model_version: str
    preprocess_version: str
    calibration_version: str | None
    reason: str | None


class VeeTechnical(VeeData):
    attachment: Literal["PENDING", "UNAVAILABLE", "ATTACHED"]
    job_state: str
    simulated: bool
    bundle_id: UUID
    committed_at: datetime | None
    detail: Literal["SNAPSHOT", "LEGACY"] | None
    reason: str | None
    result: TechnicalWire | VeeLegacyTechnical | None


class VeeOption(VeeData):
    code: str
    label: str


class VeeQuestion(VeeData):
    issue: Version
    action_ref: str
    question_id: str
    active: bool
    prompt: str
    reason: str
    help: str
    min_choices: int
    max_choices: int
    exclusive: list[str]
    options: list[VeeOption]


class VeeAdvice(VeeData):
    action_ref: str
    action: Action
    rule: str
    template: str
    text: str


class VeeContextOption(VeeData):
    question_id: Literal["Q07", "Q11"]
    action_ref: str
    operation: Operation | None
    label: str


class VeeAcceptedAnswer(VeeData):
    issue: Version
    question_id: str
    action_ref: str
    selections: list[str]
    edit_question: VeeQuestion | None


class VeeKnowledgeCard(VeeData):
    id: Annotated[str, Field(pattern=r"^K[0-9]{2}$")]
    version: Annotated[int, Field(ge=1)]
    title: str
    guidance: str


class VeeSampleReference(VeeData):
    id: Code
    publisher: str
    title: str
    url: Annotated[str, Field(pattern=r"^https://[A-Za-z0-9.-]+(?:[/?#][^\s\\]*)?$")]


class VeeSampleCard(VeeKnowledgeCard):
    references: list[VeeSampleReference] = Field(min_length=1)


class VeeSampleKnowledge(VeeData):
    release: Literal["TEST_R8"]
    simulated: Literal[True] = True
    cards: list[VeeSampleCard] = Field(min_length=1, max_length=2)


class VeeKnowledgeCitation(VeeData):
    id: Code
    version: Annotated[int, Field(ge=1)]
    publisher: str
    title: str
    locator: str


class VeePublishedCard(VeeKnowledgeCard):
    citations: list[VeeKnowledgeCitation] = Field(min_length=2, max_length=12)


class VeePublishedKnowledge(VeeData):
    release: UUID
    simulated: Literal[False]
    cards: list[VeePublishedCard] = Field(min_length=1, max_length=1)


class VeeExplainAvailable(VeeData):
    status: Literal["AVAILABLE"]


class VeeExplainPending(VeeData):
    status: Literal["PENDING"]


class VeeExplainReady(VeeData):
    status: Literal["READY"]
    sentences: list[Annotated[str, Field(min_length=1, max_length=200)]] = Field(
        min_length=1, max_length=3
    )


class VeeExplainFallback(VeeData):
    status: Literal["FALLBACK"]
    reason: Literal[
        "TIMEOUT",
        "SCHEMA_INVALID",
        "INVALID_GROUNDING",
        "SOURCE_REVOKED",
        "STALE_REVISION",
        "DISABLED",
        "ADAPTER_ERROR",
    ]


VeeExplain = Annotated[
    VeeExplainAvailable | VeeExplainPending | VeeExplainReady | VeeExplainFallback,
    Field(discriminator="status"),
]


class VeeContextFact(VeeData):
    source: Literal["DIRECT", "SELF_REPORT"]
    issue: Version | None
    action_ref: Code
    operation: Operation | None
    label: str
    value: str
    editable: bool


class VeeMemoryView(VeeData):
    profile: Literal["CONTEXT_V2"]
    revision: Version
    binding: Binding
    facts: list[VeeContextFact]
    missing_progress: list[str]


class VeePreviewBase(VeeData):
    expected_version: Version
    bundle_digest: Binding
    binding: Binding


class VeeTextPreview(VeePreviewBase):
    mode: Literal["TEXT"]
    text: str = Field(min_length=1, max_length=2048, repr=False)
    issue: Version | None = None

    @field_validator("text")
    @classmethod
    def bounded_text(cls, value):
        normalized = unicodedata.normalize("NFC", value)
        if (
            not normalized.strip()
            or len(normalized) > 512
            or any(unicodedata.category(c) in {"Cc", "Cf", "Cs"} for c in normalized)
            or len(value.encode("utf-8")) > 2048
        ):
            raise ValueError("Invalid preview")
        return normalized


class VeeChoicePreview(VeePreviewBase):
    mode: Literal["CHOICE"]
    issue: Version
    op: Literal["answer", "replace", "retract"]
    selections: list[Code] | None = Field(default=None, min_length=1, max_length=5)

    @model_validator(mode="after")
    def validate_choices(self):
        if self.op == "retract":
            if "selections" in self.model_fields_set:
                raise ValueError("Retract has no selection")
        elif not self.selections:
            raise ValueError("Missing selection")
        return self


VeePreviewInput = Annotated[VeeTextPreview | VeeChoicePreview, Field(discriminator="mode")]


class VeeImpact(VeeData):
    remove: list[Code]
    keep: list[Code]
    progress_after: Code | None
    removed_facts: list[str]
    kept_facts: list[str]
    before: str | None
    after: str
    closes_progress: bool


class VeePreviewResult(VeeData):
    decision: Literal["SUGGEST", "CHOOSE", "READ_ONLY", "BLOCK"]
    intent: Literal["ANSWER", "REPLACE", "RETRACT", "FOLLOW_UP", "NONE"]
    reason: Literal[
        "EXPLICIT",
        "UNIQUE_REFERENCE",
        "AMBIGUOUS_TARGET",
        "AMBIGUOUS_VALUE",
        "MULTIPLE_CHANGES",
        "OTHER_ACTOR",
        "QUOTED_ONLY",
        "HYPOTHETICAL",
        "NO_ELIGIBLE_TARGET",
        "UNSUPPORTED",
        "FOLLOW_UP",
        "SENSITIVE",
        "STALE",
        "UNAVAILABLE",
        "INVALID_OUTPUT",
    ]
    issue: Version | None = None
    selections: list[Code] = Field(default_factory=list)
    version: Version
    binding: Binding
    impact: VeeImpact | None = None
    spans: list[tuple[Version, Version]] = Field(default_factory=list, max_length=4)


class VeeRagChoice(VeeData):
    code: Code
    text: str = Field(min_length=1, max_length=256)


class VeeRagOffer(VeeData):
    mode: Literal["TEST", "GEMINI"] = "TEST"
    release: Binding
    stage: Literal["NOT_STARTED", "PREPARING", "DONE"]
    interface: str = Field(min_length=1, max_length=80)
    questions: list[VeeRagChoice] = Field(max_length=24)


class VeeRagInput(VeePreviewBase):
    release: Binding
    code: Code


class VeeRagSource(VeeData):
    reference: str = Field(pattern="^[a-f0-9]{12}$")
    title: str = Field(min_length=1, max_length=160)
    excerpt: str = Field(min_length=1, max_length=400)


class VeeRagAnswer(VeeData):
    version: Version
    binding: Binding
    release: Binding
    code: Code
    status: Literal["GROUNDED", "ABSTAIN", "FALLBACK"]
    reason: Literal["SUPPORTED", "NO_SUPPORT", "TIMEOUT", "UNAVAILABLE", "STALE"]
    sources: list[VeeRagSource] = Field(max_length=3)

    @model_validator(mode="after")
    def complete(self):
        if (self.status == "GROUNDED") != bool(self.sources):
            raise ValueError("Missing or unexpected sources")
        if self.status != {
            "SUPPORTED": "GROUNDED",
            "NO_SUPPORT": "ABSTAIN",
        }.get(self.reason, "FALLBACK"):
            raise ValueError("Unexpected reason")
        if len({s.reference for s in self.sources}) != len(self.sources):
            raise ValueError("Duplicate reference")
        return self


class VeeSessionView(VeeData):
    rag: VeeRagOffer | None = Field(default=None, exclude_if=lambda v: v is None)
    context: VeeMemoryView | None = Field(default=None, exclude_if=lambda v: v is None)
    request_id: UUID
    profile: Literal["ENG03_44"]
    bundle_digest: str
    version: Version
    accepted_version: Version | None
    state: Literal["ACTIVE", "STOPPED", "FINALIZED"]
    asked_count: Annotated[int, Field(ge=0, le=3)]
    technical: VeeTechnical
    knowledge_deferred: bool = False
    knowledge: VeeSampleKnowledge | VeePublishedKnowledge | None = None
    explanation: VeeExplain | None = None
    decision: VeeAdvice
    decisions: list[VeeAdvice]
    question: VeeQuestion | None
    context_options: list[VeeContextOption]
    source_hint: str | None = None
    answers: list[VeeAcceptedAnswer]
