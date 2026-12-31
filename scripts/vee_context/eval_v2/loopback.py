"""Cross-check sanitized loopback records only after their pytest run succeeded."""

import json

from .protocol import digest, require


def summarize(folder, context):
    keys = (
        {f"CT{i:02}-{side}" for i in range(1, 13) for side in "ab"}
        if context
        else {f"{g}{i}" for g in "ABCDEF" for i in range(1, 5)}
    )
    require({p.stem for p in folder.glob("*.json")} == keys, "COVERAGE")
    contract = {"CT10-a", "CT10-b"} if context else {"E2", "E4"}
    requests = closed = followups = pause = 0
    records = []
    for key in sorted(keys):
        r = json.loads((folder / (key + ".json")).read_bytes())
        records.append(r)
        require(
            key == r["case"] and type(r["requests"]) is int and r["requests"] >= 0,
            "BAD_CASE",
        )
        requests += r["requests"]
        views = r["views"]
        if key in contract:
            require(not r["requests"] and not views, "CONTRACT_ONLY")
            continue
        require(r["requests"] > 0 and views, "NO_HTTP")
        versions = [v["version"] for v in views]
        require(versions == sorted(versions), "STALE_VIEW")
        if context:
            end = r["previews"][-1]
            require(
                end["decision"] == "READ_ONLY" and end["intent"] == "FOLLOW_UP",
                "PROBE_CHANGED",
            )
            followups += 1
            if key.startswith("CT01"):
                require(
                    any("K39" in v["cards"] for v in views)
                    and all(v["cards"] == ["K35"] for v in views if v["version"] >= 4)
                    and views[-1]["version"] == 6,
                    "STALE_SOURCE",
                )
        elif key == "C4":
            require(views[-1]["state"] == "ACTIVE", "REVIEW_C4")
        else:
            require(views[-1]["state"] == "FINALIZED" and r["events"], "INCOMPLETE")
            pause += views[-1]["action"] == "PAUSE"
        closed += views[-1]["state"] in {"STOPPED", "FINALIZED"}
    return {
        "registered": len(keys),
        "http": len(keys - contract),
        "contract": len(contract),
        "closed": closed,
        "requests": requests,
        "followups": followups,
        "final_pause": pause,
        "full_c4": "BLOCKED" if not context else None,
        "seal": digest(records),
    }
