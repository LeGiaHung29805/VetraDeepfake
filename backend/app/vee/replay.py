"""Run the local engine against public, synthetic ENG03 4.4 cases."""

import json
from argparse import ArgumentParser
from dataclasses import asdict

from .bundle import load_bundle, read_rows
from .engine import Scope, apply_choices, evaluate, next_question
from .sample_catalog import load_sample_kb
from .session import Session


def demo_selector(release_id):
    kb = load_sample_kb(release_id)

    def select(scope, action):
        return tuple(row["id"] for row in kb.select(scope, action))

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
