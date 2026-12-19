"""M1A feature screening. Only train and validation, never temperature fitting."""
import json
import math
from pathlib import Path
import random
from time import monotonic

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.metrics import average_precision_score, roc_auc_score

from assets import digest
from evaluate import select_threshold, alert_stats
from m1a_cache import INDEX_HASHES, MANIFEST, FPS, fingerprint, indexes, stage_video
from pipeline import dump
from train import SmallCNN, preprocess


def feature_map(raw, variant):
    """Fixed transforms on unresized 256px crops. No statistics from validation."""
    gray = (raw.float() @ raw.new_tensor([0.299, 0.587, 0.114], dtype=torch.float32)) / 255
    if variant == "E02":
        spectrum = torch.fft.fftshift(torch.fft.fft2(gray, norm="ortho"), dim=(-2, -1))
        x = spectrum.abs().log1p()[:, None]
    elif variant == "E03":
        i = torch.arange(8, device=raw.device, dtype=torch.float32)
        basis = torch.cos(math.pi / 8 * i[:, None] * (i + 0.5)) * 0.5
        basis[0] /= math.sqrt(2)
        blocks = gray.unfold(1, 8, 8).unfold(2, 8, 8)
        coeff = basis @ blocks @ basis.T
        x = coeff.permute(0, 3, 4, 1, 2).flatten(1, 2)
    elif variant == "E03-W":
        haar = gray.new_tensor([[1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]])
        x = F.conv2d(gray[:, None], haar.view(3, 1, 2, 2) / 2, stride=2)
    elif variant == "E04":
        srm = gray.new_tensor([[-1, 2, -1], [2, -4, 2], [-1, 2, -1]]) / 4
        x = F.conv2d(F.pad(gray[:, None], (1, 1, 1, 1), mode="reflect"), srm[None, None])
    else:
        raise ValueError(variant)
    return F.adaptive_avg_pool2d(x.abs(), (32, 32))


class WithFeature(nn.Module):
    def __init__(self, variant):
        super().__init__()
        self.rgb = SmallCNN(3).net[:-2]
        channels = {"E02": 1, "E03": 64, "E03-W": 3, "E04": 1}[variant]
        self.extra = nn.Sequential(
            nn.Conv2d(channels, 16, 3, padding=1, bias=False), nn.BatchNorm2d(16),
            nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(16, 32, 3, padding=1, bias=False),
            nn.BatchNorm2d(32), nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.head = nn.Sequential(nn.Dropout(0.3), nn.Linear(288, 1))

    def forward(self, rgb, extra):
        return self.head(torch.cat((self.rgb(rgb), self.extra(extra)), 1))


def prepare(raw, variant, device):
    rgb = preprocess(raw, "M1A").to(device)
    if variant == "E01":
        return (rgb,)
    return rgb, feature_map(torch.as_tensor(raw, device=device), variant)


def sampling_plan(rows, seed, epochs):
    rng = random.Random(seed)
    order = np.random.RandomState(seed)
    return [[(int(j), rng.randrange(rows[j]["video"][2])) for j in order.permutation(len(rows))]
            for _ in range(epochs)]


def validation_batches(rows, arrays, variant, device):
    # Cache transformed inputs once across epochs. Fall back to host RAM on small GPUs.
    keep = device
    if device == "cuda":
        n = sum(r["video"][2] for r in rows)
        channels = {"E01": 0, "E02": 1, "E03": 64, "E03-W": 3, "E04": 1}[variant]
        if n * (3 * 128**2 + channels * 32**2) * 4 + 3 * 1024**3 > torch.cuda.mem_get_info()[0]:
            keep = "cpu"
    batches = []
    pending = []
    for r in rows:
        for frame in arrays[r["clip_id"]]:
            pending.append(frame)
            if len(pending) == 128:
                batches.append(tuple(x.to(keep) for x in prepare(np.stack(pending), variant, device)))
                pending.clear()
    if pending:
        batches.append(tuple(x.to(keep) for x in prepare(np.stack(pending), variant, device)))
    return batches


def pooled(frames):
    return {"P01": np.array([v.mean() for v in frames]),
            "P02": np.array([v.max() for v in frames]),
            "P03": np.array([np.sort(v)[-math.ceil(len(v) / 5):].mean() for v in frames])}


def metrics(y, scores):
    t = select_threshold(y, scores)
    return dict(ap=float(average_precision_score(y, scores)),
                roc_auc=float(roc_auc_score(y, scores)), threshold_logit=t,
                alerts=None if t is None else alert_stats(y, scores, t))


@torch.inference_mode()
def evaluate(net, batches, sizes, device):
    net.eval()
    z = torch.cat([net(*(x.to(device) for x in xs)).flatten() for xs in batches])
    if len(z) != sum(sizes) or not torch.isfinite(z).all():
        raise ValueError("Invalid frame scores")
    return np.split(z.cpu().numpy().astype(float), np.cumsum(sizes)[:-1])


def trial(args, variant, data, arrays, plan, metadata):
    start = monotonic()
    device = args.device
    if device == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
    out = args.out / variant
    out.mkdir()
    train, val = data["train"], data["validation"]
    y = np.array([r["y"] for r in val])
    sizes = [r["video"][2] for r in val]
    torch.manual_seed(args.seed)
    net = (SmallCNN(3) if variant == "E01" else WithFeature(variant)).to(device)
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=0.01)
    scaler = torch.amp.GradScaler("cuda", enabled=device == "cuda")
    print(variant, "preparing validation frames", sum(sizes), flush=True)
    batches = validation_batches(val, arrays, variant, device)
    history = []
    best = -1
    checkpoint = out / "best.pt"
    for epoch, order in enumerate(plan, 1):
        tick = monotonic()
        net.train()
        total = torch.zeros((), device=device)
        step = args.batch * args.accumulate
        for i in range(0, len(order), step):
            items = order[i:i + step]
            raw = np.stack([arrays[train[j]["clip_id"]][frame] for j, frame in items])
            inputs = prepare(raw, variant, device)
            labels = torch.tensor([train[j]["y"] for j, _ in items], dtype=torch.float32, device=device)
            opt.zero_grad(set_to_none=True)
            for k in range(0, len(items), args.batch):
                sl = slice(k, k + args.batch)
                with torch.autocast("cuda", enabled=device == "cuda"):
                    z = net(*(x[sl] for x in inputs)).flatten()
                    loss = F.binary_cross_entropy_with_logits(z, labels[sl], reduction="sum")
                scaler.scale(loss / len(items)).backward()
                total += loss.detach()
            scaler.step(opt)
            scaler.update()
        loss_value = total.item() / len(order)
        val_start = monotonic()
        frames = evaluate(net, batches, sizes, device)
        elapsed = monotonic() - val_start
        scores = np.array([v.mean() for v in frames])
        ap = float(average_precision_score(y, scores))
        row = dict(epoch=epoch, loss=loss_value, val_ap=ap,
                   seconds=monotonic() - tick, validation_seconds=elapsed)
        history.append(row)
        print(variant, row, flush=True)
        if ap > best:
            best, best_epoch = ap, epoch
            torch.save(net.state_dict(), checkpoint)
        if epoch - best_epoch >= args.patience:
            break
    net.load_state_dict(torch.load(checkpoint, map_location=device, weights_only=True))
    frames = evaluate(net, batches, sizes, device)
    values = {key: metrics(y, scores) for key, scores in pooled(frames).items()}
    if abs(values["P01"]["ap"] - best) > 1e-6:
        raise ValueError("Checkpoint did not reproduce validation")
    scores_file = out / "validation.json"
    dump(scores_file, [dict(clip_id=r["clip_id"], group_id=r["group_id"], y_v=r["y"],
                            logits=v.tolist()) for r, v in zip(val, frames)])
    report = dict(metadata, feature=variant, history=history, best=history[best_epoch - 1],
                  validation=values, checkpoint_sha256=digest(checkpoint),
                  validation_sha256=digest(scores_file), seconds=monotonic() - start,
                  parameters=sum(p.numel() for p in net.parameters()),
                  peak_mib=torch.cuda.max_memory_allocated()/2**20 if device == "cuda" else None)
    dump(out / "train_report.json", report)
    print("VALIDATION_ONLY", variant, values, flush=True)
    return report


def screen(args):
    if (args.model != "M1A" or not args.stage or args.balance or args.tune or args.synthetic
            or args.visual_alerts or len(set(args.screen)) != len(args.screen)):
        raise ValueError("Screening needs M1A and a fresh packed video stage, no other modes")
    if args.device == "auto":
        args.device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.set_num_threads(2)
    gpu = torch.cuda.get_device_name() if args.device == "cuda" else None
    print("M1A", args.screen, gpu, "starting cache verification", flush=True)
    tick = monotonic()
    data, files = indexes(args.cache)
    args.out.mkdir(parents=True, exist_ok=False)
    plan = sampling_plan(data["train"], args.seed, args.epochs)
    sampling = args.out / "sampling.json"
    dump(sampling, dict(ids=[r["clip_id"] for r in data["train"]], epochs=plan))
    code = {name: digest(Path(__file__).with_name(name + ".py"))
            for name in ("train", "m1a_screen", "m1a_cache", "evaluate", "media")}
    meta = dict(schema="vetra.m1a.screen.1", model="M1A", target="y_v", synthetic=False,
                seed=args.seed, epochs=args.epochs, patience=args.patience, fps=FPS,
                optimizer="AdamW", lr=0.001, weight_decay=0.01, loss="BCEWithLogits",
                batch=args.batch, accumulate=args.accumulate, device=args.device, gpu=gpu,
                torch_version=str(torch.__version__), pipeline_id="scratch-" + fingerprint(FPS),
                manifest_sha256=MANIFEST, index_sha256=INDEX_HASHES, source_sha256=code,
                sampling_sha256=digest(sampling), counts={k: len(v) for k, v in data.items()})
    arrays = stage_video(data, files, args.stage)
    meta["cache_seconds"] = monotonic() - tick
    print("STAGED", meta["counts"], meta["cache_seconds"], flush=True)
    for variant in args.screen:
        trial(args, variant, data, arrays, plan, meta)
    print("SCREEN_COMPLETE", args.screen, monotonic() - tick, flush=True)
