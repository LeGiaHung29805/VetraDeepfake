"""Trainable original Xception and exact four-region SHAP for clip logits."""

import hashlib
import json
import math
import types
from pathlib import Path

import numpy as np
import torch
from assets import verify
from media import tensor
from pipeline import dump
from torch import nn

REGIONS = ("top_left", "top_right", "bottom_left", "bottom_right")
SOURCE = Path(__file__).parent.parent / "artifacts" / "arch-source"


class XceptionScore(nn.Module):
    def __init__(self, seed, source=SOURCE):
        super().__init__()
        code = verify(source, "vision.py").read_text(encoding="utf8")
        code = code.replace("from metrics.registry import BACKBONE", "").replace(
            '@BACKBONE.register_module(module_name="xception")', ""
        )
        mod = types.ModuleType("pinned_xception")
        # Only the module with the pinned SHA-256 above can reach this call.
        exec(compile(code, "pinned_xception", "exec"), mod.__dict__)  # noqa: S102
        torch.manual_seed(seed)
        self.base = mod.Xception(
            {"num_classes": 2, "mode": "original", "inc": 3, "dropout": False}
        )
        torch.manual_seed(seed)
        self.base.last_linear.reset_parameters()

    def forward(self, x):
        z, _ = self.base(x)
        return z[:, 1] - z[:, 0]


def x_scores(net, raw, device):
    return (
        torch.cat(
            [
                net(tensor(raw[k : k + 32], True, device)).flatten().cpu()
                for k in range(0, len(raw), 32)
            ]
        )
        .numpy()
        .astype(float)
    )


@torch.inference_mode()
def x_validation(net, rows, arrays, device):
    net.eval()
    pieces = []
    pending = []
    for row in rows:
        frames = arrays[row["clip_id"]]
        if len(frames) != row["video"][2] or len(frames) < 2:
            raise ValueError("Incomplete video")
        pending.extend(frames)
        while len(pending) >= 32:
            pieces.append(x_scores(net, np.stack(pending[:32]), device))
            del pending[:32]
    if pending:
        pieces.append(x_scores(net, np.stack(pending), device))
    lengths = [r["video"][2] for r in rows]
    return np.array(
        [x.mean() for x in np.split(np.concatenate(pieces), np.cumsum(lengths)[:-1])]
    )


def select_clips(rows):
    chosen = []
    seen = set()
    for target in (0, 1):
        pool = sorted(
            (r for r in rows if r["y"] == target),
            key=lambda r: hashlib.sha256(("44/" + r["clip_id"]).encode()).digest(),
        )
        for r in pool:
            if r["group_id"] in seen:
                continue
            seen.add(r["group_id"])
            chosen.append(r)
            if len(chosen) == 8 * (target + 1):
                break
        if len(chosen) != 8 * (target + 1):
            raise ValueError("Insufficient validation groups")
    return chosen


def shapley(values):
    v = np.asarray(values, dtype=float)
    if v.shape != (16,) or not np.isfinite(v).all():
        raise ValueError("Expected 16 finite coalition logits")
    phi = np.array(
        [
            sum(
                (v[s | bit] - v[s]) / (4 * math.comb(3, s.bit_count()))
                for s in range(16)
                if not s & bit
            )
            for bit in (1, 2, 4, 8)
        ]
    )
    if abs(v[0] + phi.sum() - v[-1]) > 1e-7:
        raise ValueError("SHAP additivity failed")
    return phi


def masked(raw, mask):
    out = raw.copy()
    h, w = raw.shape[1:3]
    for i in range(4):
        if not mask & (1 << i):
            a, b = divmod(i, 2)
            out[:, a * h // 2 : (a + 1) * h // 2, b * w // 2 : (b + 1) * w // 2] = 128
    return out


@torch.inference_mode()
def explain(net, rows, arrays, trial, device, out, report):
    from train_ap import inputs

    net.eval()
    expected = {
        r["clip_id"]: r["logit"]
        for r in json.loads((out / "validation.json").read_bytes())
    }
    details = []
    for row in select_clips(rows):
        cid = row["clip_id"]
        raw = arrays[cid]
        values = []
        for mask in range(16):
            data = masked(raw, mask)
            z = torch.cat(
                [
                    net(*inputs(data[k : k + 32], trial, device)).flatten().cpu()
                    for k in range(0, len(raw), 32)
                ]
            )
            values.append(z.double().mean().item())
        phi = shapley(values)
        details.append(
            {
                "clip_id": cid,
                "values": values,
                "phi": phi.tolist(),
                "error": abs(values[-1] - expected[cid]),
            }
        )
    dump(
        out / "shap.json",
        {
            "regions": REGIONS,
            "background": 128,
            "trial": trial,
            "checkpoint_sha256": report["checkpoint_sha256"],
            "details": details,
        },
    )
    print("SHAP", trial, len(details), max(d["error"] for d in details), flush=True)
