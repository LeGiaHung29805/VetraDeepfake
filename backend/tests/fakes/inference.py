def result(mode="B3"):
    return {
        "mode": mode,
        "status": {"B3": "OK", "NONE": "ABSTAIN"}.get(mode, "DEGRADED"),
        "strategy": {"B3": "M3", "B2": "M2", "B1": "M1"}.get(mode),
        "score": 0.79 if mode == "B3" else None,
        "target": "OR" if mode == "B3" else None,
        "calibration": "c1" if mode == "B3" else None,
        "reason": None if mode == "B3" else "MISSING_CHANNEL",
    }
