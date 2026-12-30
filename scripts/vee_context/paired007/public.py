"""Recount the paired metrics from the public, text-free per-case export."""

import csv
import hashlib
from collections import Counter
from pathlib import Path

from ..pairs import require
from .score import interval, ratio, timing

PUBLIC = Path(__file__).resolve().parents[3] / "reports/vee-007-paired.csv"
SHA256 = "3d40bda8f10a764c6cc22c6682e6a6c368ec92e084f6ed978cc7e821a90c6a5e"


def recount(path=PUBLIC):
    text = path.read_text(encoding="utf8")
    require(hashlib.sha256(text.encode()).hexdigest() == SHA256, "EXPORT_CHANGED")
    table = list(csv.DictReader(text.splitlines()))
    require(
        Counter(r["trial"] for r in table) == {"rag": 72, "selection": 36}
        and len({r["code"] for r in table}) == 108,
        "PAIR_MISMATCH",
    )
    result = {}
    for name in ("rag", "selection"):
        rows = [r for r in table if r["trial"] == name]
        metrics = {}
        positives = [r for r in rows if int(r["need"])]
        negatives = [r for r in rows if not int(r["need"])]
        for arm in ("v2", "lite", "patch") if name == "selection" else ("v2", "lite"):

            def hits(subset, arm=arm):
                return ratio(sum(int(r[arm + "_correct"]) for r in subset), len(subset))

            metrics[arm] = {
                "pairs": hits(rows),
                "coverage": hits(positives),
                "precision": hits([r for r in rows if int(r[arm + "_count"])]),
                "abstain": hits(negatives),
                "all_ms": timing([float(r[arm + "_ms"]) for r in rows]),
            }
        deltas = [
            (r["cluster"], int(r["lite_correct"]) - int(r["v2_correct"])) for r in rows
        ]
        metrics["paired"] = {
            "improved": sum(i > 0 for _, i in deltas),
            "lost": sum(i < 0 for _, i in deltas),
            "ties": sum(i == 0 for _, i in deltas),
            "groups": len({k for k, _ in deltas}),
            "ci_pp": interval(deltas),
        }
        if name == "rag":
            metrics["all_sources_at_3"] = {
                m: ratio(
                    sum(
                        0 < int(r[m + "_last_required_rank"] or 0) <= 3
                        for r in positives
                    ),
                    len(positives),
                )
                for m in ("R1", "R2", "R3", "R4", "R5")
            }
        result[name] = metrics
    return result
