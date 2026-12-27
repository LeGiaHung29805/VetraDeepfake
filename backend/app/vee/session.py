"""Local versioned conversation state. The caller owns authorization and atomic persistence."""

from dataclasses import dataclass, replace
from time import perf_counter_ns

from . import context_memory
from .context_questions import (
    DONE_FLAGS,
    issue_key,
    offered_operations,
    question_for_issue,
    requirements,
)
from .engine import Scope, apply_choices, evaluate, next_question, no_cards, validate_selection
from .step_context import current


class StaleVersion(ValueError):
    pass


@dataclass(frozen=True)
class Issue:
    number: int
    action_ref: str
    question_id: str
    active: bool
    operation: str | None = None


@dataclass(frozen=True)
class Answer:
    issue: Issue
    codes: tuple[str, ...]


@dataclass(frozen=True)
class Session:
    bundle_digest: str
    # Only these observed or already confirmed inputs survive answer retractions.
    base: tuple[Scope, ...]
    version: int = 0
    asked: int = 0
    seen: frozenset[str] = frozenset()
    open_issue: Issue | None = None
    answers: tuple[Answer, ...] = ()
    stopped: bool = False
    finalized: bool = False
    sample_kb_digest: str | None = None
    published_kb_id: str | None = None
    explain_profile: str | None = None
    auto: dict | None = None  # Local pins, revision and lookup evidence. Never on the wire.
    risk_policy: str | None = None
    risk_revision: int | None = None
    memory: context_memory.Memory | None = None
    issue_support: tuple[tuple[str, ...], ...] | None = None

    @classmethod
    def start(cls, bundle, scopes, *, select_cards=no_cards):
        base = tuple(scopes) or (Scope("ACT_UNKNOWN"),)
        return cls(bundle.digest, base)._offer(bundle, select_cards)

    def _questions(self, bundle):
        if bundle.digest != self.bundle_digest:
            raise ValueError("Wrong session bundle")
        return {row["id"]: row for row in bundle.questions}

    def project(self, bundle):
        if not self.answers and bundle.digest == self.bundle_digest:
            return self.base
        questions = self._questions(bundle)
        by_ref = {scope.action_ref: scope for scope in self.base}
        # A new source can have the same action and code but a different occurrence.
        # Recheck support even for a direct projection outside the HTTP service.
        for answer in context_memory.effective(self, bundle).answers:
            issue = answer.issue
            scope = by_ref.get(issue.action_ref)
            if scope is None:
                continue
            question = question_for_issue(questions, issue)
            if issue.operation and issue.operation not in (scope.direct | scope.confirmed):
                # A later self-report cannot survive loss of its bound operation.
                continue
            scope = apply_choices(scope, question, answer.codes)
            if issue.question_id == "Q11" and answer.codes == ("DONE",):
                scope = replace(scope, flags=scope.flags | {DONE_FLAGS[issue.operation]})
            by_ref[issue.action_ref] = scope
        return tuple(by_ref.values())

    def result(self, bundle, *, select_cards=no_cards):
        return evaluate(bundle, self.project(bundle), select_cards)

    def _offer(self, bundle, select_cards, *, action_ref=None, mode="ACTIVE", enable_hints=False):
        if self.open_issue or self.finalized or (self.stopped and mode == "ACTIVE"):
            return self
        scopes = self.project(bundle)
        ranked = evaluate(bundle, scopes)
        scope_by_ref = {scope.action_ref: scope for scope in scopes}
        started = perf_counter_ns()
        candidates = (hit.action_ref for hit in ranked) if action_ref is None else (action_ref,)
        for ref in candidates:
            row = next_question(
                bundle,
                scope_by_ref[ref],
                ranked[0].action,
                seen=self.seen,
                asked=self.asked,
                mode=mode,
                enable_hints=enable_hints,
                select_cards=select_cards if ref == ranked[0].action_ref else no_cards,
            )
            if row:
                if batch := current.get():
                    batch.question_ms = (perf_counter_ns() - started) // 1_000_000
                return replace(
                    self,
                    open_issue=Issue(self.version, ref, row["id"], mode == "ACTIVE"),
                    seen=self.seen | {row["id"]},
                    asked=self.asked + (mode == "ACTIVE"),
                )._bind_issue(bundle)
        return self

    def _bind_issue(self, bundle):
        if not self.memory:
            return self
        return replace(self, issue_support=context_memory.issue_support(self, bundle))

    def _change(self, bundle, expected_version):
        self._questions(bundle)
        if self.version != expected_version:
            raise StaleVersion("Reload the current Vee session")
        if self.finalized:
            raise ValueError("Finalized Vee session")
        return replace(self, version=self.version + 1)

    def context_options(self, bundle, *, active_visible=True, scopes=None):
        if self.finalized or (self.open_issue and (not self.open_issue.active or active_visible)):
            return ()
        result = []
        if "Q07" not in self.seen:
            result.append(("Q07", self.base[0].action_ref, None))
        result.extend(
            ("Q11", ref, operation)
            for ref, operation in offered_operations(
                self.project(bundle) if scopes is None else scopes
            )
            if issue_key("Q11", ref, operation) not in self.seen
        )
        return tuple(result)

    def open_context(self, bundle, expected_version, choice, *, active_visible=True):
        updated = self._change(bundle, expected_version)
        if choice not in self.context_options(bundle, active_visible=active_visible):
            raise ValueError("Context question unavailable")
        question_id, action_ref, operation = choice
        key = issue_key(question_id, action_ref, operation)
        return replace(
            updated,
            open_issue=Issue(updated.version, action_ref, question_id, False, operation),
            seen=self.seen | {key},
        )._bind_issue(bundle)

    def answer(
        self,
        bundle,
        expected_version,
        issue_number,
        codes,
        *,
        select_cards=no_cards,
        event=None,
        offer=True,
    ):
        updated = self._change(bundle, expected_version)
        issue = self.open_issue
        if issue is None or issue.number != issue_number:
            raise ValueError("Question issue is closed or stale")
        row = question_for_issue(self._questions(bundle), issue)
        selected = validate_selection(row, codes)
        answer = Answer(issue, tuple(option["code"] for option in selected) or ("SKIP",))
        answered = replace(
            updated, open_issue=None, issue_support=None, answers=self.answers + (answer,)
        )
        if self.memory and selected:
            answered = context_memory.record(answered, bundle, issue, answer, event)
        return answered._offer(bundle, select_cards) if issue.active and offer else answered

    def edit_answer(self, bundle, expected_version, issue_number, codes, *, event=None):
        if "SKIP" in codes:
            raise ValueError("Use retract to remove an answer")
        prior = next(
            (
                item
                for item in self.answers
                if item.issue.number == issue_number and item.codes != ("SKIP",)
            ),
            None,
        )
        if prior is None:
            raise ValueError("No active answer at this issue")
        row = question_for_issue(self._questions(bundle), prior.issue)
        selected = validate_selection(row, codes)
        changed = Answer(prior.issue, tuple(option["code"] for option in selected))
        if changed == prior:
            return self._change(bundle, expected_version)
        return self._replace_answer(bundle, expected_version, prior, changed, event)

    def retract(self, bundle, expected_version, issue_number, *, event=None):
        prior = next(
            (answer for answer in self.answers if answer.issue.number == issue_number), None
        )
        if prior is None or prior.codes == ("SKIP",):
            raise ValueError("No active answer at this issue")
        return self._replace_answer(bundle, expected_version, prior, None, event)

    def _replace_answer(self, bundle, expected_version, prior, replacement, event):
        updated = self._change(bundle, expected_version)
        if self.memory:
            remaining = tuple(
                replacement if a == prior else a
                for a in self.answers
                if a != prior or replacement is not None
            )
            updated = context_memory.record(
                replace(updated, answers=remaining),
                bundle,
                prior.issue,
                replacement,
                event,
            )
            return updated.recheck_issue(bundle)
        # A dependent answer in this action is invalidated. Self-opened source
        # access is independent. It neither affects policy nor enables a later question.
        answers = []
        for answer in self.answers:
            if answer == prior:
                if replacement is not None:
                    answers.append(replacement)
            elif (
                not prior.issue.active
                or answer.issue.action_ref != prior.issue.action_ref
                or answer.issue.number < prior.issue.number
                or answer.issue.question_id == "Q07"
            ):
                answers.append(answer)
        return replace(updated, open_issue=None, answers=tuple(answers))

    def recheck_issue(self, bundle):
        issue = self.open_issue
        if not issue or not self.memory:
            return self
        scopes = self.project(bundle)
        if not context_memory.question_still_supported(self, bundle):
            return replace(self, open_issue=None, issue_support=None)
        keep = False
        if issue.active:
            scope = next((s for s in scopes if s.action_ref == issue.action_ref), None)
            row = self._questions(bundle)[issue.question_id]
            if scope and not self.stopped and evaluate(bundle, scopes)[0].action != "PAUSE":
                flags = context_memory.issue_signals(self, scope)
                keep = (
                    not flags.intersection(row["blocks"])
                    and not flags.intersection(
                        {"PENDING", "CONFLICT", "NO_RIGHTS", "CLOSED", "REVIEW_SCOPE"}
                    )
                    and not ("PERSONAL" in row["all"] and flags & {"GENERAL", "QUOTED_ONLY"})
                    and all(flags.intersection(g) for g in requirements(row, issue))
                    and row["target"] not in scope.known
                    and row["context_key"] not in scope.known
                )
        elif issue.question_id == "Q07":
            keep = True
        elif issue.question_id == "Q11":
            keep = (issue.action_ref, issue.operation) in offered_operations(scopes)
        return self if keep else replace(self, open_issue=None, issue_support=None)

    def reopen(self, bundle, expected_version):
        self._questions(bundle)
        if self.version != expected_version:
            raise StaleVersion("Reload the current Vee session")
        if not self.finalized:
            raise ValueError("Only a finalized session can reopen")
        return replace(self, version=self.version + 1, finalized=False, stopped=True)

    def stop(self, bundle, expected_version):
        return replace(
            self._change(bundle, expected_version),
            stopped=True,
            open_issue=None,
            issue_support=None,
        )

    def finalize(self, bundle, expected_version):
        return replace(
            self._change(bundle, expected_version),
            finalized=True,
            open_issue=None,
            issue_support=None,
        )
