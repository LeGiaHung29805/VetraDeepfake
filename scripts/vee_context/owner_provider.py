"""A restricted Gemini runtime for the server-side V2 practice catalogue.

No session identifiers, evidence or owner input cross this interface. A real
provider may only be constructed after the pinned plan and both models pass.
"""

import os
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, sleep

from backend.app.vee.api_models import VeeRagSource
from backend.app.vee.gemini import ContextGemini, ProviderError
from backend.app.vee.rag_lookup import Evidence

from . import owner_fields, owner_history
from .evidence007 import gate, study
from .evidence007.audit import MODEL_METADATA
from .evidence007.engine import Runner
from .generation import aliases
from .latency.runtime import LITE, Transport
from .ledger import Journal, Stop
from .owner_plan import (
    CLOSED_PIN,
    LIMITS,
    RUN,
    Catalog,
    compile_plan,
)
from .owner_plan import HOME as ARCHIVE
from .owner_plan import NEXT as HOME
from .pairs import digest, exclusive, read, require
from .provider import EMBED, check_model, decode

REASONS = {
    "SUPPORTED": "RAG_GROUNDED",
    "UNSUPPORTED_OPERATION": "RAG_CHANGE",
    "UNSUPPORTED_INTENT": "RAG_UNSUPPORTED",
    "PARTIAL": "RAG_PARTIAL",
    "MISSING_ASPECT": "RAG_PARTIAL",
    "UNBOUND_ASPECT": "RAG_UNBOUND",
    "AMBIGUOUS_FOCUS": "RAG_UNBOUND",
    "WEAK_RETRIEVAL": "RAG_WEAK",
    "DENSE_DISAGREEMENT": "RAG_WEAK",
    "MODEL_ABSTAIN": "RAG_MODEL_ABSTAIN",
    "WRONG_STAGE": "RAG_WRONG_STAGE",
    "STALE": "STALE_REVISION",
    "TIMEOUT": "TIMEOUT",
    "MODEL_ERROR": "RAG_PROVIDER",
    "EMBED_ERROR": "RAG_PROVIDER",
    "NO_SUPPORT": "RAG_NO_SUPPORT",
}


def validate_release(pin):
    require(pin != CLOSED_PIN, "CLOSED_COHORT")
    owner_history.ensure_open(pin)
    study.permit(ARCHIVE, "local")
    require(
        not os.getenv("CI")
        and os.getenv("VETRA_CONTEXT_LAB") == "1"
        and os.getenv("VETRA_VEE_RAG") == "1"
        and os.getenv("VETRA_GUARD_CREDIT") == "1"
        and os.getenv("VETRA_CONTEXT_APPROVED_MANIFEST") == pin,
        "DISABLED",
    )
    for purpose in ("embed", "generate", "display"):
        study.permit(HOME, purpose)


def check_models(embed, lite):
    metadata = decode(embed.request(EMBED), 65536)
    check_model(EMBED, metadata)
    expected = {EMBED: digest(metadata), LITE: lite.metadata(LITE)}
    require(expected == MODEL_METADATA, "MODEL_CHANGED")
    return expected


def metered(step, usage):
    if not usage or type(usage.get("input")) is not int:
        return {}
    inp = usage["input"]
    out = 0 if step == "EMB" else usage.get("output")
    if type(out) is not int or not 0 <= inp <= 1_000_000 or not 0 <= out <= 65_536:
        return {}
    return {
        "input_tokens": inp,
        "output_tokens": out,
        "tenths_micro_usd": 2 * inp if step == "EMB" else 3 * inp + 25 * out,
    }


def checked_sources(cards, lines):
    """Bind by citation ID. The ranker and renderer may order a pair differently."""
    refs = aliases(cards)
    require(cards and len(refs) == len(cards) == len(lines), "UNSUPPORTED_SOURCE")
    seen = set()
    result = []
    for line in lines:
        keys = line["refs"]
        require(
            len(keys) == 1 and keys[0] in refs and keys[0] not in seen,
            "UNSUPPORTED_SOURCE",
        )
        key = keys[0]
        seen.add(key)
        card = refs[key]
        require(
            card.permit("display")
            and card.permit("local")
            and card.lines[0] == line["text"],
            "UNSUPPORTED_SOURCE",
        )
        result.append(
            VeeRagSource(reference=card.key, title=card.title, excerpt=line["text"])
        )
    return tuple(result)


class SourceIndex(Runner):
    """One wire at a time on the same TLS session as later owner lookups."""

    def _fetch(self, step, body, deadline):
        require(step == "EMB", "INDEX_ONLY")

        def before_send():
            study.permit(ARCHIVE, "local")
            for root in (HOME, self.root):
                study.permit(root, "embed")
                study.permit(root, "index")

        return self.lite.embed(body, deadline=deadline, before_send=before_send)


class Observed(Runner):
    """Reuse the same sealed Dense, selection and citation gates as 007."""

    selection_message = staticmethod(owner_fields.lookup_message)
    check_selection = staticmethod(owner_fields.current)
    comparison_key = "filter_timeline"

    def __init__(self, provider, book, live, trace):
        super().__init__(
            provider.root, provider.plan, book, provider.embed, provider.lite
        )
        self.index = provider.index
        self.live = live
        self.trace = trace
        self.evidence_start = None

    def _fetch(self, step, body, deadline):
        # Runner submits this method only after the durable IN_FLIGHT commit.
        phase = "EMBED" if step == "EMB" else "SELECT"
        self.trace.record(phase, "RESERVED", "PENDING")

        def before_send():
            try:
                valid = self.live() and perf_counter() < deadline
            except Exception:  # noqa: BLE001  # An unreadable session cannot grant access.
                valid = False
            if not valid:
                raise ProviderError("SCOPE_CHANGED")

        def sent():
            self.trace.record(phase, "DISPATCHED", "PENDING")

        if step == "EMB":
            return self.lite.embed(
                body, deadline=deadline, before_send=before_send, sent=sent
            )
        return self.lite.generate(
            LITE, body, False, deadline, before_send=before_send, sent=sent
        )

    def request(self, ref, step, body, **kwargs):
        start = perf_counter()
        result = super().request(ref, step, body, **kwargs)
        row = self.book.row(digest([self.plan["run"], ref, step]))
        data = row["data"]
        receipt = metered(step, data.get("usage"))
        reason = (
            "RECORDED"
            if row["state"] == "SUCCEEDED"
            else {
                "HTTP_429": "RAG_RATE_LIMIT",
                "TIMEOUT": "TIMEOUT",
                "SCOPE_CHANGED": "STALE_REVISION",
                "INVALID_RANK": "RAG_MALFORMED",
                "MODEL_DRIFT": "RAG_MALFORMED",
                "INVALID_RESPONSE": "RAG_MALFORMED",
                "INCOMPLETE": "RAG_MALFORMED",
            }.get(data.get("error"), "RAG_PROVIDER")
        )
        if reason == "RECORDED" and perf_counter() >= kwargs["deadline"]:
            reason = "RAG_LATE"
        self.trace.record(
            "EMBED" if step == "EMB" else "SELECT",
            reason,
            "OK" if reason == "RECORDED" else "ERROR",
            start=start,
            **receipt,
        )
        if step == "G3" and result is not None:
            self.evidence_start = perf_counter()
        return result


class GeminiOwner:
    mode = "GEMINI"

    def __init__(self, pin, *, wave=None):
        validate_release(pin)
        self.approval = pin
        if wave is None:
            require(not (HOME / "series.json").exists(), "SERIES_LOCKED")
            self.root = HOME
        else:
            from .owner_series import resolve

            self.root, pin = resolve(pin, wave)
        self.pin = pin
        self.plan = read(self.root / "plan.json")
        require(self.plan["run"] != RUN, "CLOSED_COHORT")
        self.catalog = Catalog(
            read(self.root / "catalog.json"), expected=self.plan["catalog"]
        )
        require(
            digest(self.plan)
            == pin
            == digest(compile_plan(self.catalog, self.plan["gold"])),
            "PLAN_DRIFT",
        )
        require(
            not any(
                (self.root / f).exists()
                for f in ("started.json", "outbox.sqlite3", "closed.json")
            ),
            "SEALED",
        )
        self.index = {}
        self.stopped = True
        self.embed = None
        self.lite = None

    def _validate(self):
        validate_release(self.approval)
        if self.root != HOME:
            require(not (HOME / "closed.json").exists(), "SEALED")
            for purpose in ("embed", "generate", "display"):
                study.permit(self.root, purpose)

    def journal(self):
        return Journal(self.root, run=self.plan["run"], pin=self.pin, **LIMITS)

    def prepare(self):
        """One index per release. All model checks precede sending any exercise."""
        self._validate()
        require(not self.index and not (self.root / "started.json").exists(), "SEALED")
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        self.embed = ContextGemini()
        self.lite = Transport(key)
        del key
        metadata = check_models(self.embed, self.lite)
        self.embed = None  # The serial transport now owns the only needed credential.
        exclusive(self.root / "started.json", {"pin": self.pin, "models": metadata})
        with self.journal() as book, ThreadPoolExecutor(1) as io:
            worker = SourceIndex(self.root, self.plan, book, self.embed, self.lite)
            for card in self.catalog.cards:
                self._validate()
                worker.build((card,), io)
                require(not book.settings()["halt"], "HALTED")
                sleep(2.1)
            require(len(worker.index) == 18, "INDEX_UNAVAILABLE")
            self.index = worker.index
        self.stopped = False

    def close(self):
        self.stopped = True
        if self.lite:
            self.lite.close()
        self.lite = self.embed = None
        self.index = {}

    def available(self):
        if self.stopped or len(self.index) != 18:
            return False
        try:
            self._validate()
            return digest(self.plan) == self.pin
        except (ValueError, OSError):
            return False

    def offer(self, stage):
        return self.catalog.offer(stage)

    def lookup(self, stage, code, live, trace, deadline):
        require(self.available(), "DISABLED")
        item = self.catalog.item(stage, code)
        gate.authorized(item)
        result = Evidence("UNAVAILABLE")
        record = {}

        def auth():
            return (item.policy if live() else "", ())

        def report_dense(start, count):
            trace.record("DENSE", "RAG_RETRIEVED", start=start, candidates=count)

        def emit(cards, lines, reason):
            nonlocal result
            require(not record.get("display"), "ALREADY_RETURNED")
            record["display"] = True
            record["reason"] = reason
            record["claims"] = [c.topic for c in cards]
            if reason == "TIMEOUT":
                result = Evidence("TIMEOUT")
            elif reason == "STALE":
                result = Evidence("STALE")
            elif reason in {"EMBED_ERROR", "MODEL_ERROR"} or reason not in REASONS:
                result = Evidence("UNAVAILABLE")
            elif reason != "SUPPORTED":
                result = Evidence("NO_SUPPORT")
            else:
                study.permit(self.root, "display")
                result = Evidence("SUPPORTED", checked_sources(cards, lines))
            trace.record(
                "EVIDENCE",
                REASONS.get(reason, "RAG_MALFORMED"),
                "OK"
                if result.sources
                else "SKIPPED"
                if result.reason == "NO_SUPPORT"
                else "FALLBACK",
                start=worker.evidence_start,
                sources=len(result.sources),
            )

        try:
            with self.journal() as book, ThreadPoolExecutor(1) as io:
                worker = Observed(self, book, live, trace)
                try:
                    worker.combine(
                        io, item, record, deadline, emit, auth, on_dense=report_dense
                    )
                finally:
                    if book.settings()["halt"] or any(
                        r["state"] in {"UNKNOWN_SENT", "IN_FLIGHT"}
                        or r["data"].get("error") in {"HTTP_429", "HTTP_503"}
                        or r["paid"] is None
                        for r in book.rows()
                    ):
                        self.stopped = True
        except Stop as exc:
            trace.record(
                "EVIDENCE",
                "RAG_REPLAY" if str(exc) == "ALREADY_SENT" else "RAG_BUDGET",
                "ERROR",
            )
            return Evidence("UNAVAILABLE")
        except ValueError:
            trace.record("EVIDENCE", "RAG_MALFORMED", "ERROR")
            return Evidence("UNAVAILABLE")
        exclusive(self.root / "results" / (code + ".json"), record)
        return result
