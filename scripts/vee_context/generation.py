"""G4a checks evidence after packing. G4b consumes an independent D08 miss only."""

import json

from backend.app.vee import flex, flex_language
from backend.app.vee.retrieval import evaluate_support

from .pairs import digest, dump, exact, require

# Original realizations from the finite grammar. No fixture prose or user transcripts.
LAB_FORMS = {
    "PAY": [
        "Video có nhắc đến yêu cầu trả tiền.",
        "Trong video có yêu cầu thanh toán này.",
    ],
    "SUPPORT_INTRO": [
        "Người nói trong video tự xưng là nhân viên hỗ trợ.",
        "Trong video, người nói tự giới thiệu làm hỗ trợ.",
    ],
    "CHECK_SAME": [
        "Theo bạn, mình chỉ hỏi lại chính tài khoản gửi yêu cầu.",
        "Bạn cho biết bạn mới hỏi lại chính tài khoản gửi yêu cầu.",
    ],
    "CHECK_UNREACHABLE": [
        "Theo bạn, mình không liên hệ được.",
        "Bạn cho biết bạn chưa liên hệ được.",
    ],
    "INSTALL_REQUEST": [
        "Theo bạn, họ đã yêu cầu cài đặt ứng dụng.",
        "Bạn cho biết họ nhờ cài ứng dụng.",
    ],
    "SCREEN_REQUEST": [
        "Theo bạn, họ đã yêu cầu chia sẻ màn hình.",
        "Bạn cho biết họ nhờ chia sẻ màn hình.",
    ],
}

REASONS = {
    frozenset(["pay", "same"]): ("PAY", "CHECK_SAME"),
    frozenset(["pay", "unreachable"]): ("PAY", "CHECK_UNREACHABLE"),
    frozenset(["install"]): ("SUPPORT_INTRO", "INSTALL_REQUEST"),
    frozenset(["screen"]): ("SUPPORT_INTRO", "SCREEN_REQUEST"),
}


def flex_input(frame):
    pair = REASONS.get(frozenset(frame["signals"]))
    require(frame.get("no_card") is True and pair is not None, "INVALID_GROUNDING")
    return flex.build(
        [
            {"ref": "E1", "kind": "OBSERVED", "meaning": pair[0], "required": True},
            {"ref": "U1", "kind": "CONFIRMED", "meaning": pair[1], "required": True},
        ]
    )


def explain_data(payload):
    result = []
    for clause in json.loads(payload)["clauses"]:
        meaning = clause["meaning"]
        forms = LAB_FORMS[meaning]
        require(
            all(flex_language.parse(f) == [meaning] for f in forms), "INVALID_GROUNDING"
        )
        result.append(
            {"ref": clause["ref"], "choices": forms, "required": clause["required"]}
        )
    return {"format": "FLEX_V1", "clauses": result}


def reasoned(result, payload):
    try:
        lines = flex.validate(payload, dump(result))
        words = [m for text in lines for m in flex_language.parse(text)]
        require(
            all(text in LAB_FORMS[m] for text, m in zip(lines, words, strict=True)),
            "INVALID_GROUNDING",
        )
        return {"claims": words, "count": len(lines), "digest": digest(lines)}
    except (ValueError, TypeError, KeyError, AttributeError):
        raise ValueError("INVALID_GROUNDING") from None


def aliases(cards):
    return {f"a{n}": c for n, c in enumerate(sorted(cards, key=lambda x: x.key))}


def pack_data(query, refs):
    require(bool(refs) and all(c.permit("generate") for c in refs.values()), "DENIED")
    return {
        "query": query,
        "sources": [
            {"ref": k, "condition": c.context, "choices": list(c.lines)}
            for k, c in refs.items()
        ],
    }


def grounded(reply, refs, needed, denied, *, signals=None):
    exact(reply, {"sentences"})
    items = reply["sentences"]
    require(isinstance(items, list) and 1 <= len(items) <= 3, "INVALID_GROUNDING")
    claims = []
    variants = []
    evidence = []
    for item in items:
        exact(item, {"refs", "text"})
        keys = item["refs"]
        require(
            isinstance(keys, list) and len(keys) == 1 and keys[0] in refs,
            "INVALID_GROUNDING",
        )
        card = refs[keys[0]]
        require(
            card.permit("generate", denied)
            and card.topic not in claims
            and item["text"] in card.lines,
            "UNSUPPORTED_CLAIM",
        )
        from .corpus import eligible

        live = set(signals or ())
        require(eligible((card,), live, denied) == (card,), "STALE")
        phase = card.stages & live
        require(len(phase) == 1 and card.work in live, "STALE")
        scope = digest(sorted(live))
        support = evaluate_support(
            kind="KNOWLEDGE",
            claim=card.topic,
            facts=(card.work, *phase),
            active=live,
            sources=(card.source(),),
            scope=scope,
            current=scope,
            purpose="generate",
        )
        require(support.verdict == "SUPPORTED", "UNSUPPORTED_CLAIM")
        claims.append(card.topic)
        variants.append(card.lines.index(item["text"]))
        evidence.append(support.sources[0].digest)
    require(set(claims) == set(needed), "MISSING_CONDITION")
    return {
        "claims": claims,
        "count": len(claims),
        "variants": variants,
        "sources": evidence,
        "digest": digest(items),
    }
