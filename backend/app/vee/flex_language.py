"""Finite Vietnamese grammar for FLEX_V1. Parse complete assertions, never keywords."""

import re
from types import MappingProxyType

# Canonical local adapter output. Order, aliases, and the combination of clauses
# come from the validated input. There are no case IDs or expected verdicts.
PHRASES = MappingProxyType(
    {
        "PAY": "Trong video có lời đề nghị thanh toán",
        "TRANSFER_REQUEST": "Trong video có lời đề nghị chuyển tiền",
        "SUPPORT_INTRO": "Trong video, người nói tự nhận là bên hỗ trợ",
        "RECOVERY_TOPIC": "Video đề cập đến việc lấy lại tài khoản",
        "CHECK_SAME": "Bạn cho biết mình mới hỏi lại chính tài khoản đã gửi yêu cầu",
        "CHECK_UNREACHABLE": "Bạn cho biết mình chưa liên hệ được",
        "CHECK_CONFIRMED": "Bạn cho biết đã liên hệ qua kênh quen thuộc và nhận được xác nhận",
        "AGREEMENT_CHANGED": "Bạn cho biết thông tin đã thay đổi so với thỏa thuận ban đầu",
        "QR_REMOTE": "Theo bạn, mã QR được dùng để trả tiền từ xa",
        "CLAIM_FAMILY": "Bạn cho biết người nhờ tự giới thiệu là người thân",
        "FORWARDED": "Theo bạn, yêu cầu này được chuyển tiếp qua tin nhắn riêng",
        "INSTALL_REQUEST": "Bạn cho biết họ đề nghị bạn cài ứng dụng",
        "SCREEN_REQUEST": "Bạn cho biết họ đề nghị bạn chia sẻ màn hình",
        "RECOVERY_DEPOSIT": "Bạn cho biết họ yêu cầu đặt cọc trước",
    }
)

OBSERVED = frozenset({"PAY", "TRANSFER_REQUEST", "SUPPORT_INTRO", "RECOVERY_TOPIC"})
ACTIONS = frozenset(
    {"PAY", "TRANSFER_REQUEST", "INSTALL_REQUEST", "SCREEN_REQUEST", "RECOVERY_DEPOSIT"}
)

# Atom order encodes speaker, modality, polarity, progress and object. Every
# alternation is restricted to the reviewed sense in this particular context.
_PAYMENT = (
    r"(?:(?:trong )?video có (?:lời )?(?:đề nghị|yêu cầu|nhờ)|video (?:có nhắc|đề cập) đến yêu cầu)"
)
_USER = r"(?:bạn cho biết|theo bạn,) "
_REQUEST = _USER + r"họ (?:đã )?(?:đề nghị|yêu cầu|nhờ) (?:bạn )?"
_PATTERNS = {
    "PAY": _PAYMENT + r" (?:thanh toán|trả tiền)(?: này)?",
    "TRANSFER_REQUEST": _PAYMENT + r" chuyển tiền(?: này)?",
    "SUPPORT_INTRO": (
        r"(?:trong video, người nói|người nói trong video) tự (?:giới thiệu|nhận|xưng) "
        r"(?:là (?:bên|nhân viên) hỗ trợ|làm hỗ trợ)"
    ),
    "RECOVERY_TOPIC": (
        r"(?:video (?:đề cập|nhắc) đến việc (?:lấy lại|khôi phục) tài khoản"
        r"|việc (?:lấy lại|khôi phục) tài khoản được nhắc (?:đến )?trong video)"
    ),
    "CHECK_SAME": _USER + r"(?:mình |bạn )?(?:mới|chỉ) hỏi lại chính tài khoản (?:đã )?gửi yêu cầu",
    "CHECK_UNREACHABLE": _USER + r"(?:mình |bạn )?(?:chưa|không) liên hệ được",
    "CHECK_CONFIRMED": _USER
    + r"(?:mình |bạn )?đã liên hệ qua kênh quen thuộc và nhận được xác nhận",
    "AGREEMENT_CHANGED": _USER
    + (r"thông tin(?: khoản này)? đã (?:thay đổi so|khác) với thỏa thuận(?: ban đầu)?"),
    "QR_REMOTE": _USER + r"mã qr (?:được )?dùng để (?:trả tiền|thanh toán) từ xa",
    "CLAIM_FAMILY": _USER + r"người nhờ tự (?:giới thiệu|nhận|xưng) là người thân",
    "FORWARDED": _USER + r"yêu cầu(?: này)? được chuyển tiếp (?:qua|trong) tin(?: nhắn)? riêng",
    "INSTALL_REQUEST": _REQUEST + r"cài(?: đặt)? ứng dụng",
    "SCREEN_REQUEST": _REQUEST + r"chia sẻ màn hình",
    "RECOVERY_DEPOSIT": _REQUEST + r"đặt cọc trước",
}
GRAMMAR = MappingProxyType({key: re.compile(pattern) for key, pattern in _PATTERNS.items()})
# A conjunction inside a single assertion (e.g. CHECK_CONFIRMED) stays inside.
_JOIN = re.compile(r",? (?:và|còn) (?=video |trong video|người nói|việc |theo bạn,|bạn cho biết)")


def parse(text: str) -> list[str]:
    """Accept one unambiguous reading of every clause, or reject the sentence."""
    normalized = re.sub(" +", " ", text.removesuffix(".").lower())
    parts = _JOIN.split(normalized)
    if len(parts) > 3:
        raise ValueError("INVALID_GROUNDING")
    meanings = []
    for part in parts:
        matched = [key for key, pattern in GRAMMAR.items() if pattern.fullmatch(part)]
        if len(matched) != 1:
            raise ValueError("INVALID_GROUNDING")
        meanings.append(matched[0])
    return meanings
