"""AP-based stopping protocol for single-channel experiments. No test-set dependencies."""
from dataclasses import dataclass, asdict
import math
from decimal import Decimal

import numpy as np
import torch

VERSION = "vetra.ap-stop.1"
MIN_EPOCHS = 15
PATIENCE = 10
MAX_EPOCHS = 100
DELTA = 0.001


@dataclass
class Progress:
    epoch: int = 0
    best_epoch: int = 0
    best_ap: float = -1.
    anchor: float = -1.
    stale: int = 0
    reason: str = "interrupted"

    def update(self, ap):
        if self.reason != "interrupted":
            raise RuntimeError("Already stopped")
        if ap is None or not math.isfinite(ap) or not 0 <= ap <= 1:
            raise ValueError("Invalid validation AP")
        self.epoch += 1
        better = ap > self.best_ap
        if better:
            self.best_ap, self.best_epoch = float(ap), self.epoch
        # Decimal string representations avoid losing equality at e.g. 0.099 -> 0.100.
        if Decimal(str(ap)) - Decimal(str(self.anchor)) >= Decimal("0.001"):
            self.stale, self.anchor = 0, float(ap)
        else:
            self.stale += 1
        if self.epoch >= MIN_EPOCHS and self.stale >= PATIENCE:
            self.reason = "early_stop"
        elif self.epoch >= MAX_EPOCHS:
            self.reason = "max_epochs"
        return better


def scheduler(optimizer):
    return torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="max", threshold_mode="abs", threshold=DELTA,
        patience=4, factor=.5)


def validate_target(labels):
    if set(np.asarray(labels).tolist()) != {0, 1}:
        raise ValueError("Both binary classes required")


def advance(state, sched, ap):
    lr = sched.optimizer.param_groups[0]["lr"]
    better = state.update(ap)
    if state.reason == "interrupted":
        sched.step(ap)
    return better, dict(epoch=state.epoch, val_ap=float(ap), lr=lr, anchor=state.anchor,
                        stale=state.stale, best_epoch=state.best_epoch,
                        next_lr=sched.optimizer.param_groups[0]["lr"],
                        scheduler_bad_epochs=sched.num_bad_epochs)


def replay(history, initial_lr):
    """Recompute every stopping and LR decision independently of checkpoint state."""
    state = Progress()
    sched = scheduler(torch.optim.SGD([torch.zeros(())], lr=initial_lr))
    for saved in history:
        _, expected = advance(state, sched, saved["val_ap"])
        if any(saved[k] != v for k,v in expected.items()):
            raise ValueError("Inconsistent AP or LR history")
    return asdict(state)


def eligible(report):
    if (report.get("protocol") != VERSION or report.get("synthetic", True)
            or report.get("reason") != "early_stop"):
        return False
    state = replay(report["history"], report["config"]["lr"])
    return (state["reason"] == "early_stop" and state["epoch"] == report["stop_epoch"]
            and state["best_epoch"] == report["best_epoch"] and state["best_ap"] == report["best_ap"]
            and bool(report.get("checkpoint_sha256")) and bool(report.get("validation_sha256")))
