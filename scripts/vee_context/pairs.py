"""Blind C04 inputs, per-purpose receipts and commitments. Never read gold in inference."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter
from datetime import UTC, datetime
from difflib import SequenceMatcher
from pathlib import Path

from backend.app.vee.context_vi import SUPPORTED, sensitive

ROOT = Path("artifacts/vee-context")
SEED = 28122026
STAGES = ("single", "multiple", "joint", "no_card")
CONTROLS = {"wrong_claim", "revoked", "outside", "pause", "ambiguous", "rule"}
PURPOSES = {"local", "index", "embed", "generate", "display"}
RIGHTS = {"revision", "origin", "grants", "expires", "provider", "synthetic"}
ID = re.compile("[0-9a-f]{16}")
HEXDIGEST = re.compile("[0-9a-f]{64}")
NAME = re.compile("[a-z][a-z0-9-]{2,47}")
OPERATIONS = {"AUTH", "PAY", "FIRST", "INSTALL_REQUEST", "SCREEN_REQUEST"}
ACTIONS = {"PAUSE", "VERIFY", "NO_MATCH", "INSUFFICIENT"}


def dump(obj):
    return json.dumps(
        obj, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")


def digest(obj):
    return hashlib.sha256(dump(obj)).hexdigest()


def exclusive(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as file:
        file.write(dump(value) + b"\n")


def _unique(items):
    out = dict(items)
    if len(items) != len(out):
        raise ValueError("DUPLICATE_KEY")
    return out


def read(path):
    item = json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=_unique)
    dump(item)  # reject nonfinite numbers and unpaired surrogate codepoints
    return item


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def exact(obj, fields):
    require(isinstance(obj, dict) and obj.keys() == set(fields), "UNEXPECTED_FIELDS")


def fold(s):
    line = unicodedata.normalize("NFKD", s.casefold().replace("đ", "d"))
    return " ".join(
        re.findall(
            r"[^\W_]+", "".join(c for c in line if unicodedata.category(c) != "Mn")
        )
    )


def fingerprint(s):
    return digest(fold(s))


def check_groups(records):
    """Shared source, person, template, translation or normalized text joins components."""
    seen = {}
    prior = []
    for row in records:
        s = row["split"]
        line = fold(row["text"])
        keys = [row["family"], *row["groups"], fingerprint(line)]
        require(
            s in {"dev", "pilot", "test", "old"}
            and all(keys)
            and line
            and row["groups"],
            "EMPTY_GROUP",
        )
        for key in keys:
            require(seen.setdefault(key, s) == s, "SPLIT_LEAK")
        # Same lexical template across partitions: quarantine instead of guessing.
        for other, part in prior:
            if part == s or min(len(line), len(other)) < 14:
                continue
            if 2 * min(len(line), len(other)) >= 0.9 * (len(line) + len(other)):
                matcher = SequenceMatcher(None, other, line, autojunk=False)
                if matcher.quick_ratio() >= 0.90 and matcher.ratio() >= 0.90:
                    raise ValueError("POSSIBLE_NEAR_DUPLICATE")
        prior.append((line, s))


def check_matrix(rows):
    categories = Counter(k for k, _ in rows)
    require(
        len(rows) == 24
        and {k: categories[k] for k in STAGES}
        == dict(zip(STAGES, (2, 4, 2, 4), strict=True))
        and set(categories) == set(STAGES) | CONTROLS,
        "INCOMPLETE_MATRIX",
    )
    for k, n in rows:
        require(
            type(n) is int
            and n >= 0
            and (
                (k == "single" and n == 1)
                or (k == "multiple" and n >= 2)
                or (k == "joint" and n >= 3)
                or (k == "no_card" and n == 0)
                or k in CONTROLS
            ),
            "CANDIDATE_MISMATCH",
        )
    return dict(categories)


def kappa(left, right):
    require(len(left) == len(right), "RATER_MISMATCH")
    n = len(left)
    if not n:
        return None
    a, b = Counter(left), Counter(right)
    chance = sum(a[k] * b[k] for k in a)
    agree = sum(x == y for x, y in zip(left, right, strict=True))
    return (agree * n - chance) / (n * n - chance) if chance < n * n else None


def rights(policy, purpose, when=None):
    exact(policy, RIGHTS)
    when = when or datetime.now(UTC)
    require(
        purpose in PURPOSES
        and purpose in policy["grants"]
        and set(policy["grants"]) <= PURPOSES
        and policy["revision"]
        and policy["synthetic"] is True
        and policy["origin"] == "ORIGINAL_SYNTHETIC"
        and (purpose not in {"generate", "embed"} or policy["provider"] == "gemini")
        and datetime.fromisoformat(policy["expires"]) > when,
        "RIGHTS_DENIED",
    )


def safe_text(s):
    require(
        isinstance(s, str)
        and 1 <= len(s.strip()) <= 512
        and s == unicodedata.normalize("NFC", s)
        and not sensitive(s)
        and not re.search(
            r"(?i)(?:https?[:/]|www\.|@|(?:\d[. -]*){4}|TEST_R8|<|>|[\\/])", s
        )
        and not any(unicodedata.category(c).startswith("C") for c in s),
        "UNSAFE_INPUT",
    )
    return s


def blind(frame, mode):
    """Exactly one turn. No ID, split, future probe, label, case flag or history."""
    exact(frame, {"utterance", "targets"})
    safe_text(frame["utterance"])
    require(
        mode in {"M0", "M1", "M2", "G1"}
        and type(frame["targets"]) is list
        and len(frame["targets"]) <= 8,
        "BAD_WINDOW",
    )
    result = []
    from backend.app.vee.bundle import load_bundle

    rows = {
        r["id"]: {o["code"] for o in r["options"]} - {"PARTIAL"}
        for r in load_bundle().questions
    }
    last = max(
        (i for i, t in enumerate(frame["targets"]) if t["current"] is not None),
        default=-1,
    )
    for i, t in enumerate(frame["targets"]):
        exact(t, {"index", "question", "operation", "current", "options", "allowed"})
        code = t["current"]
        q = t["question"]
        require(
            type(t["index"]) is int
            and i == t["index"]
            and q in SUPPORTED
            and (t["operation"] in OPERATIONS if q == "Q11" else t["operation"] is None)
            and t["options"]
            and set(t["options"]) <= rows[q]
            and len(set(t["options"])) == len(t["options"])
            and (code is None or code in t["options"])
            and t["allowed"]
            == (["ANSWER"] if code is None else ["REPLACE", "RETRACT"]),
            "INVALID_TARGET",
        )
        result.append(
            t
            | {
                "current": None
                if mode == "M0" or (mode == "M1" and i != last)
                else code
            }
        )
    return {"utterance": frame["utterance"], "targets": result}


def validate_rows(rows, old=()):
    ids = set()
    records = list(old)
    for row in rows:
        exact(row, {"id", "family", "groups", "split", "prefix", "delta", "probe"})
        for name in ("id", "family"):
            require(ID.fullmatch(row[name]) and row[name] not in ids, "DUPLICATE_PAIR")
            ids.add(row[name])
        require(
            len(row["delta"]) == 2 and row["delta"][0] != row["delta"][1],
            "INVALID_PAIR",
        )
        require(all(ID.fullmatch(g) for g in row["groups"]), "UNBLINDED_GROUP")
        exact(row["prefix"], {"profile", "steps"})
        for text in [*row["delta"], row["probe"]]:
            safe_text(text)
            records.append(dict(row, text=text))
    check_groups(records)


def adjudicate(first, second, tie, ids):
    require(set(first) == set(second) == set(ids), "RATINGS_INCOMPLETE")
    require(
        set(tie) == {k for k in ids if first[k] != second[k]}
        and set(first.values()) | set(second.values()) | set(tie.values()) <= ACTIONS,
        "UNRESOLVED",
    )
    return {k: tie.get(k, first[k]) for k in ids}, kappa(
        [first[k] for k in ids], [second[k] for k in ids]
    )


def implementation():
    files = list(Path(__file__).parent.glob("*.py")) + list(
        Path("backend/app/vee").glob("*.py")
    )
    return digest(
        {
            f.name + ("/engine" if f.parent.name == "vee" else "/lab"): hashlib.sha256(
                f.read_text(encoding="utf8").encode()
            ).hexdigest()
            for f in files
            if not f.name.startswith("test_")
        }
    )


def historical():
    """Only compare at home. None of the regression/library content is an export grant."""
    from backend.tests.fixtures.vee_context_cases import CASES, PROBE
    from scripts.vee_rag_eval import corpus

    texts = [PROBE]
    for c in CASES.values():
        texts.extend([c.a[0], c.b[0]])
    texts.extend(q["text"] for q in corpus()[1])
    for name in ("queries", "transfer", "audit", "coverage", "short"):
        texts.extend(q["text"] for q in read(Path("scripts/vee_v1", name + ".json")))

    def collect(x):
        if isinstance(x, list):
            for item in x:
                collect(item)
        elif isinstance(x, dict):
            for item in x.values():
                collect(item)
        elif isinstance(x, str) and len(x) > 8:
            texts.append(x)

    collect(read("specs/agent/007-agent-evaluation/samples/blind_inputs.json"))
    for name in ("guide", "situations", "supplement"):
        collect(read(Path("scripts/vee_v1", name + ".json")))
    for path in Path("backend/tests").glob("test_vee*.py"):
        import ast

        texts.extend(
            n.value
            for n in ast.walk(ast.parse(path.read_text(encoding="utf8")))
            if isinstance(n, ast.Constant)
            and type(n.value) is str
            and 10 <= len(n.value) <= 512
            and len(n.value.split()) > 2
            and "\n" not in n.value
            and fold(n.value)
        )
    return [
        {"split": "old", "family": "old", "groups": ["old"], "text": t}
        for t in sorted(set(texts))
        if fold(t)
    ]


def verify_commitment(path, manifest):
    manifest_path = Path(path).resolve()
    require(
        manifest_path.is_relative_to(ROOT.resolve())
        and manifest_path.name == "manifest.json",
        "WRONG_ROOT",
    )
    exact(
        manifest,
        {
            "release",
            "lane",
            "inputs",
            "gold",
            "rating",
            "rights",
            "kappa",
            "status",
            "previous",
            "budget",
            "generation",
            "embedding",
            "allow",
            "source",
            "corpus",
            "config",
        },
    )
    require(
        NAME.fullmatch(manifest["release"]) and manifest["lane"] in ("local", "gemini"),
        "PLAN",
    )
    require(manifest["status"] in ("PILOT", "INDEPENDENT"), "UNREGISTERED")
    rights(manifest["rights"], "local")
    inputs = read(manifest_path.parent / "inputs.json")
    require(digest(inputs) == manifest["inputs"], "INPUT_CHANGE")
    require(
        all(HEXDIGEST.fullmatch(manifest[k]) for k in ("previous", "config", "gold")),
        "NO_PIN",
    )
    if manifest["status"] == "INDEPENDENT":
        require(
            HEXDIGEST.fullmatch(manifest["rating"])
            and manifest["kappa"] is not None
            and manifest["kappa"] >= 0.8,
            "UNREVIEWED",
        )
    if manifest["lane"] == "local":
        require(len(inputs) <= 12 or manifest["status"] == "INDEPENDENT", "PILOT_LIMIT")
        validate_rows(inputs)
    return inputs


def previous_runs():
    tags = {}
    for folder in ("vee-v1", "vee-gemini"):
        for p in sorted(Path("artifacts", folder, "runs").glob("*")):
            if not p.is_dir():
                continue
            tags[p.name] = digest(
                {
                    x.relative_to(p).as_posix(): hashlib.sha256(
                        x.read_bytes()
                    ).hexdigest()
                    for x in sorted(p.rglob("*"))
                    if x.is_file()
                }
            )
    return tags
