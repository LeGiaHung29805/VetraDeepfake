"""VETRA_RISK_1.0. Only the 003 decision and scoped evidence enter this module."""

from dataclasses import dataclass

from .bundle import load_bundle
from .context_questions import OPERATIONS

POLICY = "VETRA_RISK_1.0"
BASE = {"PAUSE": (70, "HIGH"), "VERIFY": (35, "MEDIUM")}
ASSET = {"AUTH": 20, "PAY": 20, "FIRST": 20, "INSTALL_REQUEST": 10, "SCREEN_REQUEST": 10}
PROGRESS = {"NOT_STARTED": 0, "PREPARING": 3, "DONE": 10}
UNKNOWN = {"UNKNOWN", "SKIP", "UNASKED"}


@dataclass(frozen=True)
class Snapshot:
    policy: str
    bundle_digest: str
    evidence_revision: int
    action_ref: str
    rule: str
    action: str
    operation: str
    progress: str
    conflict: bool
    review_link: bool
    evidence: tuple[str, ...]
    mode: str = "SHADOW"


@dataclass(frozen=True)
class Result:
    rule: str
    band: str | None
    base: int | None
    status: str
    low: int | None
    high: int | None
    reason: str


def evidence_answers(state):
    """A self-opened source hint is presentation, not new risk evidence."""
    return tuple(a for a in state.answers if a.issue.active or a.issue.question_id == "Q11")


def snapshots(state, scopes, hits):
    """Join by action_ref and Q11 operation, never by the highest-ranked hit."""
    if (
        state.risk_policy != POLICY
        or type(state.risk_revision) is not int
        or not (0 <= state.risk_revision <= state.version)
    ):
        raise ValueError("INVALID_PIN")
    by_ref = {hit.action_ref: hit for hit in hits}
    if len(by_ref) != len(hits) or len(scopes) != len(hits):
        raise ValueError("INVALID_SCOPE")
    output = []
    answers = evidence_answers(state)
    for scope in scopes:
        ref = scope.action_ref
        hit = by_ref[ref]
        positive = scope.direct | scope.confirmed
        ops = [op for op in OPERATIONS if op in positive]
        both = {"FIRST", "PAY"} <= positive
        if type(scope.same_payment) is not bool:
            raise ValueError("INVALID_LINK")
        linked = both and scope.same_payment
        if linked:
            ops.remove("PAY")
        for op in ops or ["NONE"]:
            evidence = ["DIRECT:" + key for key in sorted(scope.direct)]
            evidence += ["CONFIRMED:" + key for key in sorted(scope.confirmed)]
            evidence += ["NEGATED:" + key for key in sorted(scope.negated | scope.denied)]
            if scope.quoted:
                evidence.append("QUOTED")
            progress = set()
            for answer in answers:
                issue = answer.issue
                if issue.action_ref != ref:
                    continue
                if issue.question_id == "Q11":
                    if issue.operation != op and not (
                        linked and op == "FIRST" and issue.operation == "PAY"
                    ):
                        continue
                    if len(answer.codes) != 1:
                        raise ValueError("INVALID_Q11")
                    progress.add(answer.codes[0])
                evidence.append(f"{issue.question_id}:{issue.number}")
            conflict = "CONFLICT" in scope.signals or len(progress) > 1
            output.append(
                Snapshot(
                    state.risk_policy,
                    state.bundle_digest,
                    state.risk_revision,
                    ref,
                    hit.rule,
                    hit.action,
                    op,
                    next(iter(progress)) if len(progress) == 1 else "UNASKED",
                    conflict,
                    both and not linked and op in {"FIRST", "PAY"},
                    tuple(evidence),
                )
            )
    return tuple(output)


def score(item: Snapshot, *, divisible_contract=False) -> Result:
    """PARTIAL is enabled only by the divisible payment contract test."""
    if item.policy != POLICY or item.mode != "SHADOW":
        raise ValueError("INVALID_POLICY")
    bundle = load_bundle()
    if item.bundle_digest != bundle.digest or not any(
        row["id"] == item.rule and row["action"] == item.action for row in bundle.rules
    ):
        raise ValueError("INVALID_DECISION")
    op, progress = item.operation, item.progress
    if op not in ASSET and (op != "NONE" or progress != "UNASKED"):
        raise ValueError("INVALID_OPERATION")
    if progress == "PARTIAL" and divisible_contract and op in {"PAY", "FIRST"}:
        step = 7
    elif progress in UNKNOWN:
        step = None
    elif progress in PROGRESS:
        step = PROGRESS[progress]
    else:
        raise ValueError("INVALID_PROGRESS")
    rule = item.rule
    if item.action in {"INSUFFICIENT", "NO_MATCH"}:
        return Result(rule, None, None, "NA", None, None, item.action)
    base, band = BASE[item.action]
    if item.conflict:
        return Result(rule, band, base, "CONFLICT", None, None, "CONFLICT")
    if op == "NONE":
        return Result(rule, band, base, "BASE_ONLY", None, None, "MISSING_OPERATION")
    floor = base + ASSET[op]
    if step is None:
        return Result(rule, band, base, "RANGE", floor, floor + 10, progress)
    return Result(rule, band, base, "EXACT", floor + step, floor + step, progress)
