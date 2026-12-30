"""One fixed, paired development release. Public code contains only commitments."""

import hashlib
from collections import Counter
from pathlib import Path
from random import Random

from ..experiment import write_once
from ..lite import runner as lite_digest
from ..lite import snapshot
from ..lite.client import MODEL, TERMS, VERSION, hold, wire
from ..pairs import (
    ID,
    ROOT,
    SEED,
    blind,
    check_groups,
    digest,
    fingerprint,
    historical,
    implementation,
    previous_runs,
    read,
    require,
    rights,
)
from .methods import BASE, NEW, local, request

RUN = "ctx-fu-261228-dev01"
HOME = ROOT / "fu-dev-01"
LABELS = ROOT / "referee" / HOME.name / "gold.json"
INPUTS = "19fd7e918d75f59155176f3f2bb548993c284ee7ca95d3ba180228a85a031e90"
GOLD = "46f9e2672150ebc43cbae0ea938ef65de69ad3589caba533b50af0c5a459ab15"
ANCHORS = {
    "ctx-c05-261228-a": "dcad6400d7330c66541162f2108cd8ed7ff76fd922cfdf3d153633b3d3fe5845",
    "ctx-c05-261228-a-lite": "c6b7dd8d700564700c0e030726dd5ccb2f1f195681e95d7fc26032add9a58a14",
}
OLD = "ce4f77518db612170095f54595022cb71de2e17dbc4fad820498adc3d0e3a8f9"
POLICY = {
    "revision": HOME.name,
    "origin": "ORIGINAL_SYNTHETIC",
    "synthetic": True,
    "provider": "gemini",
    "grants": ["local", "generate"],
    "expires": "2026-12-31T23:59:59+00:00",
}
LIMIT = 72
PROFILE = TERMS | {
    "max_calls": LIMIT,
    "list_max_micro_usd": 500_000,
    "model": MODEL,
    "version": VERSION,
}


def code():
    return digest(
        [
            implementation(),
            lite_digest(),
            {
                p.name: hashlib.sha256(
                    p.read_text(encoding="utf-8").encode()
                ).hexdigest()
                for p in Path(__file__).parent.glob("*.py")
            },
        ]
    )


def check_prior():
    """Read prior receipts only. No legacy generation/embedding or re-evaluation."""
    require(digest(previous_runs()) == OLD, "OLD_RUN_CHANGED")
    dispatched = set()
    for name, anchor in ANCHORS.items():
        meta, rows = snapshot(name)
        require(meta and digest(rows) == anchor, "LEGACY_CHANGED")
        dispatched.update(row["wire"] for row in rows)
    require(len(dispatched) == 130, "LEGACY_SIZE")
    return dispatched


def dataset():
    data = read(HOME / "inputs.json")
    require(digest(data) == INPUTS and len(data) == 36, "INPUT_CHANGED")
    require(
        all(ID.fullmatch(k) and blind(v, "G1") == v for k, v in data.items()),
        "BAD_FRAME",
    )
    require(len({digest(v) for v in data.values()}) == 36, "DUPLICATE_FRAME")
    return data


def disjoint(frames):
    past = historical()
    previous = read(ROOT / "lab-01" / "inputs.json")
    require(
        digest(previous) == read(ROOT / "lab-01" / "manifest.json")["inputs"],
        "LEGACY_CHANGED",
    )
    past.extend(
        {"split": "old", "family": "old", "groups": ["old"], "text": t["utterance"]}
        for x in previous
        for t in x["turns"]
    )
    dev = [
        {
            "split": "dev",
            "family": HOME.name,
            "groups": [HOME.name],
            "text": f["utterance"],
        }
        for f in frames.values()
    ]
    check_groups(dev + past)
    require(len({fingerprint(x["text"]) for x in dev}) == 28, "BAD_REPETITION")
    return {"old_entries": len(past), "old_digest": digest(past), "distinct_dev": 28}


def order(keys):
    """Randomize frame order. Counterbalance prompt order within each two-frame block."""
    keys = sorted(keys)
    rng = Random(SEED)
    rng.shuffle(keys)
    for k in range(0, len(keys), 2):
        variants = [BASE, NEW]
        rng.shuffle(variants)
        for ref in keys[k : k + 2]:
            for variant in variants:
                yield ref, variant
            variants.reverse()


def prepare():
    rights(POLICY, "local")
    rights(POLICY, "generate")
    old = check_prior()
    frames = dataset()
    slots = []
    tasks = []
    for ref, variant in order(frames):
        call = request(frames[ref], variant)
        entry = {
            "ref": ref,
            "variant": variant,
            "wire": wire(call.body),
            "hold": hold(call),
            "frame": digest(frames[ref]),
        }
        slots.append(entry)
        tasks.append(call)
    hashes = {s["wire"] for s in slots}
    require(len(hashes) == LIMIT and not old.intersection(hashes), "DUPLICATE_WIRE")
    require(Counter(s["variant"] for s in slots) == {BASE: 36, NEW: 36}, "UNPAIRED")
    budget = sum(s["hold"] for s in slots)
    require(
        0 < budget <= PROFILE["list_max_micro_usd"] and PROFILE["authorized_usd"] == 0,
        "OVER_LIMIT",
    )
    plan = {
        "run": RUN,
        "split": "dev",
        "rights": POLICY,
        "profile": PROFILE,
        "seed": SEED,
        "inputs": INPUTS,
        "labels": GOLD,
        "history": ANCHORS,
        "archive": OLD,
        "code": code(),
        "separation": disjoint(frames),
        "reserve": budget,
        "slots": slots,
    }
    return plan, frames, tasks


def verify(plan):
    require(
        not (ROOT / "STOP").exists()
        and not (HOME / "revoked").exists()
        and not (LABELS.parent / "revoked").exists(),
        "REVOKED",
    )
    rights(POLICY, "generate")
    require(
        plan == read(HOME / "plan.json")
        and plan["rights"] == POLICY
        and plan["profile"] == PROFILE
        and digest(read(HOME / "inputs.json")) == INPUTS
        and code() == plan["code"],
        "PLAN_CHANGED",
    )


def plan_release():
    plan, frames, _ = prepare()
    require(digest(read(LABELS)) == GOLD, "LABEL_CHANGE")
    write_once(HOME / "plan.json", plan)
    verify(plan)
    # No input text, labels or raw output can cross into the score export.
    path = HOME / "local.json"
    if not path.exists():
        result = {
            k: local(frame, n % 2)
            for n, (k, frame) in enumerate(sorted(frames.items()))
        }
        write_once(path, {"pin": digest(plan), "rows": result})
    local_doc = read(path)
    require(
        local_doc["pin"] == digest(plan) and set(local_doc["rows"]) == set(frames),
        "BAD_LOCAL",
    )
    write_once(
        HOME / "local-seal.json", {"pin": digest(plan), "receipt": digest(local_doc)}
    )
    return {
        "event": "DEV_LOCKED",
        "calls": len(plan["slots"]),
        "pin": digest(plan),
        "local": len(frames),
        "old_entries": plan["separation"]["old_entries"],
        "paid_budget": 0,
        "max_reference": plan["reserve"],
    }


def load():
    plan, frames, tasks = prepare()
    verify(plan)
    local_doc = read(HOME / "local.json")
    require(
        local_doc["pin"] == digest(plan)
        and set(local_doc["rows"]) == set(frames)
        and read(HOME / "local-seal.json")
        == {"pin": digest(plan), "receipt": digest(local_doc)},
        "BAD_LOCAL",
    )
    return plan, frames, tasks, local_doc
