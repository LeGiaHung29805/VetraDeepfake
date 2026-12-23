"""Static review only. Python 3.10+, jsonschema 4. No backend, provider or network."""

import json
import re
import sys
import unicodedata
from itertools import combinations, product
from pathlib import Path

from check_eng03 import check_profile
from check_r8 import run_review
from check_risk_policy import check_risk_policy
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent
if not __debug__:
    sys.exit("Run without -O")


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return result


def read_json(path):
    return json.loads(path.read_text("utf8"), object_pairs_hook=unique_object)


db, validators = {}, {}
for p in sorted(ROOT.glob("0*/samples/*.json")):
    contract = p.parents[1] / "contracts" / (p.stem + ".schema.json")
    assert p.stem not in db, p
    schema = read_json(contract)
    Draft202012Validator.check_schema(schema)
    check = Draft202012Validator(schema, format_checker=FormatChecker())
    data = read_json(p)
    assert data["kind"] == p.stem, p
    check.validate(data)
    db[p.stem] = data["items"]
    validators[p.stem] = check
    for field in ("id", "client_event"):
        if field in data["items"][0]:
            assert len({x[field] for x in data["items"]}) == len(data["items"]), p
assert len(db) == len(list(ROOT.glob("0*/contracts/*.schema.json")))
index = {k: {x["id"]: x for x in rows} for k, rows in db.items() if "id" in rows[0]}
for rows in db.values():
    for x in rows:
        assert set(x.get("sources", [])) <= index["sources"].keys()
qbank = index["questions"]
assert set(qbank) == {f"Q{i:02}" for i in range(1, 20) if i != 6}
assert sorted(q["rank"] for q in qbank.values() if q["mode"] == "ACTIVE") == list(
    range(1, 17)
)
assert {q["id"] for q in qbank.values() if q["mode"] == "ON_DEMAND"} == {"Q07", "Q11"}
for q in qbank.values():
    assert (q["id"] == "Q08") == (q["selection"] == "MULTI")
    assert len({o["code"] for o in q["options"]}) == len(q["options"])
    for o in q["options"]:
        assert (o["fact"] or {}).get("event") == (
            None if o["code"] == "NOT_APPLICABLE" else q["target"]
        )
        if o["context"]:
            assert o["context"] == {"key": q["context_key"], "value": o["code"]}
        if o["code"] == "UNKNOWN":
            assert (
                not o["context"]
                and (o["fact"] or {}).get("value", "UNKNOWN") == "UNKNOWN"
            )
for row in db["context"]:
    if row["previous"]:
        prev = index["context"][row["previous"]]
        assert (
            prev["entry"]["key"] == row["entry"]["key"]
            and prev["revision"] < row["revision"]
        )
        assert all(row[k] == prev[k] for k in ("request", "action_ref"))
for item in db["cards"]:
    assert not item["question"] or item["question"] in qbank
    assert not item["provider_allowed"] and item["state"] == "DRAFT"
for rel in db["release"]:
    assert not set(rel["active"]) & set(rel["withdrawn"])
    assert "K04" not in rel["active"]
    assert not rel["parent"] or rel["parent"] in index["release"]
for t in db["templates"]:
    if t["action"] != "*":
        assert t["fallback"] == (
            None if t["id"].startswith("BASE_") else "BASE_" + t["action"]
        )
    assert set(t["slots"]) == set(re.findall(r"{(\w+)}", t["text"]))
for x in db["explanation"]:
    assert index["templates"][x["base"]]["action"] == x["action"]
    assert all(
        set(line["refs"]) <= {e["ref"] for e in x["allowed"]} for line in x["output"]
    )
    assert x["lookup"] == "MISS" and x["action"] == "VERIFY"
    assert {e["kind"] for e in x["allowed"]} == {"OBSERVED", "CONFIRMED"}
    assert all(e["meaning"] not in index["cards"] for e in x["allowed"])
flags = {
    "authorized",
    "provider_rights",
    "user_opt_in",
    "explanation_requested",
    "enabled",
    "finalized",
    "no_pending",
    "current",
    "not_stopped",
    "evidence_agrees",
    "confirmed_context",
    "sufficient_evidence",
    "budget_free",
    "within_cost",
}
gate_ok = dict(
    action="VERIFY",
    lookup="MISS",
    flow="STANDARD",
    op="FINALIZE",
    **dict.fromkeys(flags, True),
)
covered = set()


def rejects(kind, row):
    payload = {
        "format": "vee-review/0.4",
        "scope": "DRAFT_ONLY",
        "kind": kind,
        "locale": "vi",
        "items": [row],
    }
    assert not validators[kind].is_valid(payload), (
        kind,
        row.get("id", row.get("issue")),
    )


for row in db["eligibility"]:
    differences = {(k, row[k]) for k, v in gate_ok.items() if row[k] != v}
    assert row["simulated_dispatches"] == int(not differences)
    if len(differences) == 1:
        covered.update(differences)
    rejects(
        "eligibility", dict(row, simulated_dispatches=1 - row["simulated_dispatches"])
    )
assert covered == {(k, False) for k in flags} | {
    (k, v)
    for k, vals in {
        "lookup": "MATCH HINT ERROR QUARANTINE REVOKED",
        "action": "PAUSE INSUFFICIENT NO_MATCH",
        "flow": "SKIP MFI_01",
        "op": "ASK EDIT REPLAY VIEW REFINALIZE",
    }.items()
    for v in vals.split()
}
assert [g["id"] for g in db["eligibility"] if g["simulated_dispatches"]] == [
    "ALLOW_VERIFY"
]
for group in ("session", "budget"):
    counts = {}
    for x in db[group]:
        prev = counts.get(x["request"], (0, 0))
        assert (
            prev[0] <= x["reserved"] <= 1
            and prev[1] <= x["dispatches"] <= x["reserved"]
        )
        if group == "session":
            assert x["explain_used"] == x["reserved"]
            if (x["reserved"], x["dispatches"]) != prev:
                assert (
                    x["action"] == "VERIFY"
                    and x["finalized"]
                    and not x["pending"]
                    and x["op"] == "FINALIZE"
                )
        if group == "budget":
            assert x["reserved"] - prev[0] == int(x["op"] == "RESERVE")
            assert x["dispatches"] - prev[1] == int(x["op"] == "DISPATCH")
            if x["op"] == "DISPATCH":
                assert prev == (1, 0)
            if x["op"] in ("TIMEOUT", "CRASH", "EDIT", "REFINALIZE"):
                assert x["view"] != "ENRICHED"
        counts[x["request"]] = x["reserved"], x["dispatches"]
assert counts == {"R1": (1, 1), "R2": (1, 1), "R3": (0, 0), "R4": (1, 0)}
rejects("session", dict(db["session"][0], dispatches=1))
assert len(db["routes"]) == 21 and len(db["budget"]) == 18
assert {r["outcome"] for r in db["routes"]} >= {
    "VALID",
    "TIMEOUT",
    "UNSUPPORTED",
    "OWNER_LOST",
    "RETRACTED",
    "BAD_REF",
    "NETWORK",
}
for step in db["routes"]:
    g = index["eligibility"][step["gate"]]
    assert (g["action"], g["lookup"], g["simulated_dispatches"]) == (
        step["action"],
        step["lookup"],
        step["dispatches"],
    )
    if step["dispatches"]:
        assert step["lookup"] == "MISS" and step["action"] == "VERIFY"
        rejects("routes", dict(step, lookup="MATCH"))
        rejects("routes", dict(step, action="PAUSE"))
    assert (step["view"] == "ENRICHED") == (step["outcome"] == "VALID")
rejects("explanation", dict(db["explanation"][0], lookup="MATCH"))
rejects("responses", dict(index["responses"]["OUT_2"], card="K10", lookup="MATCH"))


def rule(facts):
    return next(r for r in db["rules"] if set(r["all"]) <= facts)


assert [r["rank"] for r in db["rules"]] == list(range(1, 15))
for case in db["decision"]:
    hit = rule(set(case["input"]))
    assert (case["rule"], case["action"]) == (hit["id"], hit["action"])


def action(pos, neg, flags):
    facts = pos - {"SYNC"}
    if pos & neg:
        facts = facts | {"CONFLICT"}
    if not (facts | neg) - {"DUBBED"} and not any(
        f.startswith("QUOTED_") for f in flags
    ):
        facts = facts | {"NO_CONTENT"}
    return rule(facts)["action"]


def best_card(facts, state, release):
    version = index["release"][release]
    pool = [
        c
        for c in db["cards"]
        if c["id"] in version["active"]
        and c["id"] not in version["withdrawn"]
        and state in c["actions"]
        and set(c["requires"]) <= facts
        and not facts.intersection(c["blocks"])
    ]
    return min(pool, key=lambda c: c["priority"])["id"] if pool else None


# ENG03 03/08. The legacy QB-C.2 and EE1 experiments use separate fixtures.
question_spec = next(ROOT.glob("004*/spec.md")).read_text("utf8")
assert set(index["questions44"]) == {"Q04", "Q14", "Q15"}
for q in db["questions44"]:
    assert q["prompt"] in question_spec and q["rank"] == qbank[q["id"]]["rank"]
    assert (
        q["scope"]
        == {"Q04": "RECIPIENT_NAME", "Q14": "INSTALL_REQUEST", "Q15": "SCREEN_REQUEST"}[
            q["id"]
        ]
    )
    assert q["yes"] == ("MISMATCH" if q["id"] == "Q04" else "APP")
for row in db["answer"]:
    if row["question"] not in index["questions44"]:
        continue
    if row["bundle"] == "QB-C.2" and row["op"] == "CHOOSE":
        rejects("answer", dict(row, bundle="ENG03_44"))
    elif row["bundle"] == "ENG03_44" and row["answers"] in (["YES"], ["NO"]):
        rejects("answer", dict(row, bundle="QB-C.2"))
assert (
    sum(len(index["questions44"].get(q["id"], q)["options"]) for q in db["questions"])
    == 88
)
assert len(db["protocol44"]) == 10
for case in db["protocol44"]:
    q = index["questions44"][case["question"]]
    assert case["answer"] in q["options"]
    fact = q["yes"] if case["answer"] == "YES" else None
    assert fact == case["signal"]
    signals = set(case["prior"]) | ({fact} if fact else set())
    if not signals and case["answer"] == "UNKNOWN":
        signals.add("NO_CONTENT")
    hit = rule(signals)
    assert (hit["id"], hit["action"]) == (case["rule"], case["action"])
replay = db["kb_replay"]
assert [x["id"] for x in replay] == ["BEFORE", "AFTER", "WITHDRAW"]
assert len({x["request"] for x in replay}) == 3
assert len({(tuple(x["facts"]), x["p1"], x["action"]) for x in replay}) == 1
assert [x["lookup"] for x in replay] == ["MISS", "MATCH", "REVOKED"]
for row in replay:
    facts = set(row["facts"])
    assert rule(facts)["action"] == row["action"]
    card = best_card(facts, row["action"], row["release"])
    status = "REVOKED" if card in row["revoked"] else "MATCH" if card else "MISS"
    assert row["lookup"] == status and row["card"] == (
        card if status == "MATCH" else None
    )
    gate = index["eligibility"][row["gate"]]
    assert (gate["lookup"], gate["action"], gate["simulated_dispatches"]) == (
        status,
        row["action"],
        row["reserved"],
    )


def choose(facts, resolved, state, seen, count=0, release="TEST_R4", *, bank=None):
    if facts & {"PENDING", "CONFLICT", "NO_RIGHTS", "CLOSED", "REVIEW_SCOPE"}:
        return None
    if {"OPEN_HELP", "OPEN_SOURCE"} <= facts:
        return None
    active = bank if bank is not None else qbank
    for q in sorted(active.values(), key=lambda row: row["rank"]):
        if q["id"] in seen or facts.intersection(q["blocks"]):
            continue
        if q["mode"] == "ACTIVE":
            if (
                count >= 3
                or state == "PAUSE"
                or facts
                & {"STOPPED", "DISABLED", "BUDGET_FULL", "OPEN_HELP", "OPEN_SOURCE"}
            ):
                continue
            if "PERSONAL" in q["all"] and facts & {"GENERAL", "QUOTED_ONLY"}:
                continue
            if "HINTS_OFF" in facts and (
                q["id"] == "Q18" or (q["id"] == "Q15" and bank is None)
            ):
                continue
        if q["target"] in resolved or q["context_key"] in resolved:
            continue
        if not set(q["all"]) <= facts or (
            q["any"] and not facts.intersection(q["any"])
        ):
            continue
        if q["card_gates"]:
            before = best_card(facts, state, release)
            predicted = {
                best_card(facts | {o["signal"]}, state, release)
                for o in q["options"]
                if o["signal"]
            }
            if not (predicted - {before}).intersection(q["card_gates"]):
                continue
        return q["id"]
    return None


def answer_valid(question, answers, bundle="QB-C.2"):
    row = dict(
        db["answer"][0],
        bundle=bundle,
        question=question,
        answers=answers,
        op="SKIP" if answers == ["SKIP"] else "CHOOSE",
    )
    if row["op"] == "SKIP":
        row["answers"] = []
    return validators["answer"].is_valid(
        {
            "format": "vee-review/0.4",
            "scope": "DRAFT_ONLY",
            "kind": "answer",
            "locale": "vi",
            "items": [row],
        }
    )


for q in qbank.values():
    for o in q["options"]:
        assert answer_valid(q["id"], [o["code"]])
for invalid in [["NONE", "DUB"], ["UNKNOWN", "AI_VOICE"], ["DUB", "DUB"], [], ["READ"]]:
    assert not answer_valid("Q08", invalid)
assert not answer_valid("Q06", ["UNKNOWN"])
for c, label in zip(db["cases"], db["labels"], strict=True):
    f, e = set(c["flags"]), c["expected"]
    pos = set(c["observed"] + c["yes"])
    neg = set(c["no"]) | {v[8:] for v in f if v.startswith("NEGATED_")}
    resolved = pos | neg | set(c["unknown"])
    start = action(pos, neg, f)
    assert start == e["initial"] == label["action"], c["id"]
    q = choose(pos | f, resolved, start, set())
    assert label["case_id"] == c["id"] and label["acceptable"] == ([q] if q else []), c[
        "id"
    ]
    assert q == e["question"], (c["id"], q)
    if q:
        assert answer_valid(q, e["reply"]), c["id"]
        for o in qbank[q]["options"]:
            if o["code"] not in e["reply"]:
                continue
            if o["fact"]:
                fact = o["fact"]
                resolved.add(fact["event"])
                if fact["value"] == "YES":
                    pos.add(fact["event"])
                if fact["value"] == "NO":
                    neg.add(fact["event"])
            if o["signal"]:
                f.add(o["signal"])
            if o["context"]:
                k, v = o["context"]["key"], o["context"]["value"]
                resolved.add(k)
                f.add(k + "_" + v)
                if k == "DISCLOSURE" and v not in ("NONE", "UNKNOWN"):
                    f.add("AI_DECLARED" if v.startswith("AI_") else "OTHER_DECLARED")
                if k == "CHECK" and v in ("CONFIRMED", "DENIED"):
                    f.add("CHECK_COMPLETE")
                if k == "PROGRESS" and v == "DONE":
                    for trigger, key in (
                        ("PAY", "MONEY_SENT"),
                        ("AUTH", "SECRET_SHARED"),
                        ("APP", "APP_INSTALLED"),
                    ):
                        if trigger in pos:
                            f.add(key)
    if "AI_DECLARED" in f:
        f.discard("OTHER_DECLARED")
    end = action(pos, neg, f)
    assert end == e["after"], (c["id"], end)
    assert choose(pos | f, resolved, end, {q}) == e["next"], c["id"]
    assert "BASE_" + end in index["templates"]
    cards = [
        t
        for t in db["cards"]
        if t["id"] in index["release"]["TEST_R4"]["active"]
        and end in t["actions"]
        and set(t["requires"]) <= pos | f
        and not set(t["blocks"]) & (pos | f)
    ]
    best = min(cards, key=lambda t: t["priority"])["id"] if cards else None
    assert best == e["eligible_card"], (c["id"], best)
spent = {}
for response in db["responses"]:
    assert response["citations"] == (
        index["cards"][response["card"]]["sources"] if response["card"] else []
    )
    if response["lookup"] == "MATCH":
        assert response["used"] == spent.get(response["request"], 0)
    template = index["templates"][response["template"]]
    assert (
        response["text"].startswith(template["text"])
        and template["action"] == response["action"]
    )
    if response["case_id"]:
        exp = index["cases"][response["case_id"]]["expected"]
        assert (exp["after"], exp["eligible_card"]) == (
            response["action"],
            response["card"],
        )
    assert spent.get(response["request"], 0) <= response["used"] <= 1
    spent[response["request"]] = response["used"]
    if response["view"] == "ENRICHED":
        assert response["text"] == template["text"] + " " + " ".join(
            x["text"] for x in db["explanation"][0]["output"]
        )
# Orthogonal decision oracle, one already scoped request at a time.
policy = db["policy"][0]
bits = policy["risk_inputs"] + ["CONFLICT"]
winners = set()
assert len({frozenset(x["all"]) for x in db["rules"]}) == 14
assert db["rules"][-1]["id"] == policy["default_rule"] and not db["rules"][-1]["all"]
combos = [
    {k for k, b in zip(bits, vec) if b} for vec in product([0, 1], repeat=len(bits))
]
for f in combos + [{"NO_CONTENT"}]:
    high = (
        "AUTH" in f
        or {"PAY", "MISMATCH"} <= f
        or ("PRESS" in f and f & {"PAY", "APP", "FIRST"})
    )
    expected = (
        "PAUSE"
        if high
        else "INSUFFICIENT"
        if "NO_CONTENT" in f
        else "VERIFY"
        if f
        else "NO_MATCH"
    )
    assert rule(f)["action"] == expected, f
    winners.add(rule(f)["id"])
assert winners == set(index["rules"])
catalog = next(ROOT.glob("004*/catalog.md")).read_text("utf8")
for q in db["questions"]:
    section = catalog.split("## " + q["id"] + " · ")[1].split("## Q")[0]
    assert all(q[field] in section for field in ("prompt", "help", "reason"))
    assert all(
        "| " + opt["label"] + " | " + opt["code"] + " |" in section
        for opt in q["options"]
    )
    assert q["max_choices"] == (5 if q["id"] == "Q08" else 1)
    assert q["exclusive"] == (["NONE", "UNKNOWN"] if q["id"] == "Q08" else [])
    assert len({o["label"] for o in q["options"]}) == len(q["options"])
codes = [o["code"] for o in qbank["Q08"]["options"]]
valid = 0
for size in range(1, len(codes) + 1):
    for choices in combinations(codes, size):
        ok = size == 1 or not set(choices) & {"NONE", "UNKNOWN"}
        assert answer_valid("Q08", list(choices)) == ok, choices
        valid += ok
assert valid == 33
for t in db["templates"]:
    assert t["delivery"] == (
        "URGENT"
        if t["action"] == "PAUSE"
        else "STATUS"
        if t["action"] == "*"
        else "RESULT"
    )
    assert t["intent"] == (
        "DEFAULT"
        if t["id"].startswith("BASE_")
        else "NOTICE"
        if t["action"] == "*"
        else "SPECIFIC"
    )
    assert not re.search(r"https?://", t["text"])


def norm(s):
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())


assert len({norm(c["title"]) for c in db["cards"]}) == len(db["cards"])
assert len({c["priority"] for c in db["cards"]}) == len(db["cards"])
for c in db["cards"]:
    terms = [c["title"]] + c["aliases"]
    assert len(set(map(norm, terms))) == len(terms)
    assert not set(c["requires"]) & set(c["blocks"])
claims = {x["card"]: x for x in db["claims"]}
assert len(claims) == len(db["claims"]) == 40 and set(claims) == set(index["cards"])
review_text = next(ROOT.glob("005*/verification.md")).read_text("utf8")
assert len({s["url"] for s in db["sources"]}) == len(db["sources"])
assert set(index["release"]["TEST_R7"]["withdrawn"]) == {"K04", "K05"}
for key, cl in claims.items():
    c = index["cards"][key]
    assert cl["version"] == c["version"] and cl["tag"] in c["requires"]
    assert set(c["sources"]) == {r["source"] for r in cl["references"]}
    if int(key[1:]) <= 22:
        assert {r["kind"] for r in cl["references"]} == {"PRESS", "PRIMARY"}
    else:
        assert len({r["family"] for r in cl["references"]}) >= 2
    assert len({r["source"] for r in cl["references"]}) == len(cl["references"])
    section = review_text.split("## " + key + " · ")[1].split("<a id=")[0]
    assert c["guidance"] in section and cl["checked_on"] in section
    for ref in cl["references"]:
        src = index["sources"][ref["source"]]
        assert src["checked_on"] >= cl["checked_on"] and src["url"] in section
        assert (
            not ref["publication_date"] or ref["publication_date"] <= cl["checked_on"]
        )
        assert not src["approved"] and not src["provider_allowed"]
    if int(key[1:]) >= 23:
        assert cl["version"] == 1 and cl["state"] == "EDITORIAL_CHECK_ONLY"
    elif int(key[1:]) >= 17:
        assert {x["kind"] for x in db["knowledge_checks"] if x["card"] == key} == {
            "POSITIVE",
            "MISSING",
            "QUOTED",
            "BLOCKED",
        }
    else:
        assert cl["version"] == 6 and cl["checked_on"] == "2026-12-21"
        wanted = {"FULL", "MISSING", "BLOCKED", "OTHER_ACTION"}
        if key == "K05":
            wanted.add("WITHDRAWN")
        rows = [r for r in db["card_review"] if r["card"] == key]
        assert len(rows) == len(wanted) and {r["kind"] for r in rows} == wanted
assert len(db["card_review"]) == 65
for row in db["card_review"]:
    key = row["card"]
    c = index["cards"][key]
    rel = index["release"][row["release"]]
    f = set(row["signals"])
    req = set(c["requires"])
    assert row["release"] == (
        "TEST_R4" if key == "K05" and row["kind"] != "WITHDRAWN" else "TEST_R7"
    )
    if row["kind"] == "MISSING":
        assert len(req - f) == 1 and f < req
    elif row["kind"] == "BLOCKED":
        assert req <= f and set(c["blocks"]) & f
    else:
        assert f == req
    assert (row["action"] not in c["actions"]) == (row["kind"] == "OTHER_ACTION")
    ok = (
        key in rel["active"]
        and key not in rel["withdrawn"]
        and req <= f
        and not set(c["blocks"]) & f
        and row["action"] in c["actions"]
    )
    assert ok == row["eligible"] == (row["kind"] == "FULL" and key != "K04"), row["id"]
assert {"MONEY_SENT"} <= set.intersection(
    *(set(index["cards"][k]["blocks"]) for k in ("K03", "K08", "K09", "K10", "K11"))
)
assert "SECRET_SHARED" in index["cards"]["K06"]["blocks"]
assert {"NO_AUDIO", "SYNC_INVALID", "CHANNEL_MISSING"} <= set(
    index["cards"]["K02"]["blocks"]
) & set(index["cards"]["K13"]["blocks"])
assert "DUBBED" in index["cards"]["K13"]["blocks"]
for case in db["knowledge_checks"]:
    key = case["card"]
    assert key in index["release"][case["release"]]["active"]
    tags = set(case["tags"]) if case["kind"] != "QUOTED" else set()
    f = {case["fact"]} | tags
    assert rule(f)["id"] == case["rule"] and rule(f)["action"] == case["action"]
    pool = [
        x
        for x in db["cards"]
        if x["id"] in index["release"][case["release"]]["active"]
        and case["action"] in x["actions"]
        and set(x["requires"]) <= f
        and not set(x["blocks"]) & f
    ]
    assert (index["cards"][key] in pool) == case["eligible"], case["id"]
    if case["eligible"]:
        assert min(pool, key=lambda x: x["priority"])["id"] == key
print(
    f"Decision inputs {len(combos) + 1}, reachable rows {len(winners)}, Q08 accepted {valid}/127, KB checks {len(db['knowledge_checks']) + len(db['card_review'])}, claims {len(claims)}"
)


# QB-C.2. Inputs are scoped and pre-labelled. No extraction or model call.
def check_path(path):
    pos, neg, flags = set(path["observed"]), set(), set(path["flags"])
    known, seen, count = set(path["known"]) | pos, set(), path["count"]
    release = path["release"]
    for step in path["steps"]:
        qid = choose(pos | flags, known, action(pos, neg, flags), seen, count, release)
        assert qid == step["question"], (path["id"], qid, step)
        q = qbank[qid]
        code = step["answer"]
        assert q["mode"] == "ACTIVE" and answer_valid(qid, [code])
        seen.add(qid)
        count += 1
        assert count <= 3
        changed = signal = None
        if code != "SKIP":
            option = next(o for o in q["options"] if o["code"] == code)
            signal = option["signal"]
            if signal:
                flags.add(signal)
            if option["context"]:
                known.add(q["context_key"])
                flags.add(q["context_key"] + "_" + code)
            if option["fact"]:
                ev, value = option["fact"]["event"], option["fact"]["value"]
                known.add(ev)
                changed = ev + "_" + value
                if value == "YES":
                    pos.add(ev)
                elif value == "NO":
                    neg.add(ev)
        after = action(pos, neg, flags)
        result = (signal, changed, after, best_card(pos | flags, after, release))
        assert result == tuple(step[k] for k in ("signal", "fact", "after", "card")), (
            path["id"],
            result,
        )
    follow = choose(pos | flags, known, action(pos, neg, flags), seen, count, release)
    assert follow == path["next"], (path["id"], follow)


hints = db["question_hints"]
assert len({row["signal"] for row in hints}) == len(hints) == 5
hint_doc = next(ROOT.glob("006*/data-model.md")).read_text("utf8")
for qid in ("Q15", "Q18"):
    expected = {o["signal"] for o in qbank[qid]["options"] if o["signal"]}
    assert expected == {row["signal"] for row in hints if row["question"] == qid}
for row in hints:
    assert row["text"] in hint_doc and set(row["sources"]) <= set(
        qbank[row["question"]]["sources"]
    )
    assert not row["approved"] and not row["provider_allowed"]
paths = db["question_paths"]
for path in paths:
    check_path(path)
new_ids = {f"Q{i}" for i in range(12, 20)}
assert new_ids <= {s["question"] for p in paths for s in p["steps"]}
assert sum(len(q["options"]) for q in qbank.values()) == 94
for qid, q in qbank.items():
    assert not set(q["all"]) & set(q["blocks"])
    assert set(q["card_gates"]) <= index["cards"].keys()
    assert answer_valid(qid, ["SKIP"]) and not answer_valid(qid, ["INVALID"])
    for opt in q["options"]:
        if opt["code"] == "UNKNOWN":
            assert opt["signal"] is None
        if opt["context"]:
            row = dict(db["context"][0], entry=opt["context"])
            assert validators["context"].is_valid(
                {
                    "format": "vee-review/0.4",
                    "scope": "DRAFT_ONLY",
                    "locale": "vi",
                    "kind": "context",
                    "items": [row],
                }
            )
    if qid not in new_ids:
        continue
    probe = set(q["all"] + q["any"][:1])

    def pick(f, known=frozenset(), seen=frozenset(), n=0, state="VERIFY"):
        return choose(f, known, state, seen, n, "TEST_R7")

    assert pick(probe) == qid
    assert (
        pick(probe, seen={qid}) is None
        and pick(probe, known={q["context_key"]}) is None
    )
    assert pick(probe, n=3) is None and pick(probe, state="PAUSE") is None
    for block in q["blocks"] + [
        "STOPPED",
        "PENDING",
        "NO_RIGHTS",
        "DISABLED",
        "CLOSED",
        "CONFLICT",
    ]:
        expected = "Q02" if (qid, block) == ("Q17", "RECOVER") else None
        assert pick(probe | {block}) == expected, (qid, block)
    for required in q["all"] + q["any"][:1]:
        assert pick(probe - {required}) is None
print(
    f"QB-C.2 paths {len(paths)}, initial silence {sum(not p['steps'] for p in paths)}, steps {sum(len(p['steps']) for p in paths)}"
)


# Agent 002 EE1. Check the authored fixtures, never infer accuracy from these tests.
def validate_ee_samples():
    events, terms = index["events"], index["lexicon"]
    focus = set(events) - {"SYNC"}
    assert {e for e, x in events.items() if x["rule_input"]} == set(
        policy["risk_inputs"]
    )
    assert {e for e, x in events.items() if x["origin"] == "SELF_ONLY"} == {
        "DUBBED",
        "MISMATCH",
        "UNVERIFIED_ORIGIN",
    }
    assert len(focus) == 11 and {v["event"] for v in terms.values()} == focus

    def words(s):
        return re.findall(r"\w+", unicodedata.normalize("NFC", s).casefold())

    def positions(phrase, tokens):
        for term in phrase["variants"]:
            needle = words(term)
            assert needle
            for start in range(len(tokens) - len(needle) + 1):
                if tokens[start : start + len(needle)] == needle:
                    yield start, start + len(needle)

    def matches(p, text):
        tokens = words(text)
        if list(positions(terms[p["exclude"]], tokens)):
            return False
        ends = None
        for key in p["sequence"]:
            spans = list(positions(terms[key], tokens))
            ends = [
                b
                for a, b in spans
                if ends is None or any(0 <= a - prev <= p["max_gap"] for prev in ends)
            ]
        return bool(ends)

    used = set()
    for p in db["patterns"]:
        ev = events[p["event"]]
        assert p["gate"] == ev["gate"]
        assert (p["output"] == "CONFIRM_ONLY") == (ev["origin"] == "SELF_ONLY")
        for key in p["sequence"] + [p["exclude"]]:
            used.add(key)
            term = terms[key]
            assert term["event"] == p["event"]
            assert (term["role"] == "EXCLUSION") == (key == p["exclude"])
        assert matches(p, p["match"]) and not matches(p, p["counter"]), p["id"]
    assert used == set(terms)
    dev, checks = db["classification"], db["event_evaluation"]
    folder = next(ROOT.glob("002-agent-data-foundation"))
    sheet = (folder / "catalog.md").read_text("utf8")
    sources_doc = (folder / "research.md").read_text("utf8")
    assert all(
        index["sources"][s]["url"] in sources_doc
        for e in events.values()
        for s in e["sources"]
    )
    assert all(e["include"] in sheet and e["exclude"] in sheet for e in events.values())
    assert all(", ".join(v["variants"]) in sheet for v in terms.values())
    assert all(x["text"] in sheet for x in dev)
    assert all(p["match"] in sheet and p["counter"] in sheet for p in db["patterns"])
    for sample in checks:
        line = next(
            s for s in sheet.splitlines() if s.startswith("| " + sample["id"] + " |")
        )
        assert sample["reason"] in line and all(
            e["event"] + " " + e["disposition"] in line for e in sample["expected"]
        )
    local = (folder / "spec.md").read_text("utf8")
    protocol = (folder / "evaluation.md").read_text("utf8")
    measures = [
        s
        for s in (ROOT / "metrics.md").read_text("utf8").splitlines()
        if s.startswith("| M002-")
    ]
    assert len(measures) == 20 and all(s in local and s in protocol for s in measures)
    assert {
        s["metric"] for s in db["scorecard"] if s["metric"].startswith("M002-")
    } == {s.split(" | ")[0][2:] for s in measures}
    assert all(
        s["status"] == "NOT_RUN"
        for s in db["scorecard"]
        if s["metric"].startswith("M002-")
    )
    assert len(dev) == 110 and len(checks) == 52 and len(db["patterns"]) == 22
    assert not {x["family"] for x in dev} & {x["family"] for x in checks}
    dev_text = {tuple(words(x["text"])) for x in dev}
    assert len(dev_text) == len(dev)
    dev_text |= {
        tuple(words(p[k])) for p in db["patterns"] for k in ("match", "counter")
    }
    for code in focus:
        labels = [x["label"] for x in dev if x["focus"] == code]
        assert all(
            labels.count(v) == 2
            for v in ("DIRECT", "NEGATED", "QUOTED", "UNCERTAIN", "ABSENT")
        ), code
        assert sum(p["event"] == code for p in db["patterns"]) == 2
    observed = set()
    for case in checks:
        obs = {x["key"]: x for x in case["observations"]}
        assert len(obs) == len(case["observations"])
        assert {x["evidence"] for x in case["expected"]} == set(obs)
        assert len({(x["evidence"], x["event"]) for x in case["expected"]}) == len(
            case["expected"]
        )
        buckets, accepted = {}, set()
        for o in obs.values():
            if o["start_ms"] is not None:
                assert o["start_ms"] < o["end_ms"]
            if o["text"]:
                assert tuple(words(o["text"])) not in dev_text, case["id"]
            assert o["origin_ref"] in obs
            assert obs[o["origin_ref"]]["action_ref"] == o["action_ref"]
        for item in case["expected"]:
            ev = events[item["event"]]
            code = ev["id"]
            observed.add(code)
            o = obs[item["evidence"]]
            out = item["disposition"]
            channel = o["channel"]
            assert (code == "SYNC") == (channel == "AV_MEASURE")
            if code == "SYNC":
                m = o["measurement"]
                ok = (
                    m["has_audio"]
                    and m["has_face"]
                    and m["same_span"]
                    and m["method"] is not None
                )
                assert (o["quality"] == "OK") == ok == (m["outcome"] != "NOT_MEASURED")
                assert (
                    out
                    == {
                        "OFFSET": "MEASURED",
                        "WITHIN_LIMIT": "WITHIN_LIMIT",
                        "NOT_MEASURED": "NOT_MEASURED",
                    }[m["outcome"]]
                )
                continue
            if o["quality"] != "OK":
                assert out == "ABSTAIN"
            if out == "REJECT_SOURCE":
                assert channel not in ev["allowed"] and ev["origin"] == "SELF_ONLY"
            if channel == "FREE_TEXT":
                assert out == "AWAIT_CONFIRMATION"
            if out in {"ACCEPT", "NEGATIVE"}:
                assert channel in ev["allowed"] and o["quality"] == "OK", case["id"]
            key = (o["origin_ref"], code)
            if out == "DUPLICATE":
                assert key in accepted and o["origin_ref"] != o["key"]
            if out == "ACCEPT":
                assert key not in accepted
                accepted.add(key)
            group = buckets.setdefault(
                o["action_ref"], {"ACCEPT": set(), "NEGATIVE": set(), "QUOTED": set()}
            )
            if out in group:
                group[out].add(code)
        if case["expected_rule"]:
            hits = []
            for group in buckets.values():
                pos, neg = group["ACCEPT"], group["NEGATIVE"]
                facts = set(pos)
                if pos & neg:
                    facts.add("CONFLICT")
                if not (pos | neg) - {"DUBBED"} and not group["QUOTED"]:
                    facts.add("NO_CONTENT")
                hits.append(rule(facts))
            winner = (
                min(hits, key=lambda r: r["rank"]) if hits else rule({"NO_CONTENT"})
            )
            assert winner["id"] == case["expected_rule"], (case["id"], winner["id"])
    assert observed == set(events)
    for name, field, value in [
        ("events", "allowed", ["AV_MEASURE"]),
        ("lexicon", "event", "SYNC"),
        ("patterns", "sequence", []),
        ("classification", "split", "HOLDOUT"),
        ("event_evaluation", "split", "DEV_ONLY"),
    ]:
        bad = dict(db[name][0])
        bad[field] = value
        assert not validators[name].is_valid(
            {
                "format": "vee-review/0.4",
                "scope": "DRAFT_ONLY",
                "kind": name,
                "locale": "vi",
                "edition": "EE1",
                "items": [bad] + db[name][1:],
            }
        )
    print(
        f"EE1: {len(events)} events, {len(terms)} lexicon groups, {sum(len(t['variants']) for t in terms.values())} variants, {len(db['patterns'])} patterns, {len(dev)} development examples, {len(checks)} review cases"
    )


validate_ee_samples()
check_profile(ROOT, db, index, choose, answer_valid, rule, rejects)
run_review(db, index, rule, rejects)
check_risk_policy(ROOT, db["risk_policy"], rule, validators["risk_policy"])
assert len(db["scorecard"]) == len({r["metric"] for r in db["scorecard"]}) == 73
assert all(r["status"] == "NOT_RUN" and r["value"] is None for r in db["scorecard"])
assert (len(db), sum(map(len, db.values()))) == (46, 1471)
metrics = (ROOT / "metrics.md").read_text("utf8")
assert sorted(re.findall(r"\| (M\d{3}-\d\d) \|", metrics)) == sorted(
    r["metric"] for r in db["scorecard"]
)
for k, field, value in [
    ("eligibility", "provider_rights", False),
    ("budget", "dispatches", 2),
    ("session", "asked_count", 4),
    ("cards", "provider_allowed", True),
    ("crawl", "live_write", True),
    ("scorecard", "value", 0),
]:
    row = dict(db[k][0])
    row[field] = value
    assert not validators[k].is_valid(
        {
            "format": "vee-review/0.4",
            "scope": "DRAFT_ONLY",
            "kind": k,
            "locale": "vi",
            "items": [row],
        }
    )
for p in ROOT.rglob("*.md"):
    for url in re.findall(r"\]\(([^)]+)\)", p.read_text("utf8")):
        if not url.startswith(("https:", "http:", "#")):
            assert (p.parent / url.split("#")[0]).exists(), (p, url)
print(
    f"OK: {len(db)} schema pairs, {sum(map(len, db.values()))} rows, {len(db['cases'])} QB-C.2 cases, {len(qbank)} questions, {len(db['scorecard'])} metrics. Static fixtures only."
)
