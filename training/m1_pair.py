"""Matched M1A vs M1B training, restricted to the pinned train and validation crops."""
import hashlib
import json
from pathlib import Path
from time import monotonic

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
import torchvision
from torchvision import models

from assets import digest
from m1a_cache import FPS, INDEX_HASHES, MANIFEST, fingerprint, indexes, stage_video
from m1a_screen import metrics, sampling_plan
from pipeline import dump
from train import preprocess


ARCH = {
    "E": (models.efficientnet_b0, models.EfficientNet_B0_Weights.IMAGENET1K_V1,
          "7f5810bc96def8f7552d5b7e68d53c4786f81167d28291b21c0d90e1fca14934"),
    "R": (models.resnet18, models.ResNet18_Weights.IMAGENET1K_V1,
          "f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec"),
}
LEGACY = "9864ebb33cea73c1a713b0b5a8289479520d764b8f53c3719e076d314da8aa03"
RATES = (0.001, 0.0001)


def imagenet(arch):
    _, weights, expected = ARCH[arch]
    path = Path(torch.hub.get_dir()) / "checkpoints" / weights.url.split("/")[-1]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        torch.hub.download_url_to_file(weights.url, str(path), hash_prefix=expected, progress=False)
    if digest(path) != expected:
        raise ValueError("ImageNet weights mismatch")
    return torch.load(path, weights_only=True, map_location="cpu")


def model(arch, seed, initial=None):
    torch.manual_seed(seed)
    net = ARCH[arch][0](weights=None)
    if initial is not None:
        net.load_state_dict(initial, strict=True)
    # Initialise exactly the same binary head for A and B, independent of the backbone.
    torch.manual_seed(seed)
    if arch == "E":
        head = net.classifier[-1] = nn.Linear(net.classifier[-1].in_features, 1)
    else:
        head = net.fc = nn.Linear(net.fc.in_features, 1)
    net.requires_grad_(True)
    head_hash = hashlib.sha256(b"".join(x.detach().numpy().tobytes()
                                       for x in head.parameters())).hexdigest()
    return net, head_hash


def sample_key(rows):
    return hashlib.sha256(json.dumps([(r["clip_id"], r["group_id"], r["y"], r["video"])
                                      for r in rows], separators=(",", ":")).encode()).hexdigest()


def batch_images(raw, device):
    # Same crop, normalization and interpolation for both branches.
    x = torch.as_tensor(raw, device=device).float().permute(0, 3, 1, 2) / 255
    x = F.interpolate(x, (224, 224), mode="bilinear", align_corners=False, antialias=True)
    return (x - x.new_tensor([.485, .456, .406])[None, :, None, None]) / x.new_tensor(
        [.229, .224, .225])[None, :, None, None]


@torch.inference_mode()
def validate(net, rows, arrays, device, legacy=False):
    net.eval()
    batch = 16 if legacy else 96
    pending, results = [], []

    def flush():
        raw = np.stack(pending)
        x = preprocess(raw, "M1B").to(device) if legacy else batch_images(raw, device)
        results.append(net(x).flatten().cpu().numpy().astype(float))
        pending.clear()

    for r in rows:
        frames = arrays[r["clip_id"]]
        if len(frames) != r["video"][2] or len(frames) < 2:
            raise ValueError("Unexpected validation frame count")
        for frame in frames:
            pending.append(frame)
            if len(pending) == batch:
                flush()
    if pending:
        flush()
    frame_scores = np.concatenate(results)
    if not np.isfinite(frame_scores).all():
        raise ValueError("Non-finite logits")
    z = np.array([part.mean() for part in np.split(frame_scores, np.cumsum(
        [r["video"][2] for r in rows])[:-1])])
    return z, metrics(np.array([r["y"] for r in rows]), z)


def export(folder, rows, scores):
    path = folder / "validation.json"
    dump(path, [dict(clip_id=r["clip_id"], group_id=r["group_id"], y_v=r["y"],
                     frames=r["video"][2], z_v=float(z)) for r, z in zip(rows, scores, strict=True)])
    return digest(path)


def legacy_scores(root, out, rows, arrays, device):
    # No calibration/test report is used to score the old checkpoint.
    paths = [p for p in root.rglob("best.pt") if p.parent.name == "M1B"]
    if len(paths) != 1 or digest(paths[0]) != LEGACY:
        raise ValueError("Expected the pinned imagenet01 checkpoint")
    net, _ = model("E", 44)
    net.load_state_dict(torch.load(paths[0], map_location="cpu", weights_only=True))
    started = monotonic()
    scores, values = validate(net.to(device), rows, arrays, device, legacy=True)
    folder = out / "imagenet01"
    folder.mkdir()
    report = dict(checkpoint_sha256=LEGACY, validation=values, seconds=monotonic()-started,
                  validation_sha256=export(folder, rows, scores))
    dump(folder / "report.json", report)
    print("LEGACY_VALIDATION", report, flush=True)


def fit(net, data, arrays, schedule, lr, folder, device):
    folder.mkdir()
    train, val = data["train"], data["validation"]
    net.to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=.01)
    amp = device == "cuda"
    scaler = torch.amp.GradScaler("cuda", enabled=amp)
    history = []
    best = None
    path = folder / "best.pt"
    for epoch, order in enumerate(schedule, 1):
        start = monotonic()
        net.train()
        total = torch.zeros((), device=device)
        for i in range(0, len(order), 8):
            items = order[i:i+8]
            x = batch_images(np.stack([arrays[train[j]["clip_id"]][k] for j, k in items]), device)
            y = torch.tensor([train[j]["y"] for j, _ in items], device=device, dtype=torch.float32)
            opt.zero_grad(set_to_none=True)
            for k in range(0, len(items), 2):
                with torch.autocast("cuda", enabled=amp):
                    z = net(x[k:k+2]).flatten()
                    loss = F.binary_cross_entropy_with_logits(z, y[k:k+2], reduction="sum")
                total += loss.detach()
                scaler.scale(loss / len(items)).backward()
            scaler.step(opt)
            scaler.update()
        loss = total.item()/len(order)
        if not np.isfinite(loss):
            raise ValueError("Non-finite training loss")
        tick = monotonic()
        scores, values = validate(net, val, arrays, device)
        row = dict(epoch=epoch, loss=loss, val_ap=values["ap"], seconds=monotonic()-start,
                   validation_seconds=monotonic()-tick)
        history.append(row)
        print(folder.name, row, flush=True)
        if best is None or row["val_ap"] > best["val_ap"]:
            best = row
            torch.save(net.state_dict(), path)
            selected = scores
    net.load_state_dict(torch.load(path, map_location=device, weights_only=True))
    # Verify the complete validation vector after reloading the saved weights.
    replay, _ = validate(net, val, arrays, device)
    if not np.allclose(replay, selected, atol=1e-6, rtol=1e-5):
        raise ValueError("Reload changed validation predictions")
    return dict(best=best, history=history, validation=metrics(np.array([r["y"] for r in val]), replay),
                validation_sha256=export(folder, val, replay), checkpoint_sha256=digest(path),
                peak_mib=torch.cuda.max_memory_allocated()/2**20 if amp else None)


def choose_lr(results):
    if set(results) != set(RATES) or any(set(row) != {"A", "B"} for row in results.values()):
        raise ValueError("Incomplete paired rate screen")
    return max(RATES, key=lambda rate: (sum(results[rate].values())/2, -rate))


def run(root, stage, out, arch, phase, seed=44, rate=None, legacy=False):
    if phase not in ("pilot", "rates", "confirm") or seed not in (44,45,46):
        raise ValueError("Unknown experiment")
    if phase == "confirm" and rate not in RATES:
        raise ValueError("Supply the locked common learning rate")
    if phase != "confirm" and (seed != 44 or rate is not None):
        raise ValueError("Fixed screening protocol")
    device = "cuda"
    torch.set_num_threads(2)
    start = monotonic()
    out.mkdir(parents=True, exist_ok=False)
    data, files = indexes(root)
    initial = imagenet(arch)
    epochs = {"pilot": 1, "rates": 5, "confirm": 25}[phase]
    schedule = sampling_plan(data["train"], seed, epochs)
    dump(out / "sampling.json", schedule)
    code = {name: digest(Path(__file__).with_name(name+".py"))
            for name in ("m1_pair", "m1a_cache", "m1a_screen", "train", "evaluate", "media")}
    meta = dict(schema="vetra.m1.pair.1", phase=phase, arch=arch, seed=seed, epochs=epochs,
                target="y_v", optimizer="AdamW", weight_decay=.01, batch=2, accumulate=4,
                preprocessing="RGB224-bilinear-antialias-ImageNet", loss="BCEWithLogits",
                trainable="all", pooling="mean_logit", fps=FPS, synthetic=False,
                gpu=torch.cuda.get_device_name(), torch=str(torch.__version__),
                torchvision=str(torchvision.__version__), source_sha256=code,
                pipeline_id="scratch-"+fingerprint(FPS), manifest_sha256=MANIFEST,
                index_sha256=INDEX_HASHES, sampling_sha256=digest(out/"sampling.json"),
                samples={s:sample_key(rows) for s, rows in data.items()},
                imagenet_url=ARCH[arch][1].url, imagenet_sha256=ARCH[arch][2], legacy=legacy)
    dump(out / "protocol.json", meta)
    print("M1", arch, phase, meta["gpu"], "verifying pinned crops", flush=True)
    arrays = stage_video(data, files, stage)
    staged = monotonic()-start
    print("STAGED", staged, flush=True)
    if legacy:
        legacy_scores(root, out, data["validation"], arrays, device)
    results = {}
    for lr in RATES if phase == "rates" else (rate or RATES[0],):
        results[lr] = {}
        for group in ("A", "B"):
            torch.cuda.empty_cache()
            torch.cuda.reset_peak_memory_stats()
            net, head = model(arch, seed, initial if group == "B" else None)
            if group == "A":
                expected = head
            elif head != expected:
                raise ValueError("Different initial heads")
            folder = out / f"{arch}-{group}-{lr}"
            tick = monotonic()
            print("START", folder.name, flush=True)
            report = fit(net, data, arrays, schedule, lr, folder, device)
            report.update(group=group, lr=lr, head_sha256=head, seconds=monotonic()-tick)
            dump(folder/"report.json", report)
            results[lr][group] = report["best"]["val_ap"]
            print("VALIDATION_ONLY", folder.name, report["validation"], flush=True)
            del net
    summary = dict(best_ap=results, lr=choose_lr(results) if phase=="rates" else rate,
                   stage_seconds=staged, seconds=monotonic()-start)
    dump(out/"summary.json", summary)
    print("PAIR_COMPLETE", summary, flush=True)
