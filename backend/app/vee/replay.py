"""Run the local engine against public, synthetic ENG03 4.4 cases."""

import json
from argparse import ArgumentParser
from dataclasses import asdict

from .bundle import load_bundle, read_rows
from .engine import Scope, apply_choices, evaluate, next_question
from .session import Session


def demo_selector(release_id):
    """DRAFT cards can participate in synthetic replays only."""
    if release_id not in {"TEST_R7", "TEST_R8"}:
        raise ValueError("Only R7 and R8 are supported in this replay")
    module = "005-agent-knowledge-base"
    release = next(row for row in read_rows(module, "release") if row["id"] == release_id)
    if not release["simulation"] or release["provider_allowed"]:
        raise ValueError("Expected a synthetic-only release")
    allowed = set(release["active"]) - set(release["withdrawn"])
    cards = [row for row in read_rows(module, "cards") if row["id"] in allowed]
    if any(row["state"] != "DRAFT" or row["provider_allowed"] for row in cards):
        raise ValueError("Expected draft-only cards")
    cards.sort(key=lambda row: (row["priority"], row["id"]))

    def select(scope, action):
        facts = scope.guidance_signals
        matches = [
            row["id"]
            for row in cards
            if action in row["actions"]
            and set(row["requires"]) <= facts
            and not facts.intersection(row["blocks"])
            and (row["id"] not in {"K07", "K19", "K20", "K40"} or "INSTALL_REQUEST" in facts)
            and (row["id"] != "K08" or "EXPECTED_RECIPIENT_DIFF" in facts)
        ]
        for specific, generic in (("K23", "K01"), ("K34", "K16")):
            if specific in matches and generic in matches:
                matches.remove(generic)
        pair = tuple(matches[:2])
        if pair in {("K06", "K24"), ("K15", "K24"), ("K25", "K26")}:
            return pair
        return tuple(matches[:1])

    return select


def scope_from_fixture(row):
    return Scope(
        row["action_ref"],
        direct=frozenset(row["direct"]),
        negated=frozenset(row["negated"]),
        confirmed=frozenset(row["confirmed"]),
        denied=frozenset(row["denied"]),
        quoted=row["quoted"],
        flags=frozenset(row["flags"]),
    )


def replay(case, release=None):
    bundle = load_bundle()
    select = demo_selector(release or case["release"])
    scopes = [scope_from_fixture(row) for row in case["groups"]]
    focus = next(scope for scope in scopes if scope.action_ref == case["focus"])
    before = evaluate(bundle, scopes, select)[0]
    question = next_question(
        bundle, focus, before.action, asked=case["asked"], enable_hints=True, select_cards=select
    )
    if question and case["answers"]:
        scopes[scopes.index(focus)] = apply_choices(focus, question, case["answers"])
    after = evaluate(bundle, scopes, select)
    return {
        "case": case["id"],
        "bundle": bundle.digest,
        "release": release or case["release"],
        "before": asdict(before),
        "question": question["id"] if question else None,
        "result": asdict(after[0]),
        "scopes": [asdict(row) for row in after],
    }


def interactive(case, release=None):
    bundle = load_bundle()
    select = demo_selector(release or case["release"])
    scopes = [scope_from_fixture(row) for row in case["groups"]]
    session = Session.start(bundle, scopes, select_cards=select)
    questions = {row["id"]: row for row in bundle.questions}
    print(f"Vee · {case['id']} · Dữ liệu minh họa · {release or case['release']}")
    while True:
        hit = session.result(bundle, select_cards=select)[0]
        print(f"{hit.action} ({hit.rule}) · {hit.text}")
        if hit.card_ids:
            print("Thẻ tri thức mô phỏng · " + ", ".join(hit.card_ids))
        issue = session.open_issue
        if not issue:
            break
        question = questions[issue.question_id]
        print(f"{issue.question_id} · {question['prompt']}")
        print(question["reason"])
        for option in question["options"]:
            print(f"{option['code']} · {option['label']}")
        print("SKIP · Bỏ qua | STOP · Dừng hỏi | FINALIZE · Chốt hướng dẫn")
        while True:
            try:
                codes = tuple(input("> ").upper().split())
            except EOFError:
                return
            if codes == ("STOP",):
                session = session.stop(bundle, session.version)
                break
            if codes == ("FINALIZE",):
                session = session.finalize(bundle, session.version)
                break
            try:
                session = session.answer(
                    bundle, session.version, issue.number, codes, select_cards=select
                )
                break
            except ValueError:
                print("Chọn mã đang hiển thị. Có thể dùng SKIP để bỏ qua.")


def main():
    parser = ArgumentParser(description=__doc__)
    cases = {row["id"]: row for row in read_rows("007-agent-evaluation", "scopes44")}
    parser.add_argument("--case", choices=sorted(cases))
    parser.add_argument("--release", choices=("TEST_R7", "TEST_R8"))
    parser.add_argument("--interactive", action="store_true", help="Answer the demo questions")
    args = parser.parse_args()
    if args.interactive:
        if args.case is None:
            parser.error("--interactive requires --case")
        interactive(cases[args.case], args.release)
        return
    selected = [cases[args.case]] if args.case else cases.values()
    print(
        json.dumps([replay(case, args.release) for case in selected], indent=2, ensure_ascii=False)
    )


if __name__ == "__main__":
    main()
