"""Check the approved Shadow examples against the 003 rules, offline only."""

import re
from itertools import product

ASSET = {
    "AUTH": 20,
    "PAY": 20,
    "FIRST": 20,
    "SCREEN_REQUEST": 10,
    "INSTALL_REQUEST": 10,
}
PROGRESS = {"NOT_STARTED": 0, "PREPARING": 3, "PARTIAL": 7, "DONE": 10}
UNKNOWN = {"UNKNOWN", "UNASKED", "SKIP"}
BASE = {"PAUSE": 70, "VERIFY": 35}


def band(value):
    if value >= 70:
        return "HIGH"
    if value >= 35:
        return "MEDIUM"
    return "LOW"


def check_case(case, rule):
    key = case["id"]
    signals = set(case["signals"])
    operation = case["operation"]
    progress = case["progress"]
    expected = case["expected"]
    if signals & {"NO_CONTENT", "QUOTE_ONLY"}:
        assert len(signals) == 1, key
    device = operation in {"SCREEN_REQUEST", "INSTALL_REQUEST"}
    if operation == "NONE":
        assert not signals & {"PAY", "FIRST", "AUTH"}, key
        assert progress == "UNASKED", key
    else:
        assert ("APP" if device else operation) in signals, key
    if case["divisible"]:
        assert operation in {"PAY", "FIRST"}, key
    if progress == "PARTIAL":
        assert case["divisible"], key

    winner = rule(signals - {"QUOTE_ONLY"})
    assert expected["rule"] == winner["id"], key
    base = BASE.get(winner["action"])
    assert expected["base"] == base, key
    assert expected["band"] == (band(base) if base is not None else None), key

    low = high = None
    if base is None:
        state = "NA"
    elif "CONFLICT" in signals:
        state = "CONFLICT"
    elif operation == "NONE":
        state = "BASE_ONLY"
    elif progress in UNKNOWN:
        state = "RANGE"
        low = base + ASSET[operation]
        high = low + 10
    else:
        state = "EXACT"
        low = high = base + ASSET[operation] + PROGRESS[progress]
    assert expected["status"] == state, key
    assert (expected["low"], expected["high"]) == (low, high), key
    if low is not None:
        assert band(low) == band(high) == expected["band"], key


def check_risk_policy(root, cases, rule, validator):
    assert [c["id"] for c in cases] == [f"RP{i:02}" for i in range(1, 37)]
    assert {c["expected"]["rule"] for c in cases} == {f"R{i:02}" for i in range(1, 15)}
    assert {c["progress"] for c in cases} == set(PROGRESS) | UNKNOWN
    assert {c["operation"] for c in cases} == set(ASSET) | {"NONE"}
    assert [band(n) for n in (0, 34, 35, 69, 70, 100)] == [
        "LOW", "LOW", "MEDIUM", "MEDIUM", "HIGH", "HIGH"
    ]

    # Compare 70/30 using exact integers with the additive form, without rounding I.
    for action, asset, progress in product(BASE, set(ASSET.values()), PROGRESS.values()):
        rule_score = 100 if action == "PAUSE" else 50
        score = BASE[action] + asset + progress
        assert 100 * score == 70 * rule_score + 100 * (asset + progress)
        assert band(score) == band(BASE[action])
    assert 35 + max(ASSET.values()) + max(PROGRESS.values()) < 70

    # Counterfactual mixes use the same normalized impact. Scale by 30 to
    # compare each approved / experimental cutoff without floating-point drift.
    for weight, cutoff in [(100, 100), (80, 80), (70, 70), (60, 72)]:
        verify_max = 30 * (weight // 2) + (100 - weight) * 30
        pause_min = 30 * weight + (100 - weight) * 10
        assert verify_max < 30 * cutoff <= pause_min

    problem = root / "001-agent-orchestration" / "risk-score.md"
    table = re.findall(r"^\| (RP\d{2}) \| (.*) \|$", problem.read_text("utf8"), re.M)
    assert [key for key, _ in table] == [c["id"] for c in cases]
    for case, (key, row) in zip(cases, table):
        check_case(case, rule)
        expected = case["expected"]
        low, high = expected["low"], expected["high"]
        display = expected["status"]
        if low is not None:
            display = str(low) if low == high else f"{low}–{high}"
        assert row.split(" | ") == [
            case["description"], expected["rule"], case["operation"], case["progress"], display
        ], key

    # A changed input must invalidate the old expectation. Never silently accept
    # an incompatible operation, a guessed status or an unsupported partial action.
    by_id = {case["id"]: case for case in cases}
    for key, changes in [
        ("RP01", {"operation": "AUTH"}),
        ("RP01", {"progress": "DONE"}),
        ("RP01", {"signals": ["PAY", "PRESS"]}),
        ("RP13", {"progress": "NOT_STARTED"}),
        ("RP33", {"divisible": False}),
        ("RP35", {"signals": ["AUTH"]}),
    ]:
        try:
            check_case({**by_id[key], **changes}, rule)
        except AssertionError:
            continue
        raise AssertionError((key, changes))

    item_validator = validator.evolve(schema=validator.schema["properties"]["items"]["items"])
    for field in ("p1", "llm", "knowledge", "amount", "wallet_balance"):
        bad = {**cases[0], field: 1}
        assert not item_validator.is_valid(bad)

    print("Risk v1.0: 36 fixtures, 14 rules, 6 threshold probes, 11 negative checks")
