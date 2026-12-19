"""Verify private screening outputs locally. No fitting, calibration or test."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

from assets import digest
from m1a_cache import INDEX_HASHES, MANIFEST, FPS, fingerprint, indexes
from m1a_screen import SmallCNN, WithFeature, prepare, pooled, metrics, sampling_plan
from media import decode, face_samples
from pipeline import dump


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_source(report):
    """The packager reads text with universal newlines and writes LF on Kaggle."""
    for name in ("m1a_cache", "m1a_screen", "train", "evaluate", "media"):
        path = Path(__file__).with_name(name + ".py")
        sha = hashlib.sha256(path.read_text(encoding="utf8").encode()).hexdigest()
        require(sha == report["source_sha256"][name], "Different experiment source: " + name)


def load_network(folder, report):
    require(report["schema"] == "vetra.m1a.screen.1" and report["model"] == "M1A"
            and not report["synthetic"] and report["target"] == "y_v", "Not a real M1A screen")
    require(report["pipeline_id"] == "scratch-" + fingerprint(FPS)
            and report["fps"] == FPS and report["manifest_sha256"] == MANIFEST
            and tuple(report["index_sha256"]) == INDEX_HASHES, "Different cache or FPS")
    require(report["feature"] == folder.name, "Feature mismatch")
    require(digest(folder / "best.pt") == report["checkpoint_sha256"], "Checkpoint mismatch")
    verify_source(report)
    net = SmallCNN(3) if folder.name == "E01" else WithFeature(folder.name)
    net.load_state_dict(torch.load(folder / "best.pt", map_location="cpu", weights_only=True))
    return net.eval()


def verify_metrics(values, reference):
    for p, result in values.items():
        saved = reference[p]
        require(result["alerts"] == saved["alerts"], p + " alert counts changed")
        require(result["threshold_logit"] == saved["threshold_logit"], p + " threshold changed")
        for key in ("ap", "roc_auc"):
            require(abs(result[key] - saved[key]) < 1e-10, p + " " + key + " changed")


def review(root, cache, probe):
    data, _ = indexes(cache)
    sample_file = root / "sampling.json"
    samples = json.loads(sample_file.read_bytes())
    require(samples["ids"] == [r["clip_id"] for r in data["train"]], "Training ID mismatch")
    images = face_samples(decode(probe, FPS)[0], FPS)[0]
    require(len(images) >= 2, "Probe has no valid face track")
    summary = {}
    for folder in sorted(root.glob("E*")):
        if not folder.is_dir():
            continue
        r = json.loads((folder / "train_report.json").read_bytes())
        net = load_network(folder, r)
        require(r["counts"] == {k: len(rows) for k, rows in data.items()}, "Split sizes changed")
        require(digest(sample_file) == r["sampling_sha256"], "Sampling digest mismatch")
        expected = sampling_plan(data["train"], r["seed"], r["epochs"])
        require(samples["epochs"] == [[list(pair) for pair in epoch] for epoch in expected],
                "Sampling plan mismatch")
        best = max(r["history"], key=lambda epoch: epoch["val_ap"])
        require(r["best"] == best, "Bad checkpoint selection")
        val_path = folder / "validation.json"
        require(digest(val_path) == r["validation_sha256"], "Validation digest mismatch")
        rows = json.loads(val_path.read_bytes())
        for v, ref in zip(rows, data["validation"], strict=True):
            require((v["clip_id"], v["group_id"], v["y_v"], len(v["logits"])) ==
                    (ref["clip_id"], ref["group_id"], ref["y"], ref["video"][2]),
                    "Validation metadata mismatch")
        labels = np.array([v["y_v"] for v in rows])
        vectors = pooled([np.array(v["logits"]) for v in rows])
        values = {p: metrics(labels, z) for p, z in vectors.items()}
        verify_metrics(values, r["validation"])
        require(abs(best["val_ap"] - values["P01"]["ap"]) < 1e-6, "Best AP mismatch")
        with torch.inference_mode():
            logits = net(*prepare(images, folder.name, "cpu")).flatten()
        require(len(logits) == len(images) and bool(torch.isfinite(logits).all()), "Invalid probe")
        summary[folder.name] = dict(best=best, validation=values, probe_frames=len(images),
                                    probe_sha256=digest(probe), checkpoint_sha256=r["checkpoint_sha256"])
    require(bool(summary), "No trial folders")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, help="Downloaded M1A directory containing sampling.json")
    parser.add_argument("--cache", type=Path, default=Path("artifacts/cache-verified"))
    parser.add_argument("--probe", type=Path, default=Path("tests/fixtures/example/probe.mp4"))
    args = parser.parse_args()
    torch.set_num_threads(2)
    checked = review(args.root, args.cache, args.probe)
    dump(args.root / "verified.json", checked)
    print(json.dumps(checked, indent=2))
