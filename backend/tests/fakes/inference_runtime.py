"""TEST_ONLY fixed observations. No ML, checkpoint loading or training imports."""

import time

from backend.app.inference.channels import (
    AdapterBinding,
    DecodedClip,
    NativeAdapter,
    Observation,
    Window,
    measure,
)


def measured(task, *, mode="B3"):
    adapters = {}
    for branch in task.bundle.manifest.branches:
        absent = (
            mode == "NONE"
            or (mode == "B1" and branch.kind == "M2")
            or (mode == "B2" and branch.kind == "M1")
        )
        value = Observation(
            class_order=branch.class_order,
            windows=()
            if absent
            else (Window(start_ms=0, end_ms=task.context.duration_ms, logits=(0.0, 2.0)),),
            quality=None if absent else 0.8,
            reason=("NO_FACE" if branch.kind == "M1" else "NO_VOICE") if absent else None,
        )
        binding = AdapterBinding(
            kind=branch.kind,
            model_version=branch.model_version,
            weights_sha256=branch.weights.sha256,
            transform_version=branch.transform_version,
            transform_sha256=branch.transform_sha256,
            aggregation_version=branch.aggregation_version,
            quality_version=task.bundle.manifest.fusion.quality_version,
            class_order=branch.class_order,
            device=task.config.device,
            dtype=task.config.dtype,
            synthetic=True,
        )
        adapters[branch.kind] = NativeAdapter(binding, lambda clip, value=value: value)
    clip = DecodedClip(
        request_id=task.context.request_id,
        source_sha256=task.context.source_sha256,
        duration_ms=task.context.duration_ms,
        synthetic=True,
        payload=b"TEST_ONLY",
    )
    return {"channels": measure(clip, task.bundle, task.config, adapters)}


def delayed(task):
    time.sleep(7)
    return measured(task)


def times_out(task):
    time.sleep(30)
    return measured(task)


def consumes_memory(task):
    block = bytearray(task.config.ram_bytes * 2)
    return measured(task) if block else None


def abandon_process(task, ready, release):
    """Crash a disposable supervisor; OS must close its non-inherited job handle."""
    import os

    from backend.app.inference.execution import ProcessExecutor

    handle = ProcessExecutor(delayed).start(task)
    ready.send(handle.process.pid)
    release.wait(10)
    os._exit(17)
