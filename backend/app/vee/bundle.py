"""Load the reviewed rules, question wording and response templates together."""

import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType

SPEC_ROOT = Path(__file__).resolve().parents[3] / "specs" / "agent"
PROFILE = "ENG03_44"


def read_rows(module, name):
    path = SPEC_ROOT / module / "samples" / (name + ".json")
    package = json.loads(path.read_text(encoding="utf-8"))
    if package.get("kind") != name or package.get("format") != "vee-review/0.4":
        raise ValueError(f"Unsupported Vee data package: {name}")
    return package["items"]


@dataclass(frozen=True)
class Bundle:
    digest: str
    rules: tuple
    questions: tuple
    templates: dict


def freeze(value):
    if isinstance(value, dict):
        return MappingProxyType({key: freeze(item) for key, item in value.items()})
    if isinstance(value, list):
        return tuple(map(freeze, value))
    return value


@lru_cache(maxsize=1)
def load_bundle():
    rules = read_rows("003-agent-rule-base", "rules")
    questions = read_rows("004-agent-question-bank", "questions")
    overrides = read_rows("004-agent-question-bank", "questions44")
    templates = read_rows("006-agent-response-templates", "templates")
    by_id = {row["id"]: row for row in questions}
    labels = {"YES": "Có", "NO": "Không", "UNKNOWN": "Chưa rõ"}
    for row in overrides:
        target = row["yes"] if row["id"] == "Q04" else row["scope"]
        by_id[row["id"]] = {
            **row,
            "target": target,
            "context_key": None,
            "mode": "ACTIVE",
            "any": [],
            "card_gates": [],
            "min_choices": 1,
            "max_choices": 1,
            "exclusive": [],
            "options": [
                {
                    "code": code,
                    "label": labels[code],
                    "fact": {"event": row["yes"], "value": code},
                    "context": None,
                    "signal": None,
                }
                for code in row["options"]
            ],
        }
    if len(rules) != 14 or len(by_id) != 18:
        raise ValueError("Incomplete ENG03 4.4 bundle")
    if not {f"BASE_{action}" for action in ("PAUSE", "VERIFY", "INSUFFICIENT", "NO_MATCH")} <= {
        row["id"] for row in templates
    }:
        raise ValueError("Missing local fallback")
    digest = hashlib.sha256(
        json.dumps([PROFILE, rules, questions, overrides, templates], sort_keys=True).encode()
    ).hexdigest()
    return Bundle(
        digest,
        freeze(sorted(rules, key=lambda row: row["rank"])),
        freeze(sorted(by_id.values(), key=lambda row: (row["rank"], row["id"]))),
        freeze({row["id"]: row for row in templates}),
    )
