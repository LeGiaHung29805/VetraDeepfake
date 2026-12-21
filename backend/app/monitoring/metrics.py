"""008 calculators: nearest-rank percentiles, explicit samples, no external providers."""

import math
import os


def distribution(values):
    values = list(values)
    valid = sorted(
        float(x)
        for x in values
        if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x >= 0
    )
    n = len(valid)
    return {
        "n": n,
        "missing": len(values) - n,
        "p50_ms": valid[math.ceil(0.5 * n) - 1] if n else None,
        "p95_ms": valid[math.ceil(0.95 * n) - 1] if n else None,
        "reason": None if n else "NO_VALID_SAMPLES",
    }


def summarize(cases, finalizations, events, channels):
    # A source can redeliver the same ID. Deduplicate before counting or joining.
    unique = {str(x["event_id"]): x for x in events}
    events = list(unique.values())
    ids = {str(x["request_id"]) for x in cases}
    completed = [x for x in events if x["kind"] == "COMPLETE"]
    errors = [x for x in events if x["kind"] in ("ERROR", "TIMEOUT")]
    finalized = {(str(x["request_id"]), x["revision"]) for x in finalizations}
    count = lambda kind: sum(x["kind"] == kind for x in events)
    duplicate_deliveries = sum(max(0, x.get("deliveries", 1) - 1) for x in events)
    result = {
        "cases": len(ids),
        "finalizations": len(finalized),
        "finalized_cases": len({r for r, _ in finalized}),
        "unfinalized_cases": len(ids - {r for r, _ in finalized}),
        "accepted": count("ACCEPTED"),
        "rejected": count("REJECTED"),
        "attempts": count("ACCEPTED") + count("REJECTED") + count("DUPLICATE"),
        "retries": count("RETRY"),
        "duplicate_commands": count("DUPLICATE"),
        "duplicate_deliveries": duplicate_deliveries,
        "error_events": len(errors),
        "affected_cases": len(
            {str(x["request_id"]) for x in errors if x["request_id"] is not None}
        ),
        "timeout_events": count("TIMEOUT"),
        "timeout_cases": len(
            {
                str(x["request_id"])
                for x in errors
                if x["kind"] == "TIMEOUT" and x["request_id"] is not None
            }
        ),
        "completed": count("COMPLETE"),
    }
    latency = {
        phase: distribution(x.get(phase + "_ms") for x in completed)
        for phase in ("wait", "process", "total")
    }
    coverage = {}
    for channel in ("visual", "audio", "sync"):
        observed = {
            str(x["request_id"]): x
            for x in channels
            if x["channel"] == channel and str(x["request_id"]) in ids
        }
        usable = sum(x["usable"] is True for x in observed.values())
        n = len(observed)
        coverage[channel] = {
            "usable": usable,
            "observed": n,
            "unobserved": len(ids) - n,
            "ratio": usable / n if n else None,
            "reason": ("PARTIAL_OBSERVATIONS" if n < len(ids) else None)
            if n
            else "NO_OBSERVATIONS",
        }
    groups = []
    buckets = {}
    for item in completed:
        key = (
            item["environment"],
            item["device"],
            item["worker_count"],
            str(item["model_id"]) if item["model_id"] else None,
        )
        buckets.setdefault(key, []).append(item)
    for (environment, device, workers, model), selected in sorted(
        buckets.items(), key=lambda x: str(x[0])
    ):
        rss = [x["ram_peak_bytes"] for x in selected if x.get("ram_peak_bytes") is not None]
        vram = [x["vram_peak_bytes"] for x in selected if x.get("vram_peak_bytes") is not None]
        kinds = {
            x.get("memory_kind") or "PROCESS_HIGH_WATER"
            for x in selected
            if x.get("ram_peak_bytes") is not None
        }
        groups.append(
            {
                "environment": environment,
                "device": device,
                "workers": workers,
                "model_id": model,
                "latency": {
                    p: distribution(x.get(p + "_ms") for x in selected)
                    for p in ("wait", "process", "total")
                },
                "ram_peak_bytes": max(rss) if rss else None,
                "ram_reason": (next(iter(kinds)) if len(kinds) == 1 else "MIXED_MEASUREMENTS")
                if rss
                else "NOT_MEASURED",
                "vram_peak_bytes": max(vram) if vram else None,
                "vram_reason": None
                if vram
                else ("CPU_ONLY" if device == "cpu" else "NOT_MEASURED"),
            }
        )
    return {"counts": result, "latency": latency, "coverage": coverage, "groups": groups}


def process_peak_rss():
    """Process high-water RSS, not a claim of per-job isolated memory usage."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class Memory(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                    (k, ctypes.c_size_t)
                    for k in (
                        "peak",
                        "working",
                        "quota_peak_paged",
                        "quota_paged",
                        "quota_peak_nonpaged",
                        "quota_nonpaged",
                        "pagefile",
                        "peak_pagefile",
                    )
                ]

            value = Memory()
            value.cb = ctypes.sizeof(value)
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            psapi = ctypes.WinDLL("psapi", use_last_error=True)
            psapi.GetProcessMemoryInfo.argtypes = [
                wintypes.HANDLE,
                ctypes.POINTER(Memory),
                wintypes.DWORD,
            ]
            if psapi.GetProcessMemoryInfo(
                kernel.GetCurrentProcess(), ctypes.byref(value), value.cb
            ):
                return int(value.peak)
            return None
        import resource
        import sys

        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * (
            1 if sys.platform == "darwin" else 1024
        )
    except (OSError, ImportError, AttributeError):
        return None
