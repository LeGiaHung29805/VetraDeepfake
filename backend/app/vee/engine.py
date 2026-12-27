"""Apply the ENG03 4.4 policy to trusted, scoped evidence and confirmed answers."""

from dataclasses import dataclass, replace
from time import perf_counter_ns

DEVICE = {"INSTALL_REQUEST", "SCREEN_REQUEST"}
ACTION_ORDER = ("PAUSE", "VERIFY", "INSUFFICIENT", "NO_MATCH")
EMPTY = frozenset()


@dataclass(frozen=True)
class Scope:
    action_ref: str
    direct: frozenset[str] = EMPTY
    negated: frozenset[str] = EMPTY
    confirmed: frozenset[str] = EMPTY
    denied: frozenset[str] = EMPTY
    flags: frozenset[str] = EMPTY
    contexts: frozenset[tuple[str, str]] = EMPTY
    quoted: bool = False
    same_payment: bool = False  # Only a trusted, explicit PAY/FIRST link.
    origin_ref: str | None = None  # Identity of the trusted occurrence, never a rule signal.

    @property
    def known(self):
        return (
            self.direct
            | self.negated
            | self.confirmed
            | self.denied
            | {key for key, _ in self.contexts}
        )

    @property
    def signals(self):
        positive = self.direct | self.confirmed
        signals = positive - DEVICE - {"SYNC"}
        if positive & DEVICE:
            signals |= {"APP"}
        if positive & (self.negated | self.denied):
            signals |= {"CONFLICT"}
        if not (positive | self.negated | self.denied) - {"DUBBED", "SYNC"} and not self.quoted:
            signals |= {"NO_CONTENT"}
        return signals

    @property
    def guidance_signals(self):
        return self.signals | self.flags | ((self.direct | self.confirmed) & DEVICE)


@dataclass(frozen=True)
class Decision:
    action_ref: str
    rule: str
    rank: int
    action: str
    template: str
    text: str
    card_ids: tuple[str, ...]


def no_cards(scope, action):
    return ()


LEADS = {
    "PAUSE": ("SHARED_STOP", "AUTH_NOW", "PAID_STOP", "APP_DONE", "MISMATCH_NOW", "PAY_NOW"),
    "VERIFY": ("SOURCE_CHECK", "DENIAL", "PAID_VERIFY", "APP_REVIEW", "PAY_CHECK"),
}


def decide(bundle, scope, select_cards=no_cards):
    rule = next(row for row in bundle.rules if set(row["all"]) <= scope.signals)
    action = rule["action"]
    facts = scope.guidance_signals
    cards = select_cards(scope, action)
    lead = bundle.templates["BASE_" + action]
    for name in LEADS.get(action, ()):
        row = bundle.templates[name]
        if row["action"] != action or not set(row["requires"]) <= facts:
            continue
        if name == "MISMATCH_NOW" and "EXPECTED_RECIPIENT_DIFF" not in facts:
            continue
        if name in {"APP_DONE", "APP_REVIEW"} and "INSTALL_REQUEST" not in facts:
            continue
        if name == "PAY_NOW" and "MONEY_SENT" in facts:
            continue
        lead = row
        break
    return Decision(
        scope.action_ref, rule["id"], rule["rank"], action, lead["id"], lead["text"], cards
    )


def evaluate(bundle, scopes, select_cards=no_cards):
    refs = [scope.action_ref for scope in scopes]
    if len(set(refs)) != len(refs):
        raise ValueError("Duplicate action_ref")
    return tuple(
        sorted(
            (decide(bundle, scope, select_cards) for scope in scopes),
            key=lambda hit: (ACTION_ORDER.index(hit.action), hit.rank, hit.action_ref),
        )
    )


def validate_selection(question, codes):
    if not codes or len(codes) != len(set(codes)):
        raise ValueError("Empty or duplicate selection")
    if tuple(codes) == ("SKIP",):
        return ()
    options = {option["code"]: option for option in question["options"]}
    if (
        not set(codes) <= options.keys()
        or not question["min_choices"] <= len(codes) <= question["max_choices"]
    ):
        raise ValueError("Selection not allowed for this question")
    if len(codes) > 1 and set(codes).intersection(question["exclusive"]):
        raise ValueError("An exclusive choice was combined")
    # Use bank order for retries and for reproducible projections.
    return tuple(option for code, option in options.items() if code in codes)


def apply_choices(scope, question, codes):
    confirmed, denied = set(scope.confirmed), set(scope.denied)
    flags, contexts = set(scope.flags), set(scope.contexts)
    for option in validate_selection(question, codes):
        if fact := option["fact"]:
            if fact["value"] == "YES":
                confirmed.add(question["target"])
            elif fact["value"] == "NO":
                denied.add(question["target"])
        if item := option["context"]:
            contexts.add((item["key"], item["value"]))
        if option["signal"]:
            flags.add(option["signal"])
        match question["id"], option["code"]:
            case "Q08", "AI_IMAGE" | "AI_VOICE":
                flags.add("AI_DECLARED")
            case "Q08", "DUB" | "NARRATION" | "STAGED":
                flags.add("OTHER_DECLARED")
                if option["code"] == "STAGED":
                    flags.add("STAGED_CONTEXT")
            case "Q05", "NEW":
                flags.add("CONTACT_NEW")
            case "Q09", "CHANGED":
                flags.add("AGREEMENT_CHANGED")
            case "Q10", "DENIED":
                flags.add("CHECK_DENIED")
    return replace(
        scope,
        confirmed=frozenset(confirmed),
        denied=frozenset(denied),
        flags=frozenset(flags),
        contexts=frozenset(contexts),
    )


def changes_primary_card(scope, action, question, select_cards):
    from .step_context import note, silent

    started = perf_counter_ns()
    current = select_cards(scope, action)[:1]
    for option in question["options"]:
        projected = apply_choices(scope, question, (option["code"],))
        candidate = select_cards(projected, action)[:1]
        if candidate and candidate != current and candidate[0] in question["card_gates"]:
            note(
                "KNOWLEDGE",
                "CARD_GATE_OPEN",
                ms=(perf_counter_ns() - started) // 1_000_000,
                purpose="QUESTION_GATE",
                question_id=question["id"],
            )
            return True
    note(
        "KNOWLEDGE",
        "CARD_GATE_CLOSED",
        "SKIPPED",
        ms=(perf_counter_ns() - started) // 1_000_000,
        purpose="QUESTION_GATE",
        question_id=question["id"],
    )
    silent("CARD_GATE_CLOSED")
    return False


def next_question(
    bundle,
    scope,
    action,
    *,
    seen=EMPTY,
    asked=0,
    mode="ACTIVE",
    enable_hints=False,
    select_cards=no_cards,
):
    facts = scope.guidance_signals
    if "CONFLICT" in facts:
        from .step_context import silent

        silent("CONFLICT")
    if facts & {"PENDING", "CONFLICT", "NO_RIGHTS", "CLOSED", "REVIEW_SCOPE"}:
        return None
    if mode == "ACTIVE" and (
        action == "PAUSE"
        or asked >= 3
        or facts & {"STOPPED", "DISABLED", "BUDGET_FULL", "OPEN_HELP", "OPEN_SOURCE"}
    ):
        return None
    if {"OPEN_HELP", "OPEN_SOURCE"} <= facts:
        return None
    for row in bundle.questions:
        if row["mode"] != mode or row["id"] in seen or facts.intersection(row["blocks"]):
            continue
        if row["id"] == "Q18" and (not enable_hints or "HINTS_OFF" in facts):
            continue
        if row["target"] in scope.known or row["context_key"] in scope.known:
            continue
        if "PERSONAL" in row["all"] and facts & {"GENERAL", "QUOTED_ONLY"}:
            continue
        if not set(row["all"]) <= facts or row["any"] and not facts.intersection(row["any"]):
            continue
        if row["card_gates"] and not changes_primary_card(scope, action, row, select_cards):
            continue
        return row
    return None
