"""Paired synthetic evaluation for the policy and the deployed local question selector."""

import json
from collections import Counter

from .bundle import load_bundle, read_rows
from .engine import ACTION_ORDER, Scope, evaluate
from .replay import demo_selector, replay

MODULE = "007-agent-evaluation"


def score_policy(cases):
    results = {}
    for name, predictions in cases.items():
        matrix = Counter((gold, actual) for gold, actual in predictions)
        nonpause = sum(matrix[gold, actual] for gold in ACTION_ORDER[1:] for actual in ACTION_ORDER)
        pause = sum(matrix["PAUSE", actual] for actual in ACTION_ORDER)
        fs = []
        for label in ACTION_ORDER:
            tp = matrix[label, label]
            actual = sum(matrix[gold, label] for gold in ACTION_ORDER)
            gold = sum(matrix[label, guess] for guess in ACTION_ORDER)
            fs.append(2 * tp / (actual + gold) if actual + gold else 0)
        results[name] = {
            "matrix": {
                gold: {actual: matrix[gold, actual] for actual in ACTION_ORDER}
                for gold in ACTION_ORDER
            },
            "macro_f1": sum(fs) / len(fs),
            "false_pause": {
                "count": sum(matrix[gold, "PAUSE"] for gold in ACTION_ORDER[1:]),
                "denominator": nonpause,
            },
            "missed_pause": {
                "count": sum(matrix["PAUSE", actual] for actual in ACTION_ORDER[1:]),
                "denominator": pause,
            },
        }
    return results


def benign_comparison(bundle):
    predictions = {name: [] for name in ("ENG03_44", "PAUSE_ON_VERIFY", "PAUSE_ON_AUTH_ONLY")}
    disagreements = []
    for row in read_rows(MODULE, "benign"):
        scopes = [
            Scope(
                group["ref"],
                direct=frozenset(group["direct"]),
                negated=frozenset(group["negated"]),
                quoted=bool(group["quoted"]),
            )
            for group in row["groups"]
        ]
        actual = evaluate(bundle, scopes)[0].action
        auth = any("AUTH" in scope.signals for scope in scopes)
        actions = {
            "ENG03_44": actual,
            "PAUSE_ON_VERIFY": "PAUSE" if actual == "VERIFY" else actual,
            "PAUSE_ON_AUTH_ONLY": "VERIFY" if actual == "PAUSE" and not auth else actual,
        }
        for name, action in actions.items():
            predictions[name].append((row["action"], action))
            if action != row["action"]:
                disagreements.append(
                    {
                        "id": row["id"],
                        "family": row["family"],
                        "policy": name,
                        "expected": row["action"],
                        "actual": action,
                    }
                )
    return {"metrics": score_policy(predictions), "disagreements": disagreements}


def question_comparison():
    rows = read_rows(MODULE, "scopes44")
    counts = Counter()
    mismatches = []
    for row in rows:
        result = replay(row)
        expected, actual = row["question"], result["question"]
        if actual == expected:
            counts["ask_match" if actual else "silence_match"] += 1
        else:
            counts["extra"] += int(expected is None)
            counts["missed"] += int(actual is None)
            counts["wrong"] += int(expected is not None and actual is not None)
            mismatches.append({"id": row["id"], "expected": expected, "actual": actual})
    return {
        "rows": len(rows),
        "expected_ask": sum(row["question"] is not None for row in rows),
        "expected_silence": sum(row["question"] is None for row in rows),
        "counts": {
            name: counts[name]
            for name in ("ask_match", "silence_match", "extra", "missed", "wrong")
        },
        "mismatches": mismatches,
        "legacy_qb_b": "NOT_RUN",
    }


def knowledge_comparison(bundle):
    selectors = {release: demo_selector(release) for release in ("TEST_R7", "TEST_R8")}
    notes = []
    counts = Counter()
    retrieval = {release: Counter() for release in selectors}
    policy_signals = set().union(*(row["all"] for row in bundle.rules)) | {
        "DISCLOSE",
        "RECOVER",
        "INSTALL_REQUEST",
        "SCREEN_REQUEST",
    }
    # NO_CONTENT and CONFLICT are derived by policy, and are not observations.
    policy_signals -= {"NO_CONTENT", "CONFLICT"}
    for row in read_rows(MODULE, "kb_pairs"):
        facts = frozenset(row["signals"])
        scope = Scope("ACT_A", direct=facts & policy_signals, flags=facts - policy_signals)
        baseline = evaluate(bundle, (scope,))[0]
        for release, selector in selectors.items():
            result = evaluate(bundle, (scope,), selector)[0]
            expected = row["before" if release == "TEST_R7" else "after"]
            counts[release + "_matches"] += bool(result.card_ids)
            actual_cards, expected_cards = set(result.card_ids), set(expected)
            tally = retrieval[release]
            tally["correct_cards"] += len(actual_cards & expected_cards)
            tally["returned_cards"] += len(result.card_ids)
            tally["correct_cases"] += bool(expected_cards) and actual_cards == expected_cards
            tally["eligible_cases"] += bool(expected_cards)
            tally["correct_abstentions"] += not expected_cards and not actual_cards
            tally["ineligible_cases"] += not expected_cards
            changed = (result.rule, result.action) != (baseline.rule, baseline.action)
            counts["action_changes"] += changed
            if list(result.card_ids) != expected or result.action != row["action"] or changed:
                notes.append({"id": row["id"], "release": release})
    return {
        "pairs": len(read_rows(MODULE, "kb_pairs")),
        "matched": {release: counts[release + "_matches"] for release in selectors},
        "retrieval": {release: dict(tally) for release, tally in retrieval.items()},
        "action_changes": counts["action_changes"],
        "mismatches": notes,
    }


def report():
    bundle = load_bundle()
    return {
        "dataset": "DEV_ONLY_SYNTHETIC",
        "bundle_sha256": bundle.digest,
        "policy_comparison": benign_comparison(bundle),
        "question_regression": question_comparison(),
        "knowledge_comparison": knowledge_comparison(bundle),
        "independent_evaluation": "NOT_RUN",
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, ensure_ascii=False))
