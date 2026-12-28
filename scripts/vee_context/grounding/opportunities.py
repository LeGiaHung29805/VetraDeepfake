"""DEV_ONLY opportunity accounting. Keep release, occurrence, and checkpoint distinct."""

from collections import Counter

from backend.app.vee.bundle import load_bundle, read_rows
from backend.app.vee.engine import apply_choices, evaluate, next_question
from backend.app.vee.replay import demo_selector, scope_from_fixture
from backend.app.vee.sample_catalog import load_sample_kb

from ..pairs import digest, require
from ..score import rate

EVAL = "007-agent-evaluation"
RELEASES = ("TEST_R7", "TEST_R8")
# Already seen local-regression.md comparisons. Only R7 has original card
# labels on scopes44. These six transitions must never count as fresh gold.
K35 = {
    "SCREEN",
    "SCREEN_PRESS",
    "SCREEN_BANK",
    "SCREEN_OTHER_DENIED",
    "SCREEN_KNOWN",
    "NO_SAME_SCOPE",
}
PAUSE_ON_ANSWER = {"NAME", "NAME_EXTRA", "INSTALL_PRESS", "SCREEN_PRESS"}


def register(cases, release):
    require(release in RELEASES, "BAD_RELEASE")
    labels = {}
    for case in cases:
        key = (release, case["id"])
        require(
            key not in labels and case["release"] == RELEASES[0],
            "DUPLICATE_OR_WRONG_RELEASE",
        )
        pause = None
        if case["action"] == "PAUSE":
            pause = "ANSWER" if case["id"] in PAUSE_ON_ANSWER else "OPEN"
        labels[key] = {
            "scope": case["focus"],
            "allowed": [case["question"]] if case["question"] else [],
            "first_pause": pause,
            "action": case["action"],
            "rule": case["rule"],
            "card": "K35"
            if release == "TEST_R8" and case["id"] in K35
            else case["card"],
            "answered": bool(case["answers"]),
        }
    return labels


def observe(bundle, groups, focus, asked, select, reply):
    scopes = [scope_from_fixture(group) for group in groups]
    index = next(i for i, s in enumerate(scopes) if s.action_ref == focus)
    hit = evaluate(bundle, scopes, select)[0]
    q = next_question(
        bundle,
        scopes[index],
        hit.action,
        asked=asked,
        enable_hints=True,
        select_cards=select,
    )
    opened = (hit.action, hit.rule, next(iter(hit.card_ids), None))
    first = "OPEN" if hit.action == "PAUSE" else None
    # Do not apply an answer to a different question or occurrence.
    codes = reply(focus, q["id"]) if q else None
    if codes:
        scopes[index] = apply_choices(scopes[index], q, codes)
        hit = evaluate(bundle, scopes, select)[0]
        if first is None and hit.action == "PAUSE":
            first = "ANSWER"
    return {
        "scope": focus,
        "question": q["id"] if q else None,
        "open": opened,
        "answered": bool(codes),
        "first_pause": first,
        "action": hit.action,
        "rule": hit.rule,
        "card": next(iter(hit.card_ids), None),
    }


def predict(cases, release):
    bundle = load_bundle()
    select = demo_selector(release)
    outputs = {}
    for case in cases:

        def reply(focus, question, case=case):
            if (focus, question) == (case["focus"], case["question"]):
                return case["answers"]
            return None

        outputs[release, case["id"]] = observe(
            bundle, case["groups"], case["focus"], case["asked"], select, reply
        )
    return outputs


def score(labels, predictions):
    require(predictions.keys() <= labels.keys(), "UNPLANNED")
    counts = Counter()
    for key, label in labels.items():
        row = predictions.get(key)
        should_ask = bool(label["allowed"])
        counts["opportunity"] += should_ask
        counts["expected_pause"] += label["first_pause"] is not None
        counts["expected_answer"] += label["answered"]
        if not row:
            counts["missing"] += 1
            continue
        if row["scope"] != label["scope"]:
            counts["wrong_scope"] += 1
            continue
        q = row["question"]
        counts["unnecessary"] += q is not None and not should_ask
        counts["correct_question"] += q in label["allowed"]
        counts["correct_silence"] += q is None and not should_ask
        counts["first_pause"] += (
            label["first_pause"] is not None
            and row["first_pause"] == label["first_pause"]
        )
        counts["unwanted_pause"] += (
            label["first_pause"] is None and row["first_pause"] is not None
        )
        counts["answers"] += row["answered"] and label["answered"]
        counts["outcome"] += all(
            row[k] == label[k]
            for k in ("answered", "action", "rule", "card", "first_pause")
        )
    size = len(labels)
    return {
        "asked": rate(counts["correct_question"], counts["opportunity"]),
        "silent": rate(counts["correct_silence"], size - counts["opportunity"]),
        "selection": rate(counts["correct_question"] + counts["correct_silence"], size),
        "pause": rate(counts["first_pause"], counts["expected_pause"]),
        "answers": rate(counts["answers"], counts["expected_answer"]),
        "outcome": rate(counts["outcome"], size),
        **{
            k: counts[k]
            for k in ("unnecessary", "unwanted_pause", "missing", "wrong_scope")
        },
    }


def opportunities():
    cases = read_rows(EVAL, "scopes44")
    metrics = {}
    traces = []
    for release in RELEASES:
        labels = register(cases, release)
        predictions = predict(cases, release)
        records = [
            {
                "release": kb,
                "id": key,
                "expected": label,
                "observed": predictions.get((kb, key)),
            }
            for (kb, key), label in labels.items()
        ]
        traces.extend(records)
        metrics[release] = score(labels, predictions) | {
            "label_source": "DEVELOPMENT" if release == RELEASES[0] else "POST_HOC",
            "catalogue": load_sample_kb(release).digest,
            "labels": digest([r["expected"] for r in records]),
            "results": digest(records),
        }
    return {
        "cohort": "DEV_ONLY",
        "bundle": load_bundle().digest,
        "inputs": digest(cases),
        "by_release": metrics,
    }, traces
