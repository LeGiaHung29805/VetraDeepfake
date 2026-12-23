"""Paired synthetic evaluation for the policy and the deployed local question selector."""

import hashlib
import json
from collections import Counter
from math import ceil

from .bundle import load_bundle, read_rows
from .engine import ACTION_ORDER, Scope, evaluate
from .replay import demo_selector, scope_from_fixture
from .sample_catalog import load_sample_kb
from .session import Session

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


def context_comparison(bundle, rows):
    counts = Counter()
    mismatches = []
    cases = []
    issued = []
    outcomes = []
    retrieval = Counter()
    for row in rows:
        scopes = tuple(map(scope_from_fixture, row["groups"]))
        selector = demo_selector(row["release"])
        # Restore the supplied pre-question checkpoint, including its used budget.
        checkpoint = Session(bundle.digest, scopes, asked=row["asked"])
        state = checkpoint._offer(bundle, selector)
        issue = state.open_issue
        expected = row["question"]
        actual = issue.question_id if issue else None
        actual_scope = issue.action_ref if issue else None
        matches_question = actual == expected and (issue is None or actual_scope == row["focus"])
        if matches_question:
            counts["ask_match" if actual else "silence_match"] += 1
        else:
            counts["extra"] += int(expected is None)
            counts["missed"] += int(actual is None)
            counts["wrong"] += int(expected is not None and actual is not None)
            mismatches.append(
                {"id": row["id"], "expected": expected, "actual": actual, "scope": actual_scope}
            )
        issued.append(state.asked - checkpoint.asked)
        before = state.result(bundle, select_cards=selector)[0]
        # Never reuse an answer when the actual question or its scope differs.
        after_state = state
        if matches_question and issue and row["answers"]:
            after_state = state.answer(
                bundle, state.version, issue.number, row["answers"], select_cards=selector
            )
        after = after_state.result(bundle, select_cards=selector)[0]
        final_measured = not row["answers"] or after_state is not state
        card = next(iter(after.card_ids), None)
        if final_measured:
            outcomes.append((row["action"], after.action))
            retrieval["expected_primary_cards"] += row["card"] is not None
            retrieval["returned_primary_cards"] += card is not None
            retrieval["correct_primary_cards"] += card is not None and card == row["card"]
            retrieval["correct_no_card"] += card is None and row["card"] is None
        cases.append({
            "id": row["id"],
            "release": row["release"],
            "expected": {key: row[key] for key in ("question", "focus", "answers", "rule", "action", "card")},
            "question": actual,
            "question_scope": actual_scope,
            "questions_issued": after_state.asked - checkpoint.asked,
            "before": {"action": before.action, "card": next(iter(before.card_ids), None)},
            "after": {"action": after.action, "rule": after.rule, "card": card} if final_measured else None,
            "next_question": after_state.open_issue.question_id if after_state.open_issue else None,
        })
    question_summary = {
        "rows": len(rows),
        "expected_ask": sum(row["question"] is not None for row in rows),
        "expected_silence": sum(row["question"] is None for row in rows),
        "counts": {name: counts[name] for name in ("ask_match", "silence_match", "extra", "missed", "wrong")},
        "mean_initial_questions": sum(issued) / len(issued),
        "p95_initial_questions": sorted(issued)[ceil(0.95 * len(issued)) - 1],
        "mismatches": mismatches,
        "legacy_qb_b": "NOT_RUN",
    }
    return question_summary, {
        "cases": cases,
        "measured_final_snapshots": len(outcomes),
        "action": score_policy({"ENG03_44": outcomes})["ENG03_44"],
        "primary_card": dict(retrieval),
        "final_mismatches": [
            case["id"] for case in cases if case["after"] != {
                key: case["expected"][key] for key in ("action", "rule", "card")
            }
        ],
    }


def knowledge_comparison(bundle):
    selectors = {release: demo_selector(release) for release in ("TEST_R7", "TEST_R8")}
    notes = []
    pairs = []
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
        releases = {}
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
            releases[release] = {
                "expected_cards": expected,
                "cards": list(result.card_ids),
                "rule": result.rule,
                "action": result.action,
            }
            if list(result.card_ids) != expected or result.action != row["action"] or changed:
                notes.append({"id": row["id"], "release": release})
        pairs.append({
            "id": row["id"],
            "expected_action": row["action"],
            "no_kb": {"rule": baseline.rule, "action": baseline.action},
            "releases": releases,
        })
    return {
        "pairs": len(read_rows(MODULE, "kb_pairs")),
        "matched": {release: counts[release + "_matches"] for release in selectors},
        "retrieval": {release: dict(tally) for release, tally in retrieval.items()},
        "action_changes": counts["action_changes"],
        "mismatches": notes,
        "cases": pairs,
    }


def report():
    bundle = load_bundle()
    fixtures = {name: read_rows(MODULE, name) for name in ("scopes44", "benign", "kb_pairs")}
    manifest = {
        "protocol": "T007-4_DEVELOPMENT_REPLAY",
        "bundle_sha256": bundle.digest,
        "sample_kb_sha256": {rel: load_sample_kb(rel).digest for rel in ("TEST_R7", "TEST_R8")},
        "fixture_sha256": {
            name: hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
            for name, rows in fixtures.items()
        },
    }
    questions, contexts = context_comparison(bundle, fixtures["scopes44"])
    return {
        "dataset": "DEV_ONLY_SYNTHETIC",
        "bundle_sha256": bundle.digest,
        "manifest": manifest,
        "manifest_sha256": hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest(),
        "policy_comparison": benign_comparison(bundle),
        "question_regression": questions,
        "context_replay": contexts,
        "knowledge_comparison": knowledge_comparison(bundle),
        "independent_evaluation": "NOT_RUN",
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, ensure_ascii=False))
