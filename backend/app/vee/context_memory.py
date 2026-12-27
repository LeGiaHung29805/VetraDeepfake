"""A bounded, versioned index over V2 answers. No transcript or provider state.

An earlier snapshot is the history. The latest snapshot holds only surviving
facts and the tombstones produced by the last semantic change. All IDs are
local to a single case. A witness group is disjunctive, the groups are ANDed.
"""

from dataclasses import dataclass, replace
from uuid import UUID

from ..storage.transactions import mac
from .context_questions import (
    DONE_FLAGS,
    OPERATIONS,
    issue_key,
    offered_operations,
    question_for_issue,
    requirements,
)
from .engine import Scope, apply_choices, validate_selection

PROFILE = "CONTEXT_V2"


@dataclass(frozen=True)
class Fact:
    id: str
    event: str
    revision: int
    issue: int
    action_ref: str
    question: str
    operation: str | None
    code: str
    parents: tuple[tuple[str, ...], ...]
    predecessor: str | None = None


@dataclass(frozen=True)
class Memory:
    profile: str = PROFILE
    revision: int = 0
    facts: tuple[Fact, ...] = ()
    closed: tuple[tuple[str, str], ...] = ()


def restore(raw):
    if not isinstance(raw, dict) or set(raw) != {"profile", "revision", "facts", "closed"}:
        raise ValueError("Invalid memory")
    if raw["profile"] != PROFILE or type(raw["revision"]) is not int:
        raise ValueError("Invalid context profile")
    facts = tuple(
        Fact(**(row | {"parents": tuple(tuple(g) for g in row["parents"])})) for row in raw["facts"]
    )
    return Memory(PROFILE, raw["revision"], facts, tuple(tuple(t) for t in raw["closed"]))


def validate(state, bundle):
    """Fail closed on foreign, cyclic, missing or mismatched answer records."""
    memory = state.memory
    if not memory:
        return
    if not 0 <= memory.revision <= state.version:
        raise ValueError("Inconsistent context revision")
    questions = {q["id"]: q for q in bundle.questions}
    if len({scope.action_ref for scope in state.base}) != len(state.base):
        raise ValueError("Duplicate action")
    opened = state.open_issue
    if opened:
        row = question_for_issue(questions, opened)
        groups = requirements(row, opened)
        if (
            not 0 <= opened.number <= state.version
            or state.finalized
            or issue_key(opened.question_id, opened.action_ref, opened.operation) not in state.seen
            or state.issue_support is None
            or len(state.issue_support) != len(groups)
            or any(
                not refs or not all(isinstance(ref, str) for ref in refs)
                for refs in state.issue_support
            )
        ):
            raise ValueError("Invalid open issue")
    elif state.issue_support is not None:
        raise ValueError("Unexpected open support")
    by_target = {}
    last_issue = -1
    for answer in state.answers:
        issue = answer.issue
        if (
            type(issue.number) is not int
            or not last_issue < issue.number < state.version
            or issue_key(issue.question_id, issue.action_ref, issue.operation) not in state.seen
        ):
            raise ValueError("Invalid issue")
        row = question_for_issue(questions, issue)
        validate_selection(row, answer.codes)
        by_target[issue.number] = (issue, requirements(row, issue), answer.codes)
        last_issue = issue.number
    seen = set()
    covered = set()
    earlier = {}
    for fact in memory.facts:
        issue, groups, codes = by_target[fact.issue]
        if (
            type(fact.revision) is not int
            or not issue.number < fact.revision <= memory.revision
            or not isinstance(fact.event, str)
            or str(UUID(fact.event)) != fact.event
            or (fact.question, fact.action_ref, fact.operation)
            != (issue.question_id, issue.action_ref, issue.operation)
            or fact.code not in codes
            or fact.code == "SKIP"
            or (fact.issue, fact.code) in covered
            or fact.id != _identity(fact.revision, fact.issue, fact.code)
            or fact.id in seen
            or len(groups) != len(fact.parents)
        ):
            raise ValueError("Invalid fact")
        if fact.predecessor is not None:
            old_revision, old_issue, old_code = fact.predecessor.split(":")
            if (
                old_issue != str(fact.issue)
                or not fact.issue < int(old_revision) < fact.revision
                or old_code in codes
                or not any(opt["code"] == old_code for opt in questions[fact.question]["options"])
            ):
                raise ValueError("Invalid predecessor")
        for group, requirements_group in zip(fact.parents, groups, strict=True):
            if not group or len(group) != len(set(group)):
                raise ValueError("Empty witness group")
            for key in group:
                if isinstance(key, str) and key.startswith("base:"):
                    _, ref, occurrence, kind = key.split(":")
                    if ref != fact.action_ref or kind not in requirements_group or not occurrence:
                        raise ValueError("Cross-target witness")
                    continue
                if (
                    key not in earlier
                    or earlier[key][0] != fact.action_ref
                    or earlier[key][1] >= fact.issue
                ):
                    raise ValueError("Invalid dependency")
        earlier[fact.id] = (fact.action_ref, fact.issue)
        seen.add(fact.id)
        covered.add((fact.issue, fact.code))
    if covered != {
        (n, code) for n, (_, _, codes) in by_target.items() for code in codes if code != "SKIP"
    }:
        raise ValueError("Unindexed answer")
    for key, reason in memory.closed:
        revision, number, code = key.split(":")
        if (
            key in seen
            or not 0 <= int(number) < int(revision) < memory.revision
            or not code
            or reason not in {"INVALIDATED", "SUPERSEDED", "RETRACTED"}
        ):
            raise ValueError("Invalid tombstone")
        seen.add(key)


def _identity(version, issue, code):
    return f"{version}:{issue}:{code}"


def issue_signals(state, scope):
    # R11 can open Q05 from a checked hint. Keep that condition for this already
    # issued question without inserting a retrieval hint into the rule inputs.
    flags = scope.guidance_signals
    if state.auto and "Q05" in state.seen and "UNVERIFIED_ORIGIN" in flags:
        return flags | {"ORIGIN_GAP"}
    return flags


def _witnesses(state, scope):
    # Source identity is stable for this event, never transferable to another source.
    return {
        key: {f"base:{scope.action_ref}:{scope.origin_ref or 'pinned'}:{key}"}
        for key in issue_signals(state, scope) - {"NO_CONTENT", "CONFLICT"}
        if key not in OPERATIONS or key in scope.direct | scope.confirmed
    }


def _evidence(answer, row, witnesses, items):
    """Only a prior answer on this action may support a later issue."""
    if answer.codes == ("SKIP",):
        return
    projection = apply_choices(Scope(answer.issue.action_ref), row, answer.codes)
    signals = projection.guidance_signals - {"NO_CONTENT", "CONFLICT"}
    if answer.issue.question_id == "Q11" and answer.codes == ("DONE",):
        signals |= {DONE_FLAGS[answer.issue.operation]}
    for key in signals:
        if key not in OPERATIONS or key in projection.confirmed:
            witnesses.setdefault(key, set()).update(f.id for f in items)


def _groups(requirement, witnesses):
    return tuple(
        tuple(sorted(set().union(*(witnesses.get(key, ()) for key in group))))
        for group in requirement
    )


def _visible(captured, available):
    return len(captured) == len(available) and all(
        set(before).intersection(now) for before, now in zip(captured, available, strict=True)
    )


def issue_support(state, bundle):
    """Snapshot alternatives for the current question without adding any facts."""
    issue = state.open_issue
    if issue.question_id == "Q07":
        return ()
    base = next((s for s in state.base if s.action_ref == issue.action_ref), None)
    if not base:
        return ()
    witnesses = _witnesses(state, base)
    rows = {row["id"]: row for row in bundle.questions}
    for answer in state.answers:
        if answer.issue.action_ref == issue.action_ref:
            items = [f for f in state.memory.facts if f.issue == answer.issue.number]
            _evidence(answer, question_for_issue(rows, answer.issue), witnesses, items)
    return _groups(requirements(rows[issue.question_id], issue), witnesses)


def question_still_supported(state, bundle):
    return state.issue_support is not None and _visible(
        state.issue_support, issue_support(state, bundle)
    )


def materialize(state, current, updated):
    """Commit invalidations observed at read time with the next accepted version."""
    if not state.memory or state.memory == current.memory:
        return updated
    closed = current.memory.closed
    if updated.memory != current.memory:
        closed += updated.memory.closed
    memory = replace(updated.memory, revision=updated.version, closed=closed)
    return replace(updated, memory=memory)


def _index(state, bundle, *, previous=None, changed=None, event=None):
    """One topological pass in immutable issue order, bounded by the question ledger."""
    memory = state.memory
    source = {s.action_ref: s for s in state.base}
    support = {ref: _witnesses(state, scope) for ref, scope in source.items()}
    questions = {row["id"]: row for row in bundle.questions}
    old = {(f.issue, f.code): f for f in memory.facts}
    facts, answers = [], []
    for answer in state.answers:
        issue = answer.issue
        if answer.codes == ("SKIP",):
            answers.append(answer)
            continue
        if issue.action_ref not in support and issue.question_id != "Q07":
            if issue.number == changed:
                raise ValueError("Missing scope")
            continue
        row = question_for_issue(questions, issue)
        witnesses = support.setdefault(issue.action_ref, {})
        # Evaluate exclusions against earlier evidence, never this answer's own effects.
        # A direct assertion about the very same target must not erase a conflicting report.
        exclusions = set(row["blocks"]) - {row["target"]}
        if "PERSONAL" in row["all"]:
            exclusions.update(("QUOTED_ONLY", "GENERAL"))
        if exclusions.intersection(witnesses):
            if issue.number == changed:
                raise ValueError("Blocked answer")
            continue
        groups = _groups(requirements(row, issue), witnesses)
        entries = []
        for code in answer.codes:
            existing = old.get((issue.number, code))
            if existing:
                if not _visible(existing.parents, groups):
                    break
                surviving = tuple(
                    tuple(ref for ref in old_group if ref in now)
                    for old_group, now in zip(existing.parents, groups, strict=True)
                )
                entries.append(
                    existing
                    if surviving == existing.parents
                    else replace(existing, parents=surviving)
                )
            elif issue.number == changed and event and all(groups):
                predecessor = next(
                    (
                        f.id
                        for f in memory.facts
                        if f.issue == changed and f.code not in answer.codes
                    ),
                    None,
                )
                entries.append(
                    Fact(
                        _identity(state.version, issue.number, code),
                        str(event),
                        state.version,
                        issue.number,
                        issue.action_ref,
                        issue.question_id,
                        issue.operation,
                        code,
                        groups,
                        predecessor,
                    )
                )
            else:
                break
        if len(entries) != len(answer.codes):
            if issue.number == changed:
                raise ValueError("Unsupported answer")
            continue
        facts.extend(entries)
        answers.append(answer)
        _evidence(answer, row, witnesses, entries)
    if tuple(facts) == memory.facts and tuple(answers) == state.answers:
        return state
    active = {f.id for f in facts}
    closed = tuple(
        (f.id, ("SUPERSEDED" if previous else "RETRACTED") if f.issue == changed else "INVALIDATED")
        for f in memory.facts
        if f.id not in active
    )
    index = Memory(revision=state.version, facts=tuple(facts), closed=closed)
    return replace(state, answers=tuple(answers), memory=index)


def effective(state, bundle):
    if not state.memory or not state.memory.facts:
        return state
    return _index(state, bundle)


def record(state, bundle, issue, replacement, event):
    """state already contains the proposed answer set, before any new question."""
    if state.memory is None:
        return state
    return _index(state, bundle, changed=issue.number, previous=replacement, event=event)


def binding(case, state, technical, test, *, active_visible=True):
    # No KB I/O. A stale proof is independently rechecked before actual use.
    return mac(
        [
            PROFILE,
            case.org_id,
            case.owner_id,
            case.request_id,
            state.version,
            state.bundle_digest,
            state.memory.revision,
            state.sample_kb_digest,
            state.published_kb_id,
            state.explain_profile,
            state.risk_policy,
            state.auto and [state.auto["pin"], state.auto["source_revision"]],
            [
                (
                    s.action_ref,
                    s.origin_ref,
                    sorted(s.direct),
                    sorted(s.negated),
                    sorted(s.flags),
                    sorted(s.confirmed),
                    sorted(s.denied),
                    sorted(s.contexts),
                    s.quoted,
                    s.same_payment,
                )
                for s in state.base
            ],
            [(f.id, f.parents) for f in state.memory.facts],
            state.issue_support,
            technical,
            active_visible,
        ],
        test,
    ).hex()


QUESTION_LABELS = {
    "Q01": "Cách sử dụng mã hoặc mật khẩu",
    "Q02": "Thời điểm trả phí",
    "Q03": "Áp lực về thời gian",
    "Q04": "Tên người nhận khác người liên hệ",
    "Q05": "Người liên hệ",
    "Q07": "Nguồn video còn xem được",
    "Q08": "Thông tin công bố của video",
    "Q09": "Thỏa thuận thanh toán",
    "Q10": "Cách đối chiếu yêu cầu",
    "Q12": "Người được yêu cầu",
    "Q13": "Đề nghị thanh toán",
    "Q14": "Yêu cầu cài ứng dụng",
    "Q15": "Yêu cầu chia sẻ màn hình",
    "Q16": "Quan hệ được giới thiệu",
    "Q17": "Mục đích khoản phí",
    "Q18": "Đối chiếu hai video",
    "Q19": "Cách dùng mã QR",
}
DIRECT_LABELS = {
    "AUTH": "Yêu cầu cung cấp mã hoặc mật khẩu",
    "PAY": "Yêu cầu thanh toán",
    "FIRST": "Yêu cầu trả phí trước",
    "PRESS": "Yêu cầu khẩn cấp",
    "INSTALL_REQUEST": "Yêu cầu cài ứng dụng",
    "SCREEN_REQUEST": "Yêu cầu chia sẻ màn hình",
    "RECOVER": "Yêu cầu hỗ trợ khôi phục",
    "MISMATCH": "Tên người nhận khác người liên hệ",
    "UNVERIFIED_ORIGIN": "Nguồn chưa được xác minh",
}
PROGRESS = {
    "NOT_STARTED": "Chưa bắt đầu chuẩn bị",
    "PREPARING": "Đang chuẩn bị, chưa thực hiện",
    "DONE": "Đã thực hiện xong",
    "UNKNOWN": "Chưa rõ",
}


def answer_label(questions, answer):
    issue = answer.issue
    row = question_for_issue(questions, issue)
    if issue.question_id == "Q11":
        return "Tiến độ " + OPERATIONS[issue.operation], PROGRESS[answer.codes[0]]
    labels = {o["code"]: o["label"] for o in row["options"]}
    return QUESTION_LABELS[issue.question_id], ", ".join(labels[c] for c in answer.codes)


def details(state, bundle, *, scopes=None):
    questions = {q["id"]: q for q in bundle.questions}
    rows = []
    multiple = len(state.base) > 1
    order = {s.action_ref: i for i, s in enumerate(state.base, 1)}

    def label(ref, text):
        return f"Việc {order[ref]} · {text}" if multiple and ref in order else text

    for scope in state.base:
        for key in sorted((scope.direct | scope.negated) & DIRECT_LABELS.keys()):
            rows.append(
                {
                    "source": "DIRECT",
                    "issue": None,
                    "action_ref": scope.action_ref,
                    "operation": key if key in OPERATIONS else None,
                    "label": label(scope.action_ref, DIRECT_LABELS[key]),
                    "value": "Có" if key in scope.direct else "Không",
                    "editable": False,
                }
            )
    answered = set()
    for answer in state.answers:
        if answer.codes == ("SKIP",):
            continue
        issue = answer.issue
        title, value = answer_label(questions, answer)
        answered.add((issue.action_ref, issue.operation))
        rows.append(
            {
                "source": "SELF_REPORT",
                "issue": issue.number,
                "action_ref": issue.action_ref,
                "operation": issue.operation,
                "label": label(issue.action_ref, title),
                "value": value,
                "editable": not state.finalized,
            }
        )
    missing = [
        label(ref, "Chưa có thông tin về tiến độ " + OPERATIONS[operation] + ".")
        for ref, operation in offered_operations(
            state.project(bundle) if scopes is None else scopes
        )
        if (ref, operation) not in answered
        and issue_key("Q11", ref, operation) in state.seen
        and not (
            state.open_issue
            and state.open_issue.action_ref == ref
            and state.open_issue.operation == operation
        )
    ]
    return {
        "profile": PROFILE,
        "revision": state.memory.revision,
        "facts": rows,
        "missing_progress": missing,
    }
