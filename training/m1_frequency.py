"""Verify and export the five matched M1A runs without exposing clip data."""

import argparse
import csv
import json
from itertools import combinations
from pathlib import Path

import torch
from early_stopping import VERSION
from m1a_cache import indexes
from pipeline import dump
from review_ap import verify
from review_m1 import feature_stats, paired_recall
from review_m1a import require
from train_ap import configuration

TRIALS = {
    "E01": "RGB",
    "E02": "RGB + FFT",
    "E03": "RGB + DCT",
    "E03-W": "RGB + Haar",
    "E04": "RGB + SRM",
}


def ranking(records):
    """Apply the prespecified single-seed ordering only to valid matched runs."""
    require(set(records) == set(TRIALS), "Expected exactly E01, E02, E03, E03-W, E04")
    ref = records["E01"]
    seed = ref["config"]["seed"]
    comparable = []
    excluded = {}
    for trial, row in records.items():
        require(
            row["config"] == configuration(trial, seed), "Different trial configuration"
        )
        for key in (
            "source_sha256",
            "data_sha256",
            "schedule_sha256",
            "torch",
            "gpu",
            "probe_sha256",
            "head_sha256",
        ):
            require(row[key] == ref[key], "Incompatible " + key)
        require(
            row["latency"]["clips"] == ref["latency"]["clips"],
            "Incompatible latency sample",
        )
        alerts = row["validation"]["alerts"]
        if not row["eligible"] or row["reason"] != "early_stop":
            excluded[trial] = row["reason"]
        elif not alerts or alerts["recall"] <= 0 or alerts["fpr"] > 0.02:
            excluded[trial] = "no_feasible_threshold"
        else:
            comparable.append(trial)

    def order(trial):
        r = records[trial]
        return (
            -r["validation"]["alerts"]["recall"],
            -r["validation"]["ap"],
            r["latency"]["median_ms"],
            r["peak_mib"] or 0,
        )

    return sorted(comparable, key=order), excluded


def table(path, rows):
    with path.open("x", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(roots, cache, probe, out):
    if out.exists():
        raise FileExistsError(out)
    data, _ = indexes(cache)
    ref = data["validation"]
    positives = sum(r["y"] for r in ref)
    prevalence = positives / len(ref)
    records, logits, epochs = {}, {}, []
    for root in roots:
        row, z = verify(root, data, probe)
        key = row["config"]["trial"]
        require(key in TRIALS and key not in records, "Unknown or repeated feature")
        raw = json.loads((root / "report.json").read_bytes())
        require(len(raw["history"]) == row["stop_epoch"], "Invalid history length")
        require(
            raw["best_epoch"]
            == max(raw["history"], key=lambda h: h["val_ap"])["epoch"],
            "Bad checkpoint selection",
        )
        row.update(
            parameters=raw["parameters"],
            setup_seconds=raw["setup_seconds"],
            normalization=feature_stats(root / "best.pt", key),
            validation_sha256=raw["validation_sha256"],
        )
        for epoch in raw["history"]:
            epochs.append(
                dict(
                    trial=key,
                    seed=row["config"]["seed"],
                    **epoch,
                    is_best=epoch["epoch"] == raw["best_epoch"],
                    is_last=epoch["epoch"] == row["stop_epoch"],
                )
            )
        records[key], logits[key] = row, z
    ordered, excluded = ranking(records)
    pairs = {}
    for first, second in combinations(ordered, 2):
        if first == "E01":
            first, second = second, first
        pairs[first + " minus " + second] = paired_recall(
            ref, logits[first], logits[second]
        )
    rows = []
    for trial in ordered + sorted(excluded):
        r = records[trial]
        v = r["validation"]
        a = v["alerts"] or {}
        rows.append(
            dict(
                trial=trial,
                features=TRIALS[trial],
                seed=r["config"]["seed"],
                excluded=excluded.get(trial, ""),
                coverage=len(logits[trial]) / len(ref),
                best_epoch=r["best_epoch"],
                stop_epoch=r["stop_epoch"],
                reason=r["reason"],
                ap=v["ap"],
                ap_minus_prevalence=v["ap"] - prevalence,
                roc_auc=v["roc_auc"],
                threshold_logit=v["threshold_logit"],
                **{
                    k: a.get(k)
                    for k in ("recall", "fpr", "fdr", "tp", "fp", "tn", "fn")
                },
                delta_ap=v["ap"] - records["E01"]["validation"]["ap"],
                delta_recall=(
                    a["recall"] - records["E01"]["validation"]["alerts"]["recall"]
                    if trial in ordered and "E01" in ordered
                    else None
                ),
                median_ms=r["latency"]["median_ms"],
                parameters=r["parameters"],
                gpu_hours=r["gpu_hours"],
                peak_mib=r["peak_mib"],
                checkpoint_sha256=r["checkpoint_sha256"],
            )
        )
    out.mkdir(parents=True)
    table(out / "metrics.csv", rows)
    table(out / "epochs.csv", epochs)
    summary = {
        "protocol": VERSION,
        "split": "validation",
        "target": "y_v",
        "clips": len(ref),
        "groups": len({r["group_id"] for r in ref}),
        "positives": positives,
        "order": ordered,
        "excluded": excluded,
        "results": records,
        "paired": pairs,
    }
    dump(out / "verified.json", summary)
    for row in rows:
        print(
            row["trial"],
            row["reason"],
            row["best_epoch"],
            row["stop_epoch"],
            row["ap"],
            row["recall"],
            row["tp"],
            row["fp"],
        )
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("roots", nargs=5, type=Path)
    p.add_argument("--cache", type=Path, default=Path("artifacts/cache-verified"))
    p.add_argument(
        "--probe", type=Path, default=Path("tests/fixtures/example/probe.mp4")
    )
    p.add_argument("--out", type=Path, required=True)
    torch.set_num_threads(2)
    run(**vars(p.parse_args()))
