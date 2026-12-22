"""Closed input and output for the local EXPLAIN adapter."""

import asyncio
import json
from typing import Literal

from pydantic import Field, ValidationError

from .api_models import VeeData

PHRASES = {
    "PAY_IN_VIDEO": "Trong video có lời nhờ thanh toán.",
    "USER_CONTACT_CONFIRMED": (
        "Bạn cho biết đã liên hệ qua kênh quen thuộc và nhận được xác nhận."
    ),
}


class Clause(VeeData):
    ref: Literal["E1", "U1"]
    kind: Literal["OBSERVED", "CONFIRMED"]
    meaning: Literal["PAY", "CHECK_CONFIRMED"]
    allowed_variants: list[Literal["PAY_IN_VIDEO", "USER_CONTACT_CONFIRMED"]] = Field(
        min_length=1, max_length=2
    )


class ExplainRequest(VeeData):
    action: Literal["VERIFY"] = "VERIFY"
    clauses: list[Clause] = Field(min_length=2, max_length=6)


class Line(VeeData):
    variant_id: Literal["PAY_IN_VIDEO", "USER_CONTACT_CONFIRMED"]
    refs: list[Literal["E1", "U1"]] = Field(min_length=1, max_length=3)


class ExplainOutput(VeeData):
    sentences: list[Line] = Field(min_length=1, max_length=3)


def payload():
    return ExplainRequest(
        clauses=[
            Clause(ref="E1", kind="OBSERVED", meaning="PAY", allowed_variants=["PAY_IN_VIDEO"]),
            Clause(
                ref="U1",
                kind="CONFIRMED",
                meaning="CHECK_CONFIRMED",
                allowed_variants=["USER_CONTACT_CONFIRMED"],
            ),
        ]
    )


async def generate(data, scenario):
    """Deterministic fixture. Only bounded sleeps and in-process data are used."""
    await asyncio.sleep(5 if scenario == "TIMEOUT" else 0.35)
    sentences = [
        {"variant_id": item.allowed_variants[0], "refs": [item.ref]} for item in data.clauses
    ]
    if scenario == "BAD_GROUNDING":
        sentences[0]["refs"] = ["U1"]
    return json.dumps({"sentences": sentences})


def _distinct_keys(pairs):
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("Duplicate key")
    return dict(pairs)


def validate(data, raw):
    if len(raw.encode("utf-8")) > 2048:
        return None, "SCHEMA_INVALID"
    try:
        output = ExplainOutput.model_validate(json.loads(raw, object_pairs_hook=_distinct_keys))
    except (ValueError, ValidationError, RecursionError):
        return None, "SCHEMA_INVALID"
    expected = {clause.ref: clause.allowed_variants for clause in data.clauses}
    seen = set()
    variants = []
    for line in output.sentences:
        if len(line.refs) != 1:
            return None, "INVALID_GROUNDING"
        ref = line.refs[0]
        if ref in seen or line.variant_id not in expected.get(ref, ()):
            return None, "INVALID_GROUNDING"
        seen.add(ref)
        variants.append(line.variant_id)
    if seen != expected.keys():
        return None, "INVALID_GROUNDING"
    return variants, None
