"""Repeat Agent 008 M11 serially. Never replace a previous run or suppress a failed gate."""

import argparse
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/vee-risk"
FILES = {
    "00": "pause",
    "01": "pooled",
    "10": "observations-pause",
    "11": "observations-pooled",
}
# Vary order between rounds to avoid always running the same scenario last.
ORDERS = (("00", "11", "10", "01"), ("10", "01", "00", "11"), ("01", "10", "11", "00"))


def p95(rows, key):
    return sorted(r[key] for r in rows)[math.ceil(len(rows) * 0.95) - 1]


def p95_delta_pct(control_ms, enabled_ms):
    """Compare the reported millisecond values at their microsecond precision."""
    control_us = round(control_ms * 1000)
    enabled_us = round(enabled_ms * 1000)
    return 100 * (enabled_us - control_us) / control_us


def summarize(samples):
    control, enabled = samples["V2"], samples["SHADOW"]
    if len(control) != 160 or len(enabled) != 160:
        raise ValueError("Expected 160 complete pairs")
    for i, (left, right) in enumerate(zip(control, enabled, strict=True)):
        if (left["position"], right["position"]) != ((1, 2) if i % 2 == 0 else (2, 1)):
            raise ValueError("Expected alternating pairs")
    a, b = (round(p95(rows, "response"), 3) for rows in (control, enabled))
    change = p95_delta_pct(a, b)
    return {
        "control_ms": a,
        "enabled_ms": b,
        "delta_pct": round(change, 3),
        "pass": change <= 10,
        "median_paired_ms": round(
            statistics.median(
                y["response"] - x["response"]
                for x, y in zip(control, enabled, strict=True)
            ),
            3,
        ),
        "checkout_p95_ms": [
            round(p95(rows, "checkout"), 3) for rows in (control, enabled)
        ],
        "other_p95_ms": [round(p95(rows, "other"), 3) for rows in (control, enabled)],
    }


def run(label, rounds, probe=False):
    if not label.isascii() or not label.replace("-", "").isalnum() or rounds < 1:
        raise ValueError("Use an ASCII run label and at least one round")
    path = OUT / label
    path.mkdir(parents=True, exist_ok=False)
    records = []
    for n in range(rounds):
        tag = f"{label}-{n + 1}"
        (OUT / tag).mkdir(exist_ok=False)
        for code in ("00", "10") if probe else ORDERS[n % len(ORDERS)]:
            env = dict(
                os.environ,
                VETRA_RISK_RUN=tag,
                VETRA_RISK_BENCH="1",
                VETRA_RISK_PAIRS="160",
                VETRA_RISK_PROBE=str(int(probe)),
                VETRA_BENCH_OBSERVATIONS=code[0],
                VETRA_RISK_POOL=code[1],
            )
            print(f"Starting {tag} {code}", flush=True)
            log = path / f"{n + 1}-{code}.log"
            with log.open("x", encoding="utf8") as stream:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-m",
                        "pytest",
                        "-p",
                        "no:cacheprovider",
                        "--tb=short",
                        "-q",
                        "-s",
                        "backend/tests/test_vee_risk_benchmark.py::test_pending_pause",
                    ],
                    cwd=ROOT,
                    env=env,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    check=False,
                )
            sample = OUT / tag / (FILES[code] + ".samples.json")
            if not sample.exists():
                raise RuntimeError(f"Benchmark did not finish, see {log}")
            values = summarize(json.loads(sample.read_text(encoding="utf8")))
            if result.returncode != int(not values["pass"]):
                raise RuntimeError(f"Unexpected test result, see {log}")
            record = {"round": n + 1, "config": code, **values}
            print(record, flush=True)
            records.append(record)
            (path / "summary.json").write_text(
                json.dumps(records, indent=2) + "\n", encoding="utf8"
            )
    return all(r["pass"] for r in records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument(
        "--probe",
        action="store_true",
        help="Instrument SQL and configuration reads on fresh connections",
    )
    args = parser.parse_args()
    sys.exit(0 if run(args.label, args.rounds, args.probe) else 1)
