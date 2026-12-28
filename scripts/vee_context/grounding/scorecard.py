"""T007-8. One scorecard per reporting group, manifest, run and cohort."""

import math
import re
from pathlib import Path

from jsonschema import Draft202012Validator

from ..pairs import HEXDIGEST, read, require
from .audit import BASE, CANDIDATE

SPECS = Path("specs/agent")
REVIEW = SPECS / "007-agent-evaluation"
SCHEMA = REVIEW / "contracts/scorecard.schema.json"
EXAMPLE = REVIEW / "samples/scorecard.json"
RUN_ID = "ATELIER_SET_DEV"
GROUP = "ATELIER"


def catalogue():
    schema = read(SCHEMA)
    metrics = re.findall(
        r"^\| (M00\d-\d\d) \|",
        (SPECS / "metrics.md").read_text(encoding="utf8"),
        re.MULTILINE,
    )
    require(len(set(metrics)) == len(metrics) == 73, "BAD_CATALOGUE")
    for section in schema["properties"]["items"]["items"]["oneOf"]:
        require(
            sorted(section["properties"]["metric"]["enum"]) == sorted(metrics),
            "SCHEMA_DRIFT",
        )
    return Draft202012Validator(schema), set(metrics)


def validate(cards, registry):
    """The caller supplies the trusted (cohort, group, run) -> manifest pins separately."""
    validator, metrics = catalogue()
    seen = set()
    reports = set()
    for group, card in cards:
        validator.validate(card)
        require(
            isinstance(group, str) and re.fullmatch("[A-Z][A-Z0-9_]*", group), "GROUP"
        )
        rows = card["items"]
        require({r["metric"] for r in rows} == metrics, "MISSING_METRIC")
        require(len({r["id"] for r in rows}) == len(rows), "DUPLICATE_ID")
        keys = {(r["cohort"], group, r["run_id"]) for r in rows}
        require(len(keys) == 1, "MIXED_COHORT_OR_RUN")
        identity = keys.pop()
        pin = registry.get(identity)
        require(identity not in reports, "DUPLICATE_REPORT")
        reports.add(identity)
        require(
            isinstance(pin, str)
            and HEXDIGEST.fullmatch(pin)
            and identity[-1]
            and identity[-1].strip(),
            "NO_REGISTRATION",
        )
        for r in rows:
            require(r["manifest_sha256"] == pin, "WRONG_MANIFEST")
            key = (*identity, r["metric"], r["component"])
            require(key not in seen, "DUPLICATE_METRIC")
            seen.add(key)
            if r["status"] != "MEASURED":
                require(r["missing_reason"].strip(), "MISSING_REASON")
                continue
            n, d, v = r["numerator"], r["denominator"], r["value"]
            require(math.isfinite(v) and (n is None or math.isfinite(n)), "BAD_VALUE")
            unit = r["unit"].strip().lower()
            require(unit, "NO_UNIT")
            if unit in {"ratio", "fraction", "proportion", "percent", "%", "rate"}:
                scale = 100 if unit in {"percent", "%"} else 1
                require(
                    n is not None and 0 <= n <= d and math.isclose(v, n * scale / d),
                    "BAD_RATE",
                )
            interval = r["ci95"]
            if interval:
                low, high = interval
                require(
                    math.isfinite(low) and math.isfinite(high) and low <= high,
                    "BAD_INTERVAL",
                )
    require(reports and reports == registry.keys(), "INCOMPLETE_REPORTS")
    return len(seen)


def export(result):
    require(result["cohort"] == "DEV_ONLY", "NOT_DEV")
    card = read(EXAMPLE)
    registered = ("DEV_ONLY", GROUP, RUN_ID)
    pin = result["manifest"]
    pending = []
    for r in card["items"]:
        r.update(run_id=RUN_ID, manifest_sha256=pin, cohort="DEV_ONLY")
        if r["metric"] == "M005-01":
            for name, method in (("RRF", BASE + "/R4"), ("SET", CANDIDATE)):
                for label, field in (
                    ("PRECISION", "source_precision"),
                    ("RECALL", "all_required"),
                ):
                    m = result["rank"][method][field]
                    code = name + "_" + label
                    entry = r | {"id": "M005_01_" + code, "component": code}
                    if m["d"]:
                        entry.update(
                            status="MEASURED",
                            numerator=m["n"],
                            denominator=m["d"],
                            value=m["value"],
                            unit="ratio",
                            ci95=m["ci95"],
                            missing_reason=None,
                        )
                    else:
                        entry.update(
                            status="BLOCKED",
                            missing_reason="Không có quan sát đủ điều kiện.",
                        )
                    pending.append(entry)
            continue
        if r["metric"] in {
            "M001-06",
            "M001-07",
            "M001-08",
            "M004-05",
            "M006-03",
            "M007-01",
            "M007-02",
            "M007-03",
        }:
            r.update(
                status="BLOCKED",
                missing_reason="Thiếu nhãn độc lập hoặc phiếu người xem có quyền.",
            )
        else:
            r.update(
                status="NOT_RUN",
                missing_reason="Ngoài phép so sánh truy hồi trên kho bài tập.",
            )
        pending.append(r)
    card["items"] = pending
    validate([(GROUP, card)], {registered: pin})
    return card
