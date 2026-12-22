"""Closed input for the first authorized Vee knowledge batch."""

from typing import Annotated, Literal
from uuid import UUID

from pydantic import AwareDatetime, Field, StrictBool, model_validator

from .api_models import Code, VeeData, Version

Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
ReleaseEnv = Literal["fixture", "research"]
CardCode = Literal["K35", "K39"]
RightsRef = Annotated[str, Field(min_length=1, max_length=160, pattern=r"^[A-Za-z0-9._:/-]+$")]


class VeeSourceRights(VeeData):
    source_id: Code
    version: Annotated[int, Field(strict=True, ge=1, le=2**31 - 1)]
    receipt_ref: RightsRef
    starts_at: AwareDatetime
    expires_at: AwareDatetime
    display: StrictBool = False
    research: StrictBool = False
    provider: StrictBool = False

    @model_validator(mode="after")
    def valid_window(self):
        if self.expires_at <= self.starts_at:
            raise ValueError("Source expiry must follow its start")
        return self


class VeeCardReleaseInput(VeeData):
    environment: ReleaseEnv
    cards: list[CardCode] = Field(min_length=1, max_length=2)
    source_rights: list[VeeSourceRights] = Field(min_length=2, max_length=12)

    @model_validator(mode="after")
    def unique_keys(self):
        if len(set(self.cards)) != len(self.cards):
            raise ValueError("Duplicate card")
        if len({row.source_id for row in self.source_rights}) != len(self.source_rights):
            raise ValueError("Duplicate source")
        return self


class VeeGrantReview(VeeData):
    release_id: UUID
    digest: Digest
    review_ref: RightsRef
    confirmed: StrictBool

    @model_validator(mode="after")
    def requires_confirmation(self):
        if not self.confirmed:
            raise ValueError("Independent review confirmation is required")
        return self


class VeeGrantActivation(VeeData):
    release_id: UUID
    digest: Digest
    expected_version: Version


class VeeGrantRevocation(VeeData):
    kind: Literal["CARD", "SOURCE", "RELEASE"]
    target: Annotated[str, Field(min_length=1, max_length=36, pattern=r"^[A-Za-z0-9_-]+$")]
    reason: Literal["SOURCE_WITHDRAWN", "INCORRECT_CONTENT", "EXPIRED"]


class VeeReleaseReceipt(VeeData):
    release_id: UUID
    digest: Digest
    version: Version
    environment: ReleaseEnv


class VeeReleaseForReview(VeeReleaseReceipt):
    editor_id: UUID
    reviewer_id: UUID | None
    created_at: AwareDatetime
    payload: dict[str, object]


class VeeRevocationReceipt(VeeData):
    event_id: UUID
    version: Literal[1] = 1
