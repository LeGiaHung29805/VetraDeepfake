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
