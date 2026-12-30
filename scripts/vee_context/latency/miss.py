"""New typed exercises at the G4b boundary. No session, KB text or old fact set."""

from dataclasses import dataclass

from backend.app.vee import flex, flex_language

from ..generation import REASONS
from ..pairs import digest, dump, require
from ..provider import candidate, decode, generation

# Newly authored pairs. Never export production, test fixtures or model answers.
FORMS = {
    "TRANSFER_REQUEST": (
        "Video có đề nghị chuyển tiền.",
        "Video có nhắc đến yêu cầu chuyển tiền này.",
    ),
    "PAY": ("Video có nhờ thanh toán.", "Video đề cập đến yêu cầu trả tiền này."),
    "CHECK_SAME": (
        "Theo bạn, bạn chỉ hỏi lại chính tài khoản đã gửi yêu cầu.",
        "Bạn cho biết mình chỉ hỏi lại chính tài khoản gửi yêu cầu.",
    ),
    "CHECK_UNREACHABLE": (
        "Theo bạn, bạn chưa liên hệ được.",
        "Bạn cho biết mình không liên hệ được.",
    ),
    "CLAIM_FAMILY": (
        "Theo bạn, người nhờ tự nhận là người thân.",
        "Bạn cho biết người nhờ tự xưng là người thân.",
    ),
    "FORWARDED": (
        "Bạn cho biết yêu cầu này được chuyển tiếp trong tin nhắn riêng.",
        "Theo bạn, yêu cầu được chuyển tiếp qua tin nhắn riêng.",
    ),
    "QR_REMOTE": (
        "Bạn cho biết mã QR dùng để thanh toán từ xa.",
        "Theo bạn, mã QR dùng để trả tiền từ xa.",
    ),
    "AGREEMENT_CHANGED": (
        "Theo bạn, thông tin đã khác với thỏa thuận ban đầu.",
        "Bạn cho biết thông tin đã khác với thỏa thuận.",
    ),
    "RECOVERY_TOPIC": (
        "Video nhắc đến việc khôi phục tài khoản.",
        "Việc lấy lại tài khoản được nhắc đến trong video.",
    ),
    "RECOVERY_DEPOSIT": (
        "Theo bạn, họ nhờ bạn đặt cọc trước.",
        "Bạn cho biết họ đã yêu cầu bạn đặt cọc trước.",
    ),
    "INSTALL_REQUEST": (
        "Bạn cho biết họ đã nhờ bạn cài đặt ứng dụng.",
        "Theo bạn, họ đề nghị bạn cài ứng dụng.",
    ),
    "SCREEN_REQUEST": (
        "Bạn cho biết họ yêu cầu bạn chia sẻ màn hình.",
        "Theo bạn, họ đã đề nghị bạn chia sẻ màn hình.",
    ),
    "SUPPORT_INTRO": (
        "Người nói trong video tự nhận là nhân viên hỗ trợ.",
        "Trong video, người nói tự xưng là bên hỗ trợ.",
    ),
}

# One observation and one/two confirmed statements per case. Equal numbers
# of two- and three-statement replies in each wave. No shuffled duplicates.
BATCH = (
    (
        "TRANSFER_REQUEST CHECK_SAME",
        "PAY QR_REMOTE",
        "RECOVERY_TOPIC RECOVERY_DEPOSIT",
        "TRANSFER_REQUEST FORWARDED",
        "PAY CLAIM_FAMILY CHECK_UNREACHABLE",
        "SUPPORT_INTRO INSTALL_REQUEST CHECK_SAME",
        "RECOVERY_TOPIC RECOVERY_DEPOSIT FORWARDED",
        "TRANSFER_REQUEST AGREEMENT_CHANGED CHECK_UNREACHABLE",
    ),
    (
        "PAY AGREEMENT_CHANGED",
        "TRANSFER_REQUEST CHECK_UNREACHABLE",
        "PAY CLAIM_FAMILY",
        "RECOVERY_TOPIC INSTALL_REQUEST",
        "SUPPORT_INTRO SCREEN_REQUEST CHECK_UNREACHABLE",
        "TRANSFER_REQUEST CLAIM_FAMILY CHECK_SAME",
        "PAY QR_REMOTE FORWARDED",
        "RECOVERY_TOPIC RECOVERY_DEPOSIT CHECK_SAME",
    ),
    (
        "TRANSFER_REQUEST AGREEMENT_CHANGED",
        "RECOVERY_TOPIC SCREEN_REQUEST",
        "TRANSFER_REQUEST CLAIM_FAMILY",
        "PAY FORWARDED",
        "SUPPORT_INTRO INSTALL_REQUEST FORWARDED",
        "TRANSFER_REQUEST FORWARDED CHECK_UNREACHABLE",
        "PAY QR_REMOTE CHECK_SAME",
        "SUPPORT_INTRO SCREEN_REQUEST INSTALL_REQUEST",
    ),
)


@dataclass(frozen=True)
class Miss:
    group: str
    turn: int
    facts: tuple[str, ...]
    step = "G4b"

    @property
    def signals(self):
        return frozenset((*self.facts, "MISS", "VERIFY"))

    @property
    def required(self):
        return len(self.facts)

    @property
    def identity(self):
        return digest([self.step, sorted(self.facts)])

    def pack(self, current, denied=()):
        require(current == self.signals, "STALE")
        require(not denied, "DENIED")
        return flex.build(
            [
                {
                    "ref": f"U{i}" if i else "E1",
                    "kind": "CONFIRMED" if i else "OBSERVED",
                    "meaning": m,
                    "required": True,
                }
                for i, m in enumerate(self.facts)
            ]
        )

    def request(self, current, denied):
        clauses = decode(self.pack(current, denied))["clauses"]
        cfg = decode(generation("G4b", {}))["generationConfig"]
        cfg["maxOutputTokens"] = 256
        cfg["responseJsonSchema"]["properties"]["sentences"]["maxItems"] = self.required
        lines = [
            "FLEX_V1. Mỗi mã chép đúng một câu nguyên văn, trích riêng mã đó trong refs. Dùng đủ mọi mã.",
            *(c["ref"] + " " + dump(FORMS[c["meaning"]]).decode() for c in clauses),
        ]
        body = dump(
            {
                "contents": [{"role": "user", "parts": [{"text": "\n".join(lines)}]}],
                "generationConfig": cfg,
            }
        )
        require(len(body) <= 8192, "BAD_SIZE")
        return body

    def evaluate(self, response, current, denied):
        packed = self.pack(current, denied)
        value = candidate(response, self.step)
        sentences = flex.validate(packed, dump(value))
        require(len(sentences) == self.required, "MISSING_CONDITION")
        for text in sentences:
            (meaning,) = flex_language.parse(text)
            require(text in FORMS[meaning], "INVALID_GROUNDING")
        return value, {"digest": digest(value["sentences"])}


def missing():
    cases = [
        Miss(f"m{i}{j}", i, tuple(line.split()))
        for i, seq in enumerate(BATCH, 1)
        for j, line in enumerate(seq, 1)
    ]
    old = {frozenset(pair) for pair in REASONS.values()}
    require(
        len({c.identity for c in cases}) == len(cases) == 24
        and not any(frozenset(c.facts) in old for c in cases),
        "DUPLICATE_INPUT",
    )
    require(
        all(flex_language.parse(s) == [m] for m, forms in FORMS.items() for s in forms),
        "INVALID_GROUNDING",
    )
    return cases
