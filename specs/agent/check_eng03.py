"""Offline assertions for the review fixtures only. No runtime imports."""

from copy import deepcopy
from itertools import combinations

PROFILE = "ENG03_44"
DEVICE = {"INSTALL_REQUEST", "SCREEN_REQUEST"}
ORDER = ["PAUSE", "VERIFY", "INSUFFICIENT", "NO_MATCH"]


def effective_bank(index):
    bank = index["questions"].copy()
    for key, row in index["questions44"].items():
        # Preserve no options, explanations or hint dependencies from QB-C.2.
        options = [
            {
                "code": code,
                "label": label,
                "fact": {"event": row["yes"], "value": code},
                "context": None,
                "signal": None,
            }
            for code, label in zip(
                row["options"], ["Có", "Không", "Chưa rõ"], strict=True
            )
        ]
        assert row["profile"] == PROFILE and row["sources"]
        bank[key] = dict(
            row,
            options=options,
            mode="ACTIVE",
            any=[],
            card_gates=[],
            target=row["scope"] if row["scope"] in DEVICE else row["yes"],
            context_key=None,
            exclusive=[],
            max_choices=1,
        )
    return bank


def check_catalog(root, bank, legacy, answer_valid):
    text = next(root.glob("004*/catalog44.md")).read_text("utf8")
    assert text.count("\n## Q") == len(bank) == 18
    assert sum(len(q["options"]) for q in bank.values()) == 88
    assert [
        q["id"] for q in sorted(bank.values(), key=lambda x: x["rank"]) if q["rank"]
    ] == (
        [
            "Q01",
            "Q12",
            "Q13",
            "Q14",
            "Q03",
            "Q04",
            "Q15",
            "Q02",
            "Q10",
            "Q17",
            "Q19",
            "Q16",
            "Q09",
            "Q05",
            "Q18",
            "Q08",
        ]
    )
    accepted = total = 0
    for key, row in bank.items():
        section = text.split("## " + key + " · ")[1].split("\n## Q")[0]
        assert section.startswith(row["prompt"] + "\n"), key
        assert row["reason"] in section and row["help"] in section, key
        assert section.count("\n| ") == len(row["options"]) + 1, key
        codes = [o["code"] for o in row["options"]]
        for opt in row["options"]:
            assert f"| {opt['label']} | {opt['code']} |" in section, (key, opt["code"])
        for n in range(len(codes) + 1):
            for group in combinations(codes, n):
                allowed = n == 1 or (
                    key == "Q08"
                    and 2 <= n <= 5
                    and not set(group) & {"NONE", "UNKNOWN"}
                )
                assert answer_valid(key, list(group), PROFILE) == allowed, (key, group)
                total += 1
                accepted += int(allowed)
        assert answer_valid(key, ["SKIP"], PROFILE)
        assert not answer_valid(key, [codes[0], codes[0]], PROFILE)
        assert not answer_valid(key, ["INVALID"], PROFILE)
        for code in {o["code"] for o in legacy[key]["options"]} - set(codes):
            assert not answer_valid(key, [code], PROFILE), (key, code)
    assert accepted == 114 and not answer_valid("Q06", ["UNKNOWN"], PROFILE)
    print(
        f"ENG03_44: 18 questions, 88 choices, {accepted}/{total} subsets accepted (including empty input in denominator)"
    )


def scoped_signals(group):
    # Conflict is local to one operation. Project onto APP only afterwards.
    direct, neg, yes, no = [
        set(group[k]) for k in ("direct", "negated", "confirmed", "denied")
    ]
    assert not yes & no, group["action_ref"]
    pos = direct | yes
    facts = pos - DEVICE
    if pos & DEVICE:
        facts.add("APP")
    if (direct & no) or (neg & yes) or (direct & neg):
        facts.add("CONFLICT")
    if not (direct | neg | yes | no) - {"DUBBED"} and not group["quoted"]:
        facts.add("NO_CONTENT")
    return facts, direct | neg | yes | no


def winner(groups, rule):
    hits = [(rule(scoped_signals(g)[0]), g) for g in groups]
    return min(
        hits,
        key=lambda pair: (
            ORDER.index(pair[0]["action"]),
            pair[0]["rank"],
            pair[1]["action_ref"],
        ),
    )


def apply_choices(group, question, codes):
    if codes == ["SKIP"]:
        return
    options = {o["code"]: o for o in question["options"]}
    for code in codes:
        opt = options[code]
        fact = opt["fact"]
        if fact and fact["value"] in {"YES", "NO"}:
            field = "confirmed" if fact["value"] == "YES" else "denied"
            target = question["target"]
            assert fact["event"] == ("APP" if target in DEVICE else target)
            if target not in group[field]:
                group[field].append(target)
        if opt["signal"]:
            group["flags"].append(opt["signal"])
        if question["id"] == "Q08" and code not in {"NONE", "UNKNOWN"}:
            group["flags"].append(
                "AI_DECLARED" if code.startswith("AI_") else "OTHER_DECLARED"
            )


def guidance(index, group, action, release):
    signals, _ = scoped_signals(group)
    facts = signals | set(group["flags"])
    pos = set(group["direct"] + group["confirmed"])
    available = set(release["active"]) - set(release["withdrawn"])
    if "INSTALL_REQUEST" not in pos:
        available -= {"K07", "K19", "K20"}
    if "EXPECTED_RECIPIENT_DIFF" not in facts:
        available.discard("K08")
    candidates = [
        c
        for c in index["cards"].values()
        if c["id"] in available
        and action in c["actions"]
        and set(c["requires"]) <= facts
        and not facts.intersection(c["blocks"])
    ]
    card = min(candidates, key=lambda c: c["priority"])["id"] if candidates else None
    # Only the leads exercised by these fixtures. No text generation.
    lead = "BASE_" + action
    for key in ["AUTH_NOW", "PAY_NOW", "MISMATCH_NOW", "PAY_CHECK"]:
        template = index["templates"][key]
        if key == "MISMATCH_NOW" and card != "K08":
            continue
        if template["action"] == action and set(template["requires"]) <= facts:
            lead = key
            break
    assert index["templates"][lead]["action"] == action
    return card, lead


def check_profile(root, db, index, choose, answer_valid, rule, rejects):
    bank = effective_bank(index)
    check_catalog(root, bank, index["questions"], answer_valid)
    check_selection(bank, choose)
    check_evidence(db["evidence44"], index["scopes44"], rejects)
    cases = db["scopes44"]
    assert len(cases) == 33
    for case in cases:
        groups = deepcopy(case["groups"])
        by_ref = {g["action_ref"]: g for g in groups}
        assert len(by_ref) == len(groups), case["id"]
        focus = by_ref[case["focus"]]
        facts, known = scoped_signals(focus)
        initial, _ = winner(groups, rule)
        question = choose(
            facts | set(focus["flags"]),
            known,
            initial["action"],
            set(),
            case["asked"],
            case["release"],
            bank=bank,
        )
        assert question == case["question"], (case["id"], question)
        if question:
            assert answer_valid(question, case["answers"], PROFILE), case["id"]
            apply_choices(focus, bank[question], case["answers"])
        else:
            assert not case["answers"], case["id"]
        hit, group = winner(groups, rule)
        card, lead = guidance(
            index, group, hit["action"], index["release"][case["release"]]
        )
        got = (hit["id"], hit["action"], card, lead)
        assert got == tuple(case[k] for k in ("rule", "action", "card", "lead")), (
            case["id"],
            got,
        )
    for change in [
        {"profile": "QB-C.2"},
        {"external_calls": 1},
        {"asked": 4},
        {"groups": [dict(cases[0]["groups"][0], direct=["MISMATCH"])]},
    ]:
        rejects("scopes44", dict(cases[0], **change))
    print(
        f"ENG03_44: {len(cases)} scoped examples checked with TEST_R7 and local leads"
    )


def check_selection(bank, choose):
    # Independent minimal contexts for the 16 active and 2 on-demand questions.
    examples = {
        "Q01": "PERSONAL AUTH_UNCLEAR",
        "Q02": "PERSONAL RECOVER",
        "Q03": "PERSONAL PAY PRESS_GAP",
        "Q04": "PERSONAL PAY RECIPIENT_PRESENT",
        "Q05": "ORIGIN_GAP",
        "Q07": "OPEN_SOURCE",
        "Q08": "POST_VISIBLE DISCLOSURE_GAP",
        "Q09": "PERSONAL PAY AGREEMENT_GAP",
        "Q10": "PERSONAL PAY CHECK_GAP",
        "Q11": "OPEN_HELP ACTION_BOUND PAY",
        "Q12": "AUDIENCE_GAP DELIVERY_PRESENT",
        "Q13": "PERSONAL PAYMENT_GAP",
        "Q14": "PERSONAL DEVICE_GAP",
        "Q15": "PERSONAL SUPPORT_UNVERIFIED ACCESS_GAP",
        "Q16": "PERSONAL PAY FAMILY_GAP CHECK_UNREACHABLE",
        "Q17": "PERSONAL PAY FEE_REASON_GAP",
        "Q18": "COMPARISON_GAP SECOND_COPY_SEEN",
        "Q19": "PERSONAL PAY QR_PAYMENT_GAP",
    }

    def pick(values, *, seen=(), known=(), count=0, paused=False):
        state = "VERIFY" if "PAY" in values else "INSUFFICIENT"
        return choose(
            values,
            set(known),
            "PAUSE" if paused else state,
            set(seen),
            count,
            "TEST_R7",
            bank=bank,
        )

    assert set(examples) == set(bank)
    for key, inputs in examples.items():
        facts = set(inputs.split())
        assert pick(facts) == key, key
        assert pick(facts, seen=[key]) is None
        for flag in ["CLOSED", "NO_RIGHTS", "PENDING", "REVIEW_SCOPE"]:
            assert pick(facts | {flag}) is None, (key, flag)
        for item in facts:
            assert pick(facts - {item}) is None, (key, item)
        if bank[key]["mode"] == "ACTIVE":
            assert pick(facts, count=3) is None
            assert pick(facts, paused=True) is None
            assert pick(facts | {"STOPPED"}) is None
            assert pick(facts | {"DISABLED"}) is None
            known = bank[key]["target"] or bank[key]["context_key"]
            assert known and pick(facts, known=[known]) is None
        else:
            assert pick(facts, count=3, paused=True) == key
    both = {"PERSONAL", "DEVICE_GAP", "ACCESS_GAP", "SUPPORT_UNVERIFIED"}
    assert pick(both) == "Q14"
    assert pick(both, known=["INSTALL_REQUEST"], seen=["Q14"], count=1) == "Q15"
    assert pick({"PERSONAL", "PAY", "PRESS_GAP", "RECIPIENT_PRESENT"}) == "Q03"
    assert pick({"POST_VISIBLE", "DISCLOSURE_GAP", "ORIGIN_GAP"}) == "Q05"
    assert pick({"COMPARISON_GAP", "SECOND_COPY_SEEN", "HINTS_OFF"}) is None
    print("ENG03_44: all 18 selection contexts and exclusion checks passed")


def check_evidence(events, examples, rejects):
    """Compare pre-annotated evidence to the independently authored pre-answer groups."""
    fields = {
        "DIRECT": "direct",
        "NEGATED": "negated",
        "YES": "confirmed",
        "NO": "denied",
    }
    actual = {}
    assert len(events) == len({e["event_id"] for e in events}) == 20
    for row in events:
        cid, ref = row["case_id"], row["action_ref"]
        assert ref in {g["action_ref"] for g in examples[cid]["groups"]}, row[
            "event_id"
        ]
        assert row["start_ms"] is None or row["start_ms"] < row["end_ms"], row[
            "event_id"
        ]
        group = actual.setdefault((cid, ref), {k: set() for k in fields.values()})
        if row["status"] == "PENDING":
            assert any(
                "PENDING" in g["flags"]
                for g in examples[cid]["groups"]
                if g["action_ref"] == ref
            )
        if row["status"] != "ACTIVE" or row["label"] == "SYNC":
            continue
        if row["polarity"] == "QUOTED":
            group["quoted"] = True
        elif row["polarity"] in fields:
            group[fields[row["polarity"]]].add(row["aspect"] or row["label"])
    covered = {cid for cid, _ in actual}
    assert len(covered) == 11
    for cid in covered:
        for expected in examples[cid]["groups"]:
            group = actual[cid, expected["action_ref"]]
            assert all(group[k] == set(expected[k]) for k in fields.values()), cid
            assert group.get("quoted", False) == expected["quoted"], cid
    for change in [
        {"label": "MISMATCH"},
        {"label": "APP"},
        {"end_ms": None},
        {"label": "SYNC"},
        {"status": "PENDING"},
        {"confidence": 1.2},
        {"source": "SELF_REPORT"},
        {"evidence_ids": []},
    ]:
        rejects("evidence44", dict(events[0], **change))
    print(
        f"ML0: {len(events)} annotated records linked to {len(covered)} scopes44 cases"
    )
