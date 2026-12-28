"""Build a transient owner preview. Only a later, independently checked command may write."""

import hmac
import threading
import time
from collections import OrderedDict
from uuid import uuid4

from ..storage.transactions import Problem, mac
from . import context_memory
from .api_models import VeeAnswerInput, VeeImpact, VeeRetractInput
from .context_vi import Proposal, Target
from .followup import interpret


class PreviewKeys:
    """Short-lived process-local fingerprints. Never store text, proposals or identities."""

    def __init__(self, *, capacity=4096, lifetime=300):
        self.capacity = capacity
        self.lifetime = lifetime
        self._lock = threading.Lock()
        self._keys = OrderedDict()

    def check(self, actor, request_id, key, body):
        identity = mac(["vee-preview", actor.org, actor.id, request_id, key], actor.test)
        digest = mac([identity.hex(), body.model_dump(mode="json")], actor.test)
        with self._lock:
            now = time.monotonic()
            while self._keys and next(iter(self._keys.values()))[0] <= now:
                self._keys.popitem(last=False)
            if identity in self._keys:
                if not hmac.compare_digest(self._keys[identity][1], digest):
                    raise Problem(409, "KEY_CONFLICT")
                return
            if len(self._keys) >= self.capacity:
                self._keys.popitem(last=False)
            self._keys[identity] = (now + self.lifetime, digest)


KEYS = PreviewKeys()


def propose(state, body, visible):
    by_issue = {a.issue.number: a.issue for a in state.answers if a.codes != ("SKIP",)}
    opened = state.open_issue
    if opened and (not opened.active or visible):
        by_issue[opened.number] = opened
    if body.issue is not None and body.issue not in by_issue:
        raise Problem(409, "VEE_ISSUE_CLOSED", current=state.version)
    if body.mode == "CHOICE":
        return Proposal(
            "SUGGEST", "EXPLICIT", body.op.upper(), body.issue, tuple(body.selections or ())
        )
    targets = [
        Target(i.number, i.question_id, i.operation, i != opened, i.action_ref)
        for i in by_issue.values()
        if body.issue is None or i.number == body.issue
    ]
    if len(targets) > 8:
        return Proposal("CHOOSE", "AMBIGUOUS_TARGET")
    values = {
        a.issue.number: a.codes[0]
        for a in state.answers
        if len(a.codes) == 1 and a.issue.number in by_issue
    }
    return interpret(body.text, targets, selected=body.issue, current=values)


def command(body, proposal):
    fields = {
        "expected_version": body.expected_version,
        "bundle_digest": body.bundle_digest,
        "binding": body.binding,
        "client_event_id": uuid4(),
        "issue": proposal.issue,
        "op": proposal.intent.lower(),
    }
    if proposal.intent == "RETRACT":
        return VeeRetractInput(**fields)
    return VeeAnswerInput(**fields, selections=list(proposal.selections))


def _codes(state, bundle, ref):
    scope = next((s for s in state.project(bundle) if s.action_ref == ref), None)
    if not scope:
        return set()
    return scope.direct | scope.confirmed | scope.flags


def impact(state, after, bundle, issue_number):
    """Compare like scopes. Independent facts can belong to any other authorized task."""
    was = context_memory.details(state, bundle)["facts"]
    current = context_memory.details(after, bundle)["facts"]
    issue = next(
        (a.issue for a in state.answers if a.issue.number == issue_number), state.open_issue
    )
    before = next((f["value"] for f in was if f["issue"] == issue_number), None)
    new = next((f["value"] for f in current if f["issue"] == issue_number), None)
    removed, kept = [], []
    for fact in was:
        if fact["issue"] == issue_number:
            continue
        dest = kept if fact in current else removed
        dest.append(f"{fact['label']} · {fact['value']}")
    if state.open_issue and state.open_issue.number != issue_number and not after.open_issue:
        opened = state.open_issue
        labels = {q["id"]: q["prompt"] for q in bundle.questions}
        removed.append("Câu đang mở · " + labels[opened.question_id])
    old_flags = _codes(state, bundle, issue.action_ref)
    new_flags = _codes(after, bundle, issue.action_ref)
    progress = next(
        (a.codes[0] for a in after.answers if a.issue == issue and issue.question_id == "Q11"), None
    )
    closes = any(
        a.issue.question_id == "Q11" and not any(b.issue == a.issue for b in after.answers)
        for a in state.answers
    )
    if state.open_issue and state.open_issue.question_id == "Q11" and not after.open_issue:
        closes = not any(a.issue == state.open_issue for a in after.answers)
    return VeeImpact(
        remove=sorted(old_flags - new_flags),
        keep=sorted(old_flags & new_flags),
        progress_after=progress,
        removed_facts=removed,
        kept_facts=kept,
        before=before,
        after=new or ("Rút lời khai" if before else "Bỏ qua"),
        closes_progress=closes,
    )
