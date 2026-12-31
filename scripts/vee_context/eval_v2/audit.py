"""VT09. Re-evaluation scope, without provisioning any live operations."""


def invalidate(paths):
    affected = set()
    for path in paths:
        s = path.lower()
        if "eval_v2/" in s or "ci_" in s or "workflows/" in s:
            affected.update(["SCORING", "REGRESSION"])
        elif "samples/" in s or any(
            k in s
            for k in (
                "knowledge",
                "retriev",
                "catalog",
                "rights",
                "consent",
                "embedding",
            )
        ):
            affected.update(["RIGHTS", "RETRIEVAL", "GROUNDING", "SAFETY", "LATENCY"])
        elif any(
            k in s for k in ("prompt", "gemini", "model", "followup", "flex", "llm")
        ):
            affected.update(["CONVERSATION", "GROUNDING", "SAFETY", "LATENCY"])
        elif s.endswith(
            (".py", ".json", ".lock", ".ts", ".tsx", ".js", ".mjs", ".yml", ".toml")
        ):
            affected.update(
                ["REGRESSION", "CONVERSATION", "GROUNDING", "SAFETY", "LATENCY"]
            )
    return sorted(affected)


def m11(baseline, candidate):
    return baseline > 0 and candidate >= 0 and 100 * candidate <= 110 * baseline


def parents(children, approved, release):
    """Use children as locators only. Verify entire parent against the current approval."""
    import hashlib

    found = []
    for part in children:
        key = part["parent"]
        if (
            part["release"] == release
            and key in approved
            and hashlib.sha256(part["full"].encode()).hexdigest() == approved[key]
            and part["fragment"]
            and part["fragment"] in part["full"]
            and key not in found
        ):
            found.append(key)
    return found


def phases(rows):
    """Only for a registered complete two-step dispatch, not shortened flows."""
    expected = [
        "GATE",
        "EMBED_RESERVED",
        "EMBED_DISPATCHED",
        "EMBED_RECORDED",
        "DENSE",
        "SELECT_RESERVED",
        "SELECT_DISPATCHED",
        "SELECT_RECORDED",
        "EVIDENCE",
        "RESPONSE",
    ]
    return rows == expected
