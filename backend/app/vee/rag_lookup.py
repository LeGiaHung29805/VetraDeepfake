"""Optional read-only evidence on a synthetic V2 session.

The session owns the rule, current scope and binding. The provider adapter gets
one authorized exercise code, never an actor, raw user input or a case. Each
database read ends before network I/O. No background result writes to Vee.
"""

import hmac
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from time import perf_counter
from typing import Literal
from urllib.parse import urlsplit

from ..access.auth import bearer
from ..monitoring.vee_rag import Trail
from ..storage.transactions import Problem, mac, require_ready
from . import service
from .api_models import VeeRagAnswer, VeeRagOffer, VeeRagSource

STAGES = {"NOT_STARTED", "PREPARING", "DONE"}
LIMIT = 2.75


@dataclass(frozen=True)
class Evidence:
    reason: Literal["SUPPORTED", "NO_SUPPORT", "TIMEOUT", "UNAVAILABLE", "STALE"]
    sources: tuple[VeeRagSource, ...] = ()

    def __post_init__(self):
        if (
            self.reason not in {"SUPPORTED", "NO_SUPPORT", "TIMEOUT", "UNAVAILABLE", "STALE"}
            or not isinstance(self.sources, tuple)
            or (self.reason == "SUPPORTED") != bool(self.sources)
            or len(self.sources) > 3
            or not all(isinstance(s, VeeRagSource) for s in self.sources)
            or len({s.reference for s in self.sources}) != len(self.sources)
        ):
            # An inconsistent provider result must fall back before serialization.
            raise ValueError("INVALID_RAG_EVIDENCE")


def configure(provider, config, origin, test):
    if (
        provider is None
        or os.getenv("VETRA_VEE_RAG") != "1"
        or not config["context_enabled"]
        or not config["sample_kb"]
        or config["published_kb"]
        or urlsplit(origin).hostname
        not in ({"localhost", "127.0.0.1", "testserver"} if test else {"localhost", "127.0.0.1"})
        or urlsplit(origin).scheme != "https"
    ):
        return None
    if provider.mode == "GEMINI":
        if os.getenv("CI") or os.getenv("VETRA_CONTEXT_LAB") != "1":
            return None
    elif not test or provider.mode != "TEST":
        return None
    return Lookup(provider)


def scope(view):
    if not view.context or view.state != "ACTIVE":
        return None, "CLOSED"
    if view.decision.action == "PAUSE":
        return None, "PAUSE_FIRST"
    if view.decision.action != "VERIFY" or view.decision.rule != "R08":
        return None, "NOT_VERIFY"
    if view.question:
        return None, "OPEN_QUESTION"
    # Never infer progress from a card. Two distinct states can select K35.
    answers = [
        a
        for a in view.answers
        if a.action_ref == view.decision.action_ref and a.question_id in {"Q11", "Q15"}
    ]
    fields = {a.question_id: a.selections for a in answers}
    if len(answers) != 2 or fields.get("Q15") != ["YES"] or len(fields.get("Q11", [])) != 1:
        return None, "RAG_PROGRESS"
    progress = next(a for a in answers if a.question_id == "Q11")
    if not any(
        fact.source == "SELF_REPORT"
        and fact.issue == progress.issue
        and fact.action_ref == progress.action_ref
        and fact.operation == "SCREEN_REQUEST"
        for fact in view.context.facts
    ):
        return None, "RAG_SCOPE"
    stage = fields["Q11"][0]
    if stage not in STAGES:
        return None, "RAG_PROGRESS"
    anchor = "K39" if stage == "DONE" else "K35"
    if (
        not view.knowledge
        or view.knowledge.release != "TEST_R8"
        or [c.id for c in view.knowledge.cards] != [anchor]
    ):
        return None, "SOURCE_REVOKED"
    return stage, "RAG_ALLOWED"


def same_version(view, body):
    return (
        view.context is not None
        and view.version == body.expected_version
        and hmac.compare_digest(view.context.binding, body.binding)
        and hmac.compare_digest(view.bundle_digest, body.bundle_digest)
    )


class Lookup:
    """One outstanding operation across the pilot. The durable ledger is authoritative."""

    def __init__(self, provider):
        self.provider = provider
        self.lock = threading.Lock()
        self.running = False
        self.spent = set()
        self.keys = {}
        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="vee-lookup")

    def enabled(self):
        return (
            os.getenv("VETRA_VEE_RAG") == "1"
            and (
                self.provider.mode == "TEST"
                or (os.getenv("VETRA_CONTEXT_LAB") == "1" and not os.getenv("CI"))
            )
            and self.provider.available()
        )

    def offer(self, view):
        stage, _ = scope(view)
        if not stage:
            return
        try:
            if self.enabled():
                offer = self.provider.offer(stage)
                if not offer or offer.stage != stage:
                    return
                with self.lock:
                    choices = [x for x in offer.questions if x.code not in self.spent]
                # An empty list lets the owner recheck authority for the last result.
                view.rag = VeeRagOffer(
                    mode=self.provider.mode,
                    release=offer.release,
                    stage=stage,
                    interface=offer.interface,
                    questions=choices,
                )
        except Exception:  # noqa: BLE001  # Optional guidance cannot suppress a rule.
            return

    def _claim(self, key, body):
        with self.lock:
            if key in self.keys:
                return "RAG_REPLAY" if self.keys[key] == body.code else "KEY_CONFLICT"
            if body.code in self.spent:
                return "RAG_REPLAY"
            if self.running:
                return "RAG_BUSY"
            self.running = True
            self.spent.add(body.code)
            self.keys[key] = body.code
            return None

    def _release(self, _):
        with self.lock:
            self.running = False

    def dispatch(self, db, test, token, rid, key, body, background, started):
        deadline = started + LIMIT

        def snapshot():
            with db.begin() as c:
                require_ready(c)
                actor = bearer(c, token, test)
                view = service.read(c, actor, rid, sample_kb=True)
                # Only synthetic cases can have memory and a sample pin.
                identity = mac(["rag", actor.org, actor.id, rid, key], test)
                return view, identity

        first, identity = snapshot()
        if not first.context:
            raise Problem(409, "VEE_CONTEXT_UNAVAILABLE", current=first.version)
        stage, gate = scope(first)
        trace = Trail(db, rid, first.version, self.provider.mode, stage, first.context.revision)

        def reject(reason, code="VEE_RAG_UNAVAILABLE"):
            trace.record("GATE", reason, "SKIPPED", start=started)
            trace.flush()
            raise Problem(409, code, current=first.version)

        if not same_version(first, body):
            reject("STALE_REVISION", "VEE_CONTEXT_CHANGED")
        if not stage:
            reject(gate)

        def approved():
            if not self.enabled():
                return False
            offer = self.provider.offer(stage)
            return bool(
                offer
                and offer.stage == stage
                and offer.release == body.release
                and any(q.code == body.code for q in offer.questions)
            )

        try:
            allowed = approved()
        except Exception:  # noqa: BLE001
            allowed = False
        if not allowed:
            reject("RAG_RELEASE")
        if conflict := self._claim(identity, body):
            reject(
                "RAG_REPLAY" if conflict == "KEY_CONFLICT" else conflict,
                conflict if conflict == "KEY_CONFLICT" else "VEE_RAG_UNAVAILABLE",
            )
        trace.record("GATE", "RAG_ALLOWED", start=started)

        def live():
            if perf_counter() >= deadline or not approved():
                return False
            current, _ = snapshot()
            return (
                same_version(current, body)
                and scope(current)[0] == stage
                and perf_counter() < deadline
            )

        try:
            future = self.executor.submit(
                self.provider.lookup, stage, body.code, live, trace, deadline
            )
        except RuntimeError:
            self._release(None)
            future = None
        if future:
            future.add_done_callback(self._release)
        try:
            outcome = (
                future.result(timeout=max(0, deadline - perf_counter()))
                if future
                else Evidence("UNAVAILABLE")
            )
            if not isinstance(outcome, Evidence):
                outcome = Evidence("UNAVAILABLE")
        except TimeoutError:
            outcome = Evidence("TIMEOUT")
        except Exception:  # noqa: BLE001  # Do not echo provider exceptions or identifiers.
            outcome = Evidence("UNAVAILABLE")
        try:
            current, _ = snapshot()
            if not same_version(current, body) or scope(current)[0] != stage or not approved():
                outcome = Evidence("STALE")
        except Problem:
            trace.record("RESPONSE", "ACCESS_OR_VERSION", "FALLBACK", start=started)
            trace.flush()
            if future:
                future.add_done_callback(lambda _: trace.flush())
            raise
        except Exception:  # noqa: BLE001
            outcome = Evidence("UNAVAILABLE")
        if perf_counter() >= deadline:
            outcome = Evidence("TIMEOUT")
        status, reason, state = {
            "SUPPORTED": ("GROUNDED", "RAG_RETURNED", "OK"),
            "NO_SUPPORT": ("ABSTAIN", "RAG_ABSTAIN", "SKIPPED"),
            "STALE": ("FALLBACK", "STALE_REVISION", "FALLBACK"),
            "TIMEOUT": ("FALLBACK", "TIMEOUT", "FALLBACK"),
            "UNAVAILABLE": ("FALLBACK", "RAG_FALLBACK", "FALLBACK"),
        }[outcome.reason]
        result = VeeRagAnswer(
            version=first.version,
            binding=body.binding,
            release=body.release,
            code=body.code,
            status=status,
            reason=outcome.reason,
            sources=list(outcome.sources),
        )
        trace.record("RESPONSE", reason, state, start=started, sources=len(result.sources))
        background.add_task(trace.flush)
        if future and outcome.reason == "TIMEOUT":
            # Meter a late response exactly once. Never apply it to the session.
            future.add_done_callback(lambda _: trace.flush())
        return result
