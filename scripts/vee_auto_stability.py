"""CI-05. Local paired V2 / AUTO_MISS ASGI timings, separate from M11 and UI gates."""

import argparse
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
from datetime import UTC, datetime
from functools import partial
from pathlib import Path

if __package__:
    from .vee_pause_stability import ORDERS, p95, p95_delta_pct
else:
    from vee_pause_stability import ORDERS, p95, p95_delta_pct

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/vee-auto"
MODES = ("V2", "AUTO_MISS")
CONTEXT_MODES = ("LEGACY", "CONTEXT_V2")
FIXTURES = {"0": "OTP", "1": "AGREEMENT"}
WARMUP = 5
PAIRS = 160
ROUNDS = 3


def summarize(samples, pairs=PAIRS, *, modes=MODES):
    """Check pair integrity, then report each distribution and the *same* P95 response."""
    if set(samples) != set(modes) or any(
        len(rows) != pairs for rows in samples.values()
    ):
        raise ValueError("Incomplete comparison")
    stats = {}
    for mode, rows in samples.items():
        for i, row in enumerate(rows):
            if (
                row["pair"] != i + 1
                or row["position"] != 1 + (i + modes.index(mode)) % 2
            ):
                raise ValueError("Expected alternating paired observations")
            if row["connections"] != 1:
                raise ValueError("Expected one connection per measured response")
            for field in ("response", "checkout", "other", "shadow", "after_upload"):
                if not math.isfinite(row[field]) or row[field] < 0:
                    raise ValueError("Invalid measurement")
            if not math.isclose(row["checkout"] + row["other"], row["response"]):
                raise ValueError("Invalid time breakdown")
            if row["after_upload"] < row["response"]:
                raise ValueError("First body precedes the start of the session")
        stats[mode] = {
            field: {
                "p50_ms": round(
                    sorted(row[field] for row in rows)[(pairs - 1) // 2], 3
                ),
                "p95_ms": round(p95(rows, field), 3),
            }
            for field in ("response", "checkout", "other", "shadow", "after_upload")
        }
        ranked = sorted(rows, key=lambda row: row["response"])
        stats[mode]["at_response_p95"] = ranked[math.ceil(pairs * 0.95) - 1]
    left, right = (stats[mode]["response"]["p95_ms"] for mode in modes)
    if min(left, right) <= 0:
        raise ValueError("Missing or zero P95")
    delta = p95_delta_pct(left, right)
    shadow_ok = all(p95(samples[mode], "shadow") <= 50 for mode in modes)
    return {
        "pairs": pairs,
        "delta_pct": round(delta, 3),
        "response_within_10_pct": delta <= 10,
        "shadow_within_50_ms": shadow_ok,
        "pass": delta <= 10 and shadow_ok,
        **stats,
    }


def _stamp():
    # Include uncommitted code. A revision alone cannot identify a local trial.
    paths = [
        ROOT / "scripts" / name
        for name in ("vee_auto_stability.py", "vee_pause_stability.py")
    ]
    for directory in ("backend/app", "backend/migrations", "backend/tests"):
        paths.extend(sorted((ROOT / directory).rglob("*.py")))
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.relative_to(ROOT).as_posix().encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def _measure(path, number, code, pairs, *, context=False, reuse_client=False):
    tag = f"{number}-{code}"
    env = dict(
        os.environ,
        VETRA_AUTO_BENCH="1",
        VETRA_CONTEXT_BENCH=str(int(context)),
        VETRA_AUTO_REUSE_CLIENT=str(int(reuse_client)),
        VETRA_AUTO_RUN=path.name,
        VETRA_AUTO_SAMPLE=tag,
        VETRA_AUTO_PAIRS=str(pairs),
    )
    print(f"Starting {path.name} {tag}", flush=True)
    log = path / f"{tag}.log"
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
                "backend/tests/vee_auto_benchmark.py::test_paired_first_action",
            ],
            cwd=ROOT,
            env=env,
            stdout=stream,
            stderr=subprocess.STDOUT,
            check=False,
        )
    sample = path / f"{tag}.samples.json"
    if result.returncode or not sample.is_file():
        raise RuntimeError(f"Benchmark incomplete, see {log}")
    raw = json.loads(sample.read_text(encoding="utf8"))
    if (
        raw["fixture"] != FIXTURES[code[0]]
        or raw["pooled"] != (code[1] == "1")
        or raw["context_comparison"] != context
        or raw["reuse_client"] is not reuse_client
    ):
        raise ValueError("Configuration mismatch")
    return {
        "round": number,
        "config": code,
        "fixture": raw["fixture"],
        "pooled": raw["pooled"],
        **summarize(raw["samples"], pairs, modes=CONTEXT_MODES if context else MODES),
    }


def run(label, rounds=ROUNDS, pairs=PAIRS, context=False, reuse_client=False):
    if (
        not label.isascii()
        or not label.replace("-", "").isalnum()
        or min(rounds, pairs) < 1
    ):
        raise ValueError("Use an ASCII run label and positive rounds and pairs")
    path = OUT / label
    path.mkdir(parents=True, exist_ok=False)
    records = []
    report = {
        "status": "BLOCKED",
        "started_utc": datetime.now(UTC).isoformat(),
        "commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "code_sha256": _stamp(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "modes": CONTEXT_MODES if context else MODES,
        "reuse_client": reuse_client,
        "warmup_pairs": WARMUP,
        "pairs": pairs,
        "rounds": rounds,
        "scope": "ASGI first body and Shadow score only. UI and EXPLAIN timed separately.",
        "records": records,
    }

    def save():
        (path / "summary.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf8"
        )

    save()
    measure = (
        partial(_measure, context=context, reuse_client=reuse_client)
        if context or reuse_client
        else _measure
    )
    for n in range(rounds):
        for code in ORDERS[n % len(ORDERS)]:
            record = measure(path, n + 1, code, pairs)
            records.append(record)
            save()
            if _stamp() != report["code_sha256"]:
                raise RuntimeError("Measured code changed during the run")
            print(
                {k: v for k, v in record.items() if k not in MODES + CONTEXT_MODES},
                flush=True,
            )
    passed = all(r["pass"] for r in records)
    report["status"] = (
        "DIAGNOSTIC"
        if pairs != PAIRS or rounds != ROUNDS
        else "PASS"
        if passed
        else "FAIL"
    )
    report["finished_utc"] = datetime.now(UTC).isoformat()
    save()
    print(report["status"], path / "summary.json", flush=True)
    return report["status"] != "FAIL"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument(
        "--context",
        action="store_true",
        help="Compare LEGACY and CONTEXT_V2, holding AUTO_MISS on in both arms.",
    )
    parser.add_argument(
        "--reuse-client",
        action="store_true",
        help="Supplementary comparison with one active ASGI lifespan per arm.",
    )
    parser.add_argument("--rounds", type=int, default=ROUNDS)
    parser.add_argument("--pairs", type=int, default=PAIRS)
    sys.exit(0 if run(**vars(parser.parse_args())) else 1)
