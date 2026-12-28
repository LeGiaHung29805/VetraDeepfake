"""Recount a sealed development release. No provider access or send path."""

from collections import Counter

from ..experiment import write_once
from ..pairs import ROOT, digest, read, require, rights
from ..score import compare
from .methods import COMBINED, NEW, REVISED, choose, revised
from .run import checked, receipts
from .score import stats, structure
from .study import GOLD, HOME, LABELS, POLICY, check_prior, code, dataset

# The scope check changed after we saw these development errors. Keep original
# predictions and their measurements immutable, including any lost answers.
PLAN = "e4fdb43fc34b40855d2b8896dbcaa10fcf59a6954fa06d5d7c10da2b1f94e617"
SCORE = "abe905b315a8f4867221363619df80681fb238e7e3d11a711134d0bd6e8316bf"
ORIGINAL = HOME / f"score-{SCORE[:12]}.json"


def access_local():
    rights(POLICY, "local")
    require(
        not any(
            p.exists()
            for p in (ROOT / "STOP", HOME / "revoked", LABELS.parent / "revoked")
        ),
        "REVOKED",
    )


def archive():
    """Read the completed run by fixed hashes, without validating a new send."""
    access_local()
    plan = read(HOME / "plan.json")
    require(digest(plan) == PLAN and plan["rights"] == POLICY, "PLAN_CHANGED")
    rows, complete = checked(plan)
    require(complete, "NOT_COMPLETE")
    saved = read(ORIGINAL)
    require(
        digest(saved) == SCORE
        and saved["plan"] == PLAN
        and saved["calls"] == digest(rows),
        "SCORE_CHANGED",
    )
    check_prior()
    frames = dataset()
    local = read(HOME / "local.json")
    require(
        saved["local"] == digest(local)
        and local["pin"] == PLAN
        and read(HOME / "local-seal.json") == {"pin": PLAN, "receipt": saved["local"]},
        "BAD_LOCAL",
    )
    require(digest(read(LABELS)) == GOLD, "LABEL_CHANGE")
    return plan, frames, local, saved, receipts(plan, rows)


def evaluate(frames, calls):
    """Produce both predictions for each frame before consulting the labels."""
    local, selected, routes = {}, {}, {}
    for ref, data in frames.items():
        row = calls[ref, NEW]
        require(row["data"]["frame"] == digest(data), "WRONG_FRAME")
        local[ref] = revised(data)
        selected[ref], routes[ref] = choose(local[ref], row)
    return {REVISED: local, COMBINED: selected}, routes


def review():
    """Development diagnostic only. Never count it as new or independent AI evidence."""
    _, frames, _, saved, calls = archive()
    implementation = code()
    outcomes, routes = evaluate(frames, calls)
    gold = read(LABELS)
    require(digest(gold) == GOLD, "LABEL_CHANGE")
    groups, controls, refs = structure(gold, frames)
    metrics, changes = {}, {}
    trace = [{"index": i, "route": routes[ref]} for i, ref in enumerate(refs)]
    for method, predictions in outcomes.items():
        metrics[method], good = stats(
            refs, groups, controls, gold["labels"], predictions
        )
        changes[method] = compare(
            [
                (i // 4 if i < 32 else i, t["methods"][method]["ok"], good[ref])
                for i, (ref, t) in enumerate(zip(refs, saved["trace"], strict=True))
            ]
        )
        for row, ref in zip(trace, refs, strict=True):
            row[method] = good[ref]
    result = {
        "source": "POST_HOC_DEV",
        "score": SCORE,
        "code": implementation,
        "sent_now": 0,
        "metrics": metrics,
        "changes": changes,
        "routes": dict(Counter(routes.values())),
        "trace": trace,
    }
    access_local()
    require(code() == implementation, "CODE_CHANGED")
    path = HOME / f"review-{digest(result)[:12]}.json"
    write_once(path, result)
    return {"sha256": digest(result), "report": path.as_posix(), "sent_now": 0}
