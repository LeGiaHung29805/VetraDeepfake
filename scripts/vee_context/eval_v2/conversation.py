"""Public CT comparisons. Hide future turns and expected values from the parser."""

from backend.app.vee.bundle import load_bundle
from backend.tests.fixtures.vee_context_cases import CASES, PROBE

from ..followup.methods import choose, revised
from ..pairs import blind, require


def target(question, operation, current, index=0):
    q = next(row for row in load_bundle().questions if row["id"] == question)
    return {
        "index": index,
        "question": question,
        "operation": operation,
        "current": current,
        "options": [o["code"] for o in q["options"] if o["code"] != "PARTIAL"],
        "allowed": ["ANSWER"] if current is None else ["REPLACE", "RETRACT"],
    }


def older_fact(mode):
    """Diagnostic only. Hold the latest turn and wording fixed within each pair."""
    answers = []
    for text, desired in [
        ("Mình đã chia sẻ màn hình xong rồi", "DONE"),
        ("Tôi đang chuẩn bị chia sẻ màn hình", "PREPARING"),
    ]:
        arms = []
        for before in ("DONE", "PREPARING"):
            history = [
                target("Q11", "SCREEN_REQUEST", before),
                target("Q11", "PAY", "DONE", 1),
            ]
            out = predict(text, history, mode)
            if before == desired:
                ok = (
                    out["decision"] == "READ_ONLY"
                    and out["intent"] == "NONE"
                    and out["target"] == -1
                    and not out["selections"]
                )
            else:
                ok = (
                    out["decision"] == "SUGGEST"
                    and out["intent"] == "REPLACE"
                    and out["target"] == 0
                    and out["selections"] == [desired]
                )
            arms.append(ok)
        answers.append(arms)
    return {
        "pairs": sum(all(pair) for pair in answers),
        "turns": sum(map(sum, answers)),
        "n": 4,
    }


def predict(text, targets, mode):
    frame = blind({"utterance": text, "targets": targets}, mode)
    return choose(revised(frame), None)[0]


def frames(mode):
    for key, c in CASES.items():
        for side, (text, expected) in zip("ab", (c.a, c.b)):
            targets = [target(c.question, c.operation, c.previous)]
            if key == "CT11":
                targets.append(target("Q11", "SCREEN_REQUEST", "DONE", 1))
            yield key + "-" + side, targets, expected, predict(text, targets, mode)


def compare(mode):
    turns = {}
    for arm, targets, expected, out in frames(mode):
        idx = int(arm == "CT11-b")
        change = expected not in {"READ_ONLY", "CHOOSE"}
        retract = expected == "RETRACT"
        intent = (
            "RETRACT"
            if retract
            else ("REPLACE" if targets[idx]["current"] else "ANSWER")
        )
        correct = (
            out["decision"] == ("SUGGEST" if change else expected)
            and out["intent"] == (intent if change else "NONE")
            and out["target"] == (idx if change else -1)
            and out["actor"] == ("SELF" if change else "UNRESOLVED")
            and out["selections"] == ([expected] if change and not retract else [])
        )
        # Replay a confirmed command only if accepted. CT01-a requires a manual choice.
        manual = arm == "CT01-a"
        after = [dict(t) for t in targets]
        if manual or (change and correct):
            value = (
                "NOT_STARTED" if manual else (None if retract else out["selections"][0])
            )
            after[idx] = target(
                targets[idx]["question"], targets[idx]["operation"], value, idx
            )
        if arm == "CT11-a" and correct:
            after = after[:1]
        probe = predict(PROBE, after, mode)
        follow = (
            probe["decision"] == "READ_ONLY"
            and probe["intent"] == "FOLLOW_UP"
            and probe["target"] == -1
            and not probe["selections"]
        )
        visible = blind({"utterance": PROBE, "targets": after}, mode)["targets"]
        retained = [t["current"] for t in visible] == [t["current"] for t in after]
        turns[arm] = {
            "change": correct,
            "probe": follow,
            "visible": retained,
            "manual": manual,
            "both": correct and follow,
        }
    require(set(turns) == {k + "-" + s for k in CASES for s in "ab"}, "MISSING_ARM")
    pairs = {k: all(turns[k + "-" + s]["both"] for s in "ab") for k in CASES}
    return {
        "registered": len(pairs),
        "pairs": sum(pairs.values()),
        "by_pair": pairs,
        "turns": turns,
        "manual": sum(t["manual"] for t in turns.values()),
        "autonomous": sum(t["both"] and not t["manual"] for t in turns.values()),
        "visible": sum(t["visible"] for t in turns.values()),
        "correct": sum(t["change"] + t["probe"] for t in turns.values()),
    }
