"""Predictions from one sanitized turn, never from a session, command or annotated pair."""

import json
import re
import sys
from dataclasses import asdict
from time import perf_counter

from backend.app.vee.context_vi import Target, interpret

from .pairs import blind, fold


def predict(frame):
    targets = [
        Target(
            t["index"], t["question"], t["operation"], "RETRACT" in t["allowed"], "work"
        )
        for t in frame["targets"]
    ]
    text = fold(frame["utterance"])
    # Only an explicit retrospective description can single out a past response.
    reference = None
    if re.search(
        r"\b(?:muc|phan|loi|cau) (?:ma |da |tung )*(?:ghi |bao |noi )?(?:la )?(?:da )?(?:lam )?xong\b",
        text,
    ):
        candidates = [t for t in frame["targets"] if t["current"] == "DONE"]
        if len(candidates) == 1:
            reference = candidates[0]["index"]
    result = interpret(frame["utterance"], targets, selected=reference)
    return {
        "decision": result.decision,
        "intent": result.intent,
        "reason": result.reason,
        "target": result.issue if result.issue is not None else -1,
        "selections": list(result.selections),
        **asdict(result.reading),
    }


def predict_all(batch):
    out = []
    for n, row in enumerate(batch):
        result = {}
        order = ["M0", "M1", "M2"]
        for mode in order[n % 3 :] + order[: n % 3]:
            start = perf_counter()
            data = blind(row, mode)
            mid = perf_counter()
            proposal = predict(data)
            finished = perf_counter()
            result[mode] = {
                "proposal": proposal,
                "build_ms": round((mid - start) * 1000, 4),
                "ms": round((finished - mid) * 1000, 4),
                "visible": [
                    (t["question"] + "=" + t["current"])
                    for t in data["targets"]
                    if t["current"] is not None
                ],
            }
        out.append(result)
    return out


if __name__ == "__main__":
    sys.stdout.buffer.write(
        json.dumps(
            predict_all(json.loads(sys.stdin.buffer.read())), ensure_ascii=False
        ).encode()
    )
