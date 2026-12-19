"""Rebuild the matched, validation-only seed 44 learning-rate screen."""

import argparse
import json
from pathlib import Path

import torch
from m1_arch import REGIONS
from m1_frequency import table
from m1a_cache import indexes
from package_lr44 import PLAN
from pipeline import dump
from review_ap import comparable_source, shared_rate, verify
from review_arch import audit_shap
from review_m1 import paired_recall
from review_m1a import require
from train_ap import configuration

OLD = {
    "rgb": ("E01", None),
    "ea3": ("E-A", 0.001),
    "ra3": ("R-A", 0.001),
    "xa3": ("X-A", 0.001),
}
TRIALS = {**OLD, **PLAN}


def select_rates(records):
    base = records["rgb"]
    for k, row in records.items():
        trial, lr = TRIALS[k]
        require(
            row["config"] == configuration(trial, 44, lr), "Wrong experiment or seed"
        )
        for field in ("gpu", "torch", "data_sha256", "schedule_sha256", "probe_sha256"):
            require(row[field] == base[field], "Different " + field)
        if k[0] in ("r", "e") and k != "rgb":
            ref = records[k[0] + "a3"]
            require(
                comparable_source(row) == comparable_source(ref), "Different model code"
            )
            require(row["head_sha256"] == ref["head_sha256"], "Different head")
            require(row["torchvision"] == ref["torchvision"], "Different torchvision")
    rates = {}
    for arch in ("E", "R"):
        subset = [
            r
            for r in records.values()
            if r["config"]["trial"] in (arch + "-A", arch + "-B")
        ]
        rates[arch] = (
            shared_rate(subset, arch) if all(r["eligible"] for r in subset) else None
        )
    return rates


def compare(roots, cache, probe, out):
    if out.exists():
        raise FileExistsError(out)
    data, _ = indexes(cache)
    ref = data["validation"]
    results, logits, epochs, regions = {}, {}, [], []
    for key, root in roots.items():
        row, z = verify(root, data, probe)
        raw = json.loads((root / "report.json").read_bytes())
        require(
            raw["latency"]["clips"] == 100 and raw["parameters"] > 0,
            "Invalid cost record",
        )
        row.update(
            parameters=raw["parameters"],
            setup_seconds=raw["setup_seconds"],
            torchvision=raw.get("torchvision"),
            imagenet_sha256=raw.get("imagenet_sha256"),
        )
        if key != "rgb":
            obj = json.loads((root / "shap.json").read_bytes())
            audit = row["shap"] = audit_shap(obj, row, ref, z)
            for i, region in enumerate(REGIONS):
                regions.append(
                    {
                        "run": key,
                        "region": region,
                        "clips": audit["clips"],
                        "mean_abs": audit["mean_abs"][i],
                        "mean_signed": audit["mean_signed"][i],
                    }
                )
        for epoch in raw["history"]:
            epochs.append(
                {"run": key, **epoch, "is_best": epoch["epoch"] == row["best_epoch"]}
            )
        results[key], logits[key] = row, z
        print(
            key,
            row["reason"],
            row["best_epoch"],
            row["stop_epoch"],
            row["best_ap"],
            flush=True,
        )
    rates = select_rates(results)
    paired = {}
    metrics = []
    for key, r in results.items():
        cfg = r["config"]
        v = r["validation"]
        a = v["alerts"] or {}
        feasible = r["eligible"] and a.get("recall", 0) > 0 and a.get("fpr", 1) <= 0.02
        arch = cfg["trial"][0]
        chosen = key == "rgb" or (key[0] in ("e", "r") and cfg["lr"] == rates[arch])
        for other in ("rgb", key.replace("b", "a"), key.replace("4", "3")):
            if (
                other == key
                or other not in results
                or not (feasible and results[other]["eligible"])
            ):
                continue
            paired[key + " minus " + other] = paired_recall(
                ref, logits[key], logits[other]
            )
        metrics.append(
            {
                "run": key,
                "trial": cfg["trial"],
                "lr": cfg["lr"],
                "seed": 44,
                "selected_lr": chosen,
                "feasible": feasible,
                "coverage": len(logits[key]) / len(ref),
                "best_epoch": r["best_epoch"],
                "stop_epoch": r["stop_epoch"],
                "reason": r["reason"],
                "ap": v["ap"],
                "roc_auc": v["roc_auc"],
                "threshold_logit": v["threshold_logit"],
                **{
                    f: a.get(f)
                    for f in ("recall", "fpr", "tp", "fp", "tn", "fn", "fdr")
                },
                "median_ms": r["latency"]["median_ms"],
                "parameters": r["parameters"],
                "gpu_hours": r["gpu_hours"],
                "peak_mib": r["peak_mib"],
                "checkpoint_sha256": r["checkpoint_sha256"],
            }
        )
    candidates = [m for m in metrics if m["selected_lr"] and m["feasible"]]
    candidates.sort(key=lambda m: (-m["recall"], -m["ap"], m["median_ms"]))
    summary = {
        "split": "validation",
        "shared_lr": rates,
        "paired": paired,
        "results": results,
        "missing": sorted(set(TRIALS) - set(results)),
        "order": [m["run"] for m in candidates],
    }
    out.mkdir(parents=True)
    table(out / "metrics.csv", metrics)
    table(out / "epochs.csv", epochs)
    table(out / "shap.csv", regions)
    dump(out / "verified.json", summary)
    print(rates, summary["order"], "missing", summary["missing"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--runs", type=Path, default=Path("artifacts/ap-runs"))
    p.add_argument("--cache", type=Path, default=Path("artifacts/cache-verified"))
    p.add_argument(
        "--probe", type=Path, default=Path("tests/fixtures/example/probe.mp4")
    )
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--only", choices=PLAN, nargs="+", default=list(PLAN))
    args = p.parse_args()
    torch.set_num_threads(2)
    dirs = {
        "rgb": "rgb44",
        **{k + "a3": "arch-" + k + "44" for k in "erx"},
        **{k: "lr44-" + k for k in args.only},
    }
    compare(
        {k: args.runs / (d + "-v1") / "ap" for k, d in dirs.items()},
        args.cache,
        args.probe,
        args.out,
    )
