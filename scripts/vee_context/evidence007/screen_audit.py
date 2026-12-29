"""Offline diagnostic for the new Vietnamese checks on sealed screen proposals.

Only revisit the last decision using existing scores and IDs. No session is
started. Errors and pre-lookup stops are immutable. No end-to-end latency or
live release decision can be inferred from this post-hoc analysis.
"""

import json
from dataclasses import replace

from ..corpus import eligible
from ..paired007.experiment import Projection
from ..pairs import require
from ..retrieve import make_query
from . import audit, gate, metrics, screen_context, study


def _decision(probe, pool, stored, *, check=screen_context.paired):
    """No labels, receipts, case numbers or reference answer enter the filter."""
    item = Projection(
        probe,
        stored["action"],
        stored["rule"],
        "",
        stored["policy"],
        make_query({"signals": probe.signals, "probe": probe.probe})["Q1"],
        eligible(pool, probe.signals),
        (),
    )
    gate.authorized(item)
    lookup = {c.topic: c for c in item.pool}
    # A decision may use only the five candidates actually offered in that call.
    require(
        len(stored["shortlist"]) == len(set(stored["shortlist"])) == study.TOP_K
        and set(stored["raw"]) <= set(stored["shortlist"]) <= lookup.keys(),
        "INVALID_SELECTION",
    )
    proposed = tuple(lookup[k] for k in stored["raw"])
    previous, current = check(item, stored["dense"], proposed)
    lines = gate.render(item, current, item.policy)
    require(
        not current.topics
        or current.topics == tuple(stored["raw"])
        and sorted(replace(item, cards=proposed).display(lines)["claims"])
        == sorted(stored["raw"]),
        "PROPOSAL_DRIFT",
    )
    return previous, current


def compare(name):
    require(name in {"narration", "observation", "proof", "quartz"}, "NOT_SCREEN")
    # Keep the earlier diagnostics unchanged. The new pair starts at the
    # sealed Q decision, without replacing any live score or timing.
    check = screen_context.checked if name == "quartz" else screen_context.paired
    kb, waves = study.inputs(name)
    table, records, _, _ = audit.sealed(name)
    cases = [q for batch in waves for q in batch]
    changes = []
    outcomes = []
    for info, record, probe in zip(table, records, cases, strict=True):
        require(record["ref"] == probe.ref, "CASE_DRIFT")
        saved = record["guarded"]
        if not saved["lookup"]:
            continue
        if "raw" not in saved:
            require(
                saved["reason"] not in metrics.DONE and not info["guarded"]["ok"],
                "NO_RECEIPT",
            )
            outcomes.append(info)
            continue
        pool = tuple(c for c in kb if c.view_id == probe.view_id)
        previous, current = _decision(probe, pool, saved, check=check)
        if name in {"proof", "quartz"}:
            require(
                previous.reason == saved["reason"]
                and sorted(previous.topics) == sorted(saved["claims"]),
                "PRIOR_DRIFT",
            )
        # Only after the decision, use the matching counts from the sealed CSV.
        picked = (
            info["raw"]
            if current.topics
            else {
                "count": 0,
                "matches": 0,
                "ok": info["need"] == 0 and current.reason in metrics.DONE,
            }
        )
        if current.reason != saved["reason"] or sorted(current.topics) != sorted(
            saved["claims"]
        ):
            changes.append(
                [
                    info["code"],
                    saved["reason"],
                    current.reason,
                    int(picked["ok"]) - int(info["guarded"]["ok"]),
                ]
            )
        outcomes.append(info | {"guarded": picked})
    require(len(outcomes) == 117, "MISSING_CASE")
    # Use the count-only scoring path. Do not copy the live clock onto a new version.
    counts = metrics.totals(outcomes, "guarded", timed=False)
    return {
        "mode": "OFFLINE_POST_HOC",
        "trial": name,
        "new_requests": 0,
        "counts": counts,
        "changes": changes,
        "intervals_pct": {
            k: metrics.ci(outcomes, k)
            for k in ("precision", "recall", "refusal_precision", "refusal")
        },
    }


if __name__ == "__main__":
    print(
        json.dumps(
            [compare(k) for k in ("narration", "observation", "proof", "quartz")],
            indent=2,
        )
    )
