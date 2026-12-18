"""Verify RGB architecture screening runs, including exact SHAP on fixed clips."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch
from m1_arch import REGIONS, select_clips, shapley
from m1_frequency import table
from m1a_cache import indexes
from pipeline import dump
from review_ap import verify
from review_m1 import paired_recall
from review_m1a import require
from train_ap import configuration

NAMES = {
    "E01": "SmallCNN",
    "E-A": "EfficientNet-B0",
    "R-A": "ResNet18",
    "X-A": "Xception",
}


def audit_shap(obj, report, ref, z):
    trial = report["config"]["trial"]
    require(
        obj["trial"] == trial
        and obj["checkpoint_sha256"] == report["checkpoint_sha256"],
        "Wrong SHAP checkpoint",
    )
    require(
        obj["regions"] == list(REGIONS) and obj["background"] == 128,
        "Wrong SHAP features",
    )
    expected = {r["clip_id"]: v for r, v in zip(ref, z, strict=True)}
    phi = []
    errors = []
    for record, row in zip(obj["details"], select_clips(ref), strict=True):
        cid = row["clip_id"]
        require(record["clip_id"] == cid, "SHAP sample changed")
        values = record["values"]
        scores = shapley(values)
        require(np.allclose(scores, record["phi"], atol=1e-10, rtol=0), "SHAP mismatch")
        err = abs(values[-1] - expected[cid])
        require(
            abs(record["error"] - err) < 1e-10
            and err <= 1e-4 + 1e-5 * abs(expected[cid]),
            "Full-image logit mismatch",
        )
        phi.append(scores)
        errors.append(err)
    return {
        "mean_abs": np.mean(np.abs(phi), axis=0).tolist(),
        "mean_signed": np.mean(phi, axis=0).tolist(),
        "max_error": float(max(errors)),
        "clips": len(phi),
    }


def compare(roots, cache, probe, out):
    if out.exists():
        raise FileExistsError(out)
    data, _ = indexes(cache)
    ref = data["validation"]
    results, logits, epochs, regions = {}, {}, [], []
    for root in roots:
        r, z = verify(root, data, probe)
        trial = r["config"]["trial"]
        require(
            trial in NAMES
            and trial not in results
            and r["config"] == configuration(trial, 44),
            "Expected unique scratch RGB trials, LR 0.001, seed 44",
        )
        raw = json.loads((root / "report.json").read_bytes())
        require(
            raw["parameters"] > 0 and raw["latency"]["clips"] == 100,
            "Invalid cost record",
        )
        r.update(parameters=raw["parameters"], setup_seconds=raw["setup_seconds"])
        if trial != "E01":
            r["shap"] = audit_shap(
                json.loads((root / "shap.json").read_bytes()), r, ref, z
            )
            for i, region in enumerate(REGIONS):
                regions.append(
                    {
                        "trial": trial,
                        "region": region,
                        "clips": r["shap"]["clips"],
                        "mean_abs": r["shap"]["mean_abs"][i],
                        "mean_signed": r["shap"]["mean_signed"][i],
                    }
                )
        results[trial], logits[trial] = r, z
        for epoch in raw["history"]:
            epochs.append(
                {"trial": trial, **epoch, "is_best": epoch["epoch"] == r["best_epoch"]}
            )
        print(
            trial,
            r["reason"],
            r["stop_epoch"],
            r["best_epoch"],
            r["validation"],
            r.get("shap"),
        )
    require("E01" in results and len(results) > 1, "Missing baseline or candidate")
    base = results["E01"]
    rows, paired = [], {}
    for k, r in results.items():
        for key in ("torch", "gpu", "schedule_sha256", "data_sha256", "probe_sha256"):
            require(r[key] == base[key], "Unmatched " + key)
        v = r["validation"]
        a = v["alerts"] or {}
        eligible = r["eligible"] and a.get("recall", 0) > 0 and a.get("fpr", 1) <= 0.02
        if eligible and k != "E01" and base["eligible"]:
            paired[k] = paired_recall(ref, logits[k], logits["E01"])
        rows.append(
            {
                "trial": k,
                "model": NAMES[k],
                "seed": 44,
                "coverage": len(logits[k]) / len(ref),
                "eligible": eligible,
                "reason": r["reason"],
                "best_epoch": r["best_epoch"],
                "stop_epoch": r["stop_epoch"],
                "ap": v["ap"],
                "roc_auc": v["roc_auc"],
                "threshold_logit": v["threshold_logit"],
                **{
                    field: a.get(field)
                    for field in ("recall", "fpr", "tp", "fp", "tn", "fn", "fdr")
                },
                "median_ms": r["latency"]["median_ms"],
                "parameters": r["parameters"],
                "gpu_hours": r["gpu_hours"],
                "peak_mib": r["peak_mib"],
                "checkpoint_sha256": r["checkpoint_sha256"],
            }
        )
    rows.sort(
        key=lambda t: (not t["eligible"], -(t["recall"] or 0), -t["ap"], t["median_ms"])
    )
    out.mkdir(parents=True)
    table(out / "metrics.csv", rows)
    table(out / "epochs.csv", epochs)
    table(out / "shap.csv", regions)
    dump(
        out / "verified.json",
        {
            "split": "validation",
            "results": results,
            "vs_rgb": paired,
            "missing": sorted(set(NAMES) - set(results)),
            "order": [r["trial"] for r in rows if r["eligible"]],
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("roots", type=Path, nargs="+")
    p.add_argument("--cache", type=Path, default=Path("artifacts/cache-verified"))
    p.add_argument(
        "--probe", type=Path, default=Path("tests/fixtures/example/probe.mp4")
    )
    p.add_argument("--out", type=Path, required=True)
    torch.set_num_threads(2)
    compare(**vars(p.parse_args()))
