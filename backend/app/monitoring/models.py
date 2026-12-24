from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator

OPS_MEDIA = "application/vnd.vetra.ops-v2+json"


class OpsModel(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True, allow_inf_nan=False)

    @field_validator("*")
    @classmethod
    def utc(cls, value):
        return value.astimezone(UTC) if isinstance(value, datetime) else value


class OpsFilters(OpsModel):
    after: AwareDatetime | None = Field(default=None, alias="from")
    before: AwareDatetime | None = None
    device: Literal["cpu", "cuda", "unknown"] | None = None
    model_id: UUID | None = None
    synthetic: bool = False
    workers: int | None = Field(default=None, ge=1, le=64)

    @model_validator(mode="after")
    def ordered(self):
        if self.after and self.before and self.after >= self.before:
            raise ValueError("Invalid observation window")
        return self


class OpsDistribution(OpsModel):
    n: int
    missing: int
    p50_ms: float | None
    p95_ms: float | None
    reason: str | None


class OpsCoverage(OpsModel):
    usable: int
    observed: int
    unobserved: int
    ratio: float | None
    reason: str | None


class OpsResourceGroup(OpsModel):
    environment: str
    device: Literal["cpu", "cuda", "unknown"]
    workers: int
    model_id: UUID | None
    latency: dict[Literal["wait", "process", "total"], OpsDistribution]
    ram_peak_bytes: int | None
    ram_reason: str | None
    vram_peak_bytes: int | None
    vram_reason: str | None


class OpsService(OpsModel):
    state: Literal["ALIVE", "STALE", "UNKNOWN"]
    observed_at: datetime | None
    live_instances: int
    expected_instances: int
    reason: str | None


class OpsModelRef(OpsModel):
    model_id: UUID
    model_version: str
    calibration_id: str | None


class OpsWindow(OpsModel):
    after: datetime = Field(alias="from")
    before: datetime
    device: str | None
    model_id: UUID | None
    synthetic: bool
    workers: int | None


class OpsOverview(OpsModel):
    schema_version: Literal["ops-v2"] = "ops-v2"
    generated_at: datetime
    as_of: datetime | None
    partial: bool
    missing_sources: list[str]
    missing_fields: dict[str, str]
    window: OpsWindow
    services: dict[Literal["api", "worker"], OpsService]
    counts: dict[str, int | None]
    denominators: dict[str, int]
    latency: dict[Literal["wait", "process", "total"], OpsDistribution]
    coverage: dict[Literal["visual", "audio", "sync"], OpsCoverage]
    groups: list[OpsResourceGroup]
    current_model: OpsModelRef | None
    candidate_model: OpsModelRef | None = None
    case_traces: list["OpsCaseTrace"]
    case_traces_truncated: bool
    truncated: bool = False


class OpsCaseTrace(OpsModel):
    case_ref: UUID
    trace_id: UUID
    opened_at: datetime
    state: str
    model_id: UUID
    has_timeout: bool


class OpsTracePins(OpsModel):
    model_id: UUID
    release_id: UUID | None
    calibration_id: str | None
    policy_id: str


class OpsTraceEvent(OpsModel):
    event_id: UUID
    kind: Literal[
        "ACCEPTED",
        "REJECTED",
        "DUPLICATE",
        "START",
        "COMPLETE",
        "ERROR",
        "TIMEOUT",
        "RETRY",
        "FINALIZE",
    ]
    stage: Literal["ADMISSION", "WORKER", "VERIFICATION"]
    observed_at: datetime
    duration_ms: int | None = None


class OpsTrace(OpsModel):
    schema_version: Literal["ops-v2"] = "ops-v2"
    trace_id: UUID
    case_ref: UUID | None
    synthetic: bool
    generated_at: datetime
    as_of: datetime | None
    partial: bool
    missing_sources: list[str]
    pins: OpsTracePins | None
    events: list[OpsTraceEvent]
    truncated: bool


VEE_MEDIA = "application/vnd.vetra.ops-v3+json"
Protocol = Literal["V2", "LEGACY", "NONE"]
SessionState = Literal["ACTIVE", "FINALIZED", "STOPPED"]
Action = Literal["VERIFY", "PAUSE", "NO_MATCH", "INSUFFICIENT"]
Availability = Literal["AVAILABLE", "NO_DATA", "PARTIAL", "UNAVAILABLE"]


class VeeFilters(OpsFilters):
    protocol: Protocol | None = None
    vee_state: SessionState | None = None


class StepContext(OpsModel):
    action: Action | None = None
    rule: str | None = Field(None, pattern=r"^R(0[1-9]|1[0-4])$")
    template: (
        Literal[
            "BASE_PAUSE",
            "BASE_VERIFY",
            "BASE_INSUFFICIENT",
            "BASE_NO_MATCH",
            "SHARED_STOP",
            "AUTH_NOW",
            "PAID_STOP",
            "APP_DONE",
            "MISMATCH_NOW",
            "PAY_NOW",
            "SOURCE_CHECK",
            "DENIAL",
            "PAID_VERIFY",
            "APP_REVIEW",
            "PAY_CHECK",
        ]
        | None
    ) = None
    rank: int | None = Field(None, ge=0)
    winner: bool | None = None
    attachment: Literal["PENDING", "ATTACHED", "UNAVAILABLE"] | None = None
    question_id: str | None = Field(None, pattern=r"^Q(0[1-9]|1[0-9])$")
    issue: int | None = Field(None, ge=0)
    active: bool | None = None
    asked: int | None = Field(None, ge=0, le=3)
    purpose: Literal["GUIDANCE", "PAUSE_EXTRA", "QUESTION_GATE", "EXPLAIN_GATE"] | None = None
    lookup: (
        Literal[
            "NOT_RUN",
            "MATCH",
            "HINT",
            "MISS",
            "REVOKED",
            "EXPIRED",
            "QUARANTINE",
            "UNAVAILABLE",
            "ERROR",
            "UNKNOWN",
        ]
        | None
    ) = None
    release: Literal["TEST_R8", "TEST_R7", "PUBLISHED", "EXPLAIN_PAY_V1"] | None = None
    cards: list[str] | None = Field(None, max_length=2)
    card_count: int | None = Field(None, ge=0, le=2)
    excluded: bool | None = None
    policy: Literal["VETRA_RISK_1.0"] | None = None
    result: Literal["NA", "BASE_ONLY", "EXACT", "RANGE", "CONFLICT"] | None = None
    mode: Literal["SHADOW", "DISABLED", "SIMULATION", "V2", "UNKNOWN"] | None = None
    operation_index: int | None = Field(None, ge=1)
    transition: bool | None = None

    @field_validator("cards")
    @classmethod
    def check_cards(cls, value):
        if value and any(code not in {f"K{i:02}" for i in range(1, 41)} for code in value):
            raise ValueError("Unknown card")
        return value


_STEP_FIELDS = {
    "SESSION": {"asked", "release", "mode"},
    "RULE": {"rule", "action", "rank", "template", "attachment", "winner", "transition"},
    "TECHNICAL": {"attachment"},
    "QUESTION": {"question_id", "issue", "active", "asked"},
    "KNOWLEDGE": {"purpose", "release", "lookup", "card_count", "cards", "excluded", "question_id"},
    "EXPLAIN": {"mode", "lookup"},
    "SHADOW": {"policy", "mode", "operation_index", "result"},
}


class VeeStep(OpsModel):
    kind: Literal["SESSION", "TECHNICAL", "RULE", "QUESTION", "KNOWLEDGE", "SHADOW", "EXPLAIN"]
    status: Literal["OK", "SKIPPED", "DEFERRED", "PENDING", "FALLBACK", "ERROR", "UNKNOWN"]
    reason: Literal[
        "STARTED",
        "RESUMED",
        "STOPPED",
        "FINALIZED",
        "REOPENED",
        "UPDATED",
        "RECORDED",
        "PENDING",
        "ATTACHED",
        "UNAVAILABLE",
        "ISSUED",
        "ANSWERED",
        "SKIPPED_BY_USER",
        "REPLACED",
        "RETRACTED",
        "PAUSE",
        "USER_STOP",
        "LIMIT_REACHED",
        "ALREADY_KNOWN",
        "CONFLICT",
        "CARD_GATE_CLOSED",
        "NO_ELIGIBLE_QUESTION",
        "PAUSE_FIRST",
        "PAUSE_SENT",
        "NOT_NEEDED",
        "PRIMARY_ELIGIBLE",
        "SPECIFIC_OVER_GENERIC",
        "ALLOWED_PAIR",
        "QUESTION_ONLY",
        "NEEDS_EVIDENCE",
        "NO_CARD",
        "CARD_BLOCKED",
        "SOURCE_BLOCKED",
        "RELEASE_BLOCKED",
        "DISABLED",
        "PIN_MISSING",
        "PIN_MISMATCH",
        "RIGHTS_DENIED",
        "READ_FAILED",
        "VALIDATION_FAILED",
        "LEGACY_UNOBSERVED",
        "SOURCE_UNAVAILABLE",
        "SAVED",
        "NOT_PINNED",
        "STALE",
        "ACCESS_OR_VERSION",
        "INVALID_OR_UNAVAILABLE",
        "FAILED",
        "AVAILABLE",
        "NOT_PILOT",
        "NOT_REQUESTED",
        "INELIGIBLE",
        "RESERVED",
        "DISPATCHED",
        "ACCEPTED",
        "RETURNED",
        "TIMEOUT",
        "INVALID_GROUNDING",
        "SCHEMA_INVALID",
        "ADAPTER_ERROR",
        "SOURCE_REVOKED",
        "STALE_REVISION",
        "ALREADY_RESERVED",
        "ALREADY_FINALIZED",
        "OPEN_QUESTION",
        "NOT_VERIFY",
        "MATCH",
        "REVOKED",
        "ERROR",
        "MISS",
        "HINT",
        "QUARANTINE",
        "EXPIRED",
        "OVERDUE",
        "CLOSED",
        "ELIGIBLE",
        "CARD_GATE_OPEN",
        "NOT_RUN",
    ]
    work_index: int | None = Field(None, ge=1)
    duration_ms: int | None = Field(None, ge=0)
    context: StepContext

    @model_validator(mode="after")
    def check_context(self):
        if self.context.model_dump(exclude_none=True).keys() - _STEP_FIELDS[self.kind]:
            raise ValueError("Unexpected fields for Vee step")
        return self


class VeeEvent(VeeStep):
    stage: Literal["VEE"] = "VEE"
    source: Literal["SESSION", "OBSERVATION", "SHADOW", "EXPLAIN"]
    event_id: UUID
    observed_at: datetime
    duration_reason: Literal["NOT_MEASURED"] | None
    version: int = Field(ge=0)
    revision: int | None = Field(ge=0)


class VeeCaseTrace(OpsCaseTrace):
    protocol: Protocol | None
    vee_state: SessionState | None


class VeeDigest(OpsModel):
    first_rule: str | None
    latest_rule: str | None
    pause_attachment: str | None
    questions: list[str] = Field(max_length=3)
    stop_reason: str | None
    deferred: bool
    lookup: str | None
    knowledge_reason: str | None
    cards: list[str] = Field(max_length=2)
    shadow_results: dict[str, int]
    explain_reason: str | None
    replayed: bool


class VeeSummary(OpsModel):
    digest: VeeDigest
    version: int
    revision: int | None
    state: SessionState
    asked: int
    finalizations: int | None
    attachment: str | None
    action: Action | None
    decision_at: datetime | None
    decision_version: int | None
    release: str | None
    risk_policy: str | None
    shadow_records: int | None
    explain: str | None
    profile: Literal["ENG03_44"] | None


class OpsTraceV3(OpsTrace):
    schema_version: Literal["ops-v3"] = "ops-v3"
    protocol: Protocol | None
    vee: VeeSummary | None
    events: list[OpsTraceEvent | VeeEvent]


class VeeRatio(OpsModel):
    numerator: int | None
    denominator: int | None
    ratio: float | None


class VeeCoverage(OpsModel):
    source: Literal["m15", "m17", "m18", "m19", "m17+m19"]
    observed_cases: int | None = Field(ge=0)
    expected_cases: int | None = Field(ge=0)
    complete: bool
    reason: str | None


class VeeMetrics(OpsModel):
    availability: Availability
    observed_through: datetime | None
    missing_sources: list[str]
    missing_fields: dict[str, str]
    runtime: dict[str, str]
    group_coverage: dict[str, VeeCoverage]
    modes: dict[str, dict[str, int] | None]
    coverage: dict[str, VeeRatio]
    sessions: int | None
    active: int | None
    stopped: int | None
    finalized_now: int | None
    finalizations: int | None
    finalized_cases: int | None
    never_finalized: int | None
    reopens: int | None
    questions: dict[str, int] | None
    decisions: dict[str, int] | None
    stop_reasons: dict[str, int] | None
    knowledge: dict[str, int] | None
    shadow: dict[str, int] | None
    explain: dict[str, int | None] | None
    latency: dict[str, OpsDistribution] | None


class OpsOverviewV3(OpsOverview):
    schema_version: Literal["ops-v3"] = "ops-v3"
    vee: VeeMetrics
    case_traces: list[VeeCaseTrace]
