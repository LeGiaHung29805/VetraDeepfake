"""Local ENG03_44 extraction for one authorized case at a time.

Segment is internal adapter input, never a client payload. Free chat can only
suggest candidates. Self-reports go through the versioned Session questions.
"""

from dataclasses import dataclass, replace

from .bundle import load_bundle
from .engine import DEVICE, Scope, validate_selection
from .observations import Observation, project, valid_span
from .session import Session
from .vietnamese import candidates, normalize

VERSION = "ML0_VI_1"


@dataclass(frozen=True)
class Segment:
    evidence_id: str
    text: str
    source: str = "MANUAL"
    start_ms: int | None = None
    end_ms: int | None = None
    # Adapter checked rights, channel quality and exact media/segment binding.
    approved: bool = False
    origin: str | None = None  # shared only for known copies of one utterance
    chat: bool = False

    def eligible(self, duration_ms):
        if not self.text.strip() or not valid_span(self.start_ms, self.end_ms):
            return False
        if self.source == "MANUAL":
            return self.start_ms is None
        return (
            self.source in {"ASR", "OCR"}
            and self.approved is True
            and not self.chat
            and type(duration_ms) is int
            and self.end_ms is not None
            and self.end_ms <= duration_ms
        )


def _segments(inputs, duration_ms):
    seen = set()
    groups = {}
    for item in inputs:
        if not item.evidence_id.strip() or item.evidence_id in seen:
            raise ValueError("Missing or duplicate segment ID")
        seen.add(item.evidence_id)
        if not item.eligible(duration_ms):
            continue
        # Each set of copies must share a common interval and verified origin.
        key = (
            (item.origin, normalize(item.text), item.chat)
            if item.origin and item.source != "MANUAL"
            else (item.evidence_id,)
        )
        groups.setdefault(key, []).append(item)
    for group in groups.values():
        copies = []
        end = None
        for item in sorted(group, key=lambda s: (s.start_ms or 0, s.evidence_id)):
            if copies and item.start_ms >= end:
                yield copies
                copies = []
            end = min(end, item.end_ms) if copies else item.end_ms
            copies.append(item)
        yield copies


def extract(inputs, *, duration_ms=None):
    events = []
    for copies in _segments(inputs, duration_ms):
        item = copies[0]
        ids = tuple(s.evidence_id for s in copies)
        for index, c in enumerate(candidates(normalize(item.text)), 1):
            events.append(
                Observation(
                    event_id=f"EV_{item.evidence_id}_{index}",
                    action_ref=f"ACT_{item.evidence_id}_{c.scope}",
                    source=item.source,
                    label=c.label,
                    aspect=c.aspect,
                    polarity=c.polarity,
                    evidence_ids=ids,
                    extractor_version=VERSION,
                    usable=True,
                    status="PENDING" if item.chat else "ACTIVE",
                    actor=c.actor,
                    target=c.target,
                    start_ms=item.start_ms,
                    end_ms=item.end_ms,
                )
            )
    return tuple(events)


CHAT_HINTS = {
    "AUTH": {"AUTH_UNCLEAR"},
    "PAY": {"PAYMENT_GAP"},
    "INSTALL_REQUEST": {"DEVICE_GAP"},
    "SCREEN_REQUEST": {"SUPPORT_UNVERIFIED", "ACCESS_GAP"},
}


def start_session(events, *, personal_payment=False, personal_chat=False):
    events = tuple(events)
    scopes = project(events)
    # Use a single unambiguous chat suggestion to offer a bank question.
    # No raw candidate becomes a direct fact or an answer.
    if personal_chat and not scopes:
        hints = [
            e
            for e in events
            if e.status == "PENDING"
            and e.source == "MANUAL"
            and e.usable
            and e.polarity == "DIRECT"
            and (e.aspect or e.label) in CHAT_HINTS
        ]
        if len(hints) == 1:
            hint = hints[0]
            flags = frozenset({"PERSONAL"} | CHAT_HINTS[hint.aspect or hint.label])
            scopes = (Scope(hint.action_ref, flags=flags),)
    # Only explicit personal context with one known recipient permits Q04.
    if personal_payment and len(scopes) == 1 and "PAY" in scopes[0].direct:
        scopes = (replace(scopes[0], flags=frozenset({"PERSONAL", "RECIPIENT_PRESENT"})),)
    return Session.start(load_bundle(), scopes)


def self_reports(session, events):
    """Reconstruct current ML0 answers for an audit within this case and version."""
    bundle = load_bundle()
    if session.bundle_digest != bundle.digest:
        raise ValueError("Wrong session bundle")
    questions = {row["id"]: row for row in bundle.questions}
    by_ref = {e.action_ref: e for e in events if e.usable and e.status in {"ACTIVE", "PENDING"}}
    reports = []
    for answer in session.answers:
        issue = answer.issue
        if issue.question_id not in {"Q01", "Q13", "Q14", "Q15", "Q04"}:
            continue
        source = by_ref[issue.action_ref]
        row = questions[issue.question_id]
        for option in validate_selection(row, answer.codes):
            fact = option["fact"]
            ref = f"{issue.question_id}_{issue.number}_V{session.version}"
            reports.append(
                Observation(
                    "EV_" + ref,
                    issue.action_ref,
                    "SELF_REPORT",
                    fact["event"],
                    row["target"] if row["target"] in DEVICE else None,
                    fact["value"],
                    (ref,),
                    VERSION,
                    usable=True,
                    actor="VIEWER",
                    target=source.target,
                )
            )
    return tuple(reports)


def main():
    """Local demonstration only. Do not pass transcript text via shell arguments."""
    from argparse import ArgumentParser

    from .replay import demo_selector

    parser = ArgumentParser(description="ML0 · lời thoại mẫu một dòng từ stdin")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--personal-payment", action="store_true", help="Có người nhận tiền cần đối chiếu"
    )
    mode.add_argument("--personal-chat", action="store_true", help="Chat cá nhân cần xác nhận")
    args = parser.parse_args()
    bundle = load_bundle()
    events = extract([Segment("LOCAL", input(), chat=args.personal_chat)])
    session = start_session(
        events, personal_payment=args.personal_payment, personal_chat=args.personal_chat
    )
    questions = {q["id"]: q for q in bundle.questions}
    select = demo_selector("TEST_R8")
    while True:
        hit = session.result(bundle)[0]
        print(f"{hit.rule} · {hit.action} · {hit.text}", flush=True)
        if cards := session.result(bundle, select_cards=select)[0].card_ids:
            print("Thẻ minh họa · " + ", ".join(cards))
        issue = session.open_issue
        if issue:
            question = questions[issue.question_id]
            print(question["prompt"])
            for option in question["options"]:
                print(option["code"], option["label"])
        elif session.answers and session.answers[0].codes != ("SKIP",):
            print("Nhập mã khác để sửa, RETRACT để rút hoặc Enter để kết thúc.")
        else:
            return
        try:
            value = input().strip().upper()
            if not value:
                return
            if issue:
                session = session.answer(bundle, session.version, issue.number, (value,))
            elif value == "RETRACT":
                session = session.retract(bundle, session.version, session.answers[0].issue.number)
            else:
                session = session.edit_answer(
                    bundle, session.version, session.answers[0].issue.number, (value,)
                )
        except EOFError:
            return
        except ValueError:
            print("Chọn một mã hợp lệ.")


if __name__ == "__main__":
    main()
