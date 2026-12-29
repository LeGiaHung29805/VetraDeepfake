"""Verify costs using counts alone, including consumed tokens on rejected calls."""

import csv
import hashlib
import io
from collections import Counter
from pathlib import Path

from ..pairs import require

FILE = Path(__file__).resolve().parents[3] / "reports/vee-007-usage.csv"
PIN = "eec431ab2a85321efab882b30ac80cb433fbe2e02630648c4a305ce4a5e11543"
# Tenths of a dollar per million tokens. Sum integral units before converting.
PRICES = {"index": (2, 0), "embed": (2, 0), "lite": (3, 25)}
# Amounts and tokens cover metered requests only. Never price a missing receipt at $0.
FIELDS = ("calls", "input", "output", "tenths_micro_usd", "unknown_cost")


def dump_costs(records):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["trial", "step", *FIELDS])
    for name, usage in records.items():
        for role, (inp, out) in PRICES.items():
            info = usage[role]
            unknown = info["unknown_cost"]
            require(
                0 <= unknown < info["calls"]
                and (
                    not unknown
                    or role != "index"
                    and unknown <= info["states"].get("REJECTED", 0)
                ),
                "UNKNOWN_COST",
            )
            i = info["tokens"]["input"]
            o = info["tokens"]["output"] or 0
            amount = inp * i + out * o
            require(amount / 10_000_000 == info["list_usd_known"], "PRICE_CHANGED")
            writer.writerow([name, role, info["calls"], i, o, amount, unknown])
    return stream.getvalue()


def verify(results, sizes, replicates, path=FILE):
    text = path.read_text(encoding="utf8")
    require(hashlib.sha256(text.encode()).hexdigest() == PIN, "COST_EXPORT_CHANGED")
    rows = list(csv.DictReader(text.splitlines()))
    require(
        [(x["trial"], x["step"]) for x in rows]
        == [(name, role) for name in sizes for role in PRICES],
        "BAD_COST_ROWS",
    )
    totals = {k: Counter() for k in results}
    for row in rows:
        name, role = row["trial"], row["step"]
        i, o = PRICES[role]
        data = {k: int(row[k]) for k in FIELDS}
        result = results[name]
        expected = {
            "index": 6 * sizes[name],
            "embed": result["eligible"],
            "lite": result["calls"] - result["eligible"],
        }
        require(
            0 < data["calls"] == expected[role]
            and data["calls"]
            <= (6 * sizes[name] if role == "index" else result["eligible"])
            and 0 <= data["unknown_cost"] < data["calls"]
            and (role != "index" or not data["unknown_cost"])
            and data["input"] > 0
            and data["output"] >= 0
            and bool(data["output"]) == (role == "lite")
            and data["tenths_micro_usd"] == data["input"] * i + data["output"] * o,
            "COST_DRIFT",
        )
        totals[name].update(data)
        if name in replicates:
            totals["combined"].update(data)

    for name, counts in totals.items():
        result = results[name]
        require(
            counts["unknown_cost"] <= result["metrics"]["guarded"]["failed"]
            and counts["calls"]
            == result["calls"]
            + 6 * (sizes[name] if name in sizes else sum(sizes[k] for k in replicates)),
            "CALL_DRIFT",
        )
        value = counts["tenths_micro_usd"] / 10_000_000
        if "usage" in result:
            usage = result["usage"]["all"]
            require(
                value == usage["list_usd_known"]
                and counts["calls"] == usage["calls"]
                and counts["unknown_cost"] == usage["unknown_cost"]
                and all(counts[k] == usage["tokens"][k] for k in ("input", "output")),
                "COST_DRIFT",
            )
        else:
            result["usage"] = {
                "all": {
                    "list_usd_known": value,
                    "calls": counts["calls"],
                    "unknown_cost": counts["unknown_cost"],
                    "tokens": {"input": counts["input"], "output": counts["output"]},
                }
            }
    return results
