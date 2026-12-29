"""Stage-sensitive screen terms shared by candidate reservation and post-checks."""

import re

from ..pairs import fold

AUDIENCE = re.compile(
    r"\b(?:(?:danh sách|những|các|danh sach|nhung|cac) )?"
    r"(?:người|nguoi|bạn|ban|ai|khách|khach) "
    r"(?P<phase>đã|vừa|sẽ|sắp|dự kiến|da|vua|se|sap|du kien) "
    r"(?:xem|coi|theo dõi|theo doi|tham dự|tham du|tham gia)"
    r"(?! (?:tin|lời mời|loi moi|thông báo|thong bao)\b)\b"
)


def past(phase):
    return fold(phase) in {"da", "vua"}


def actor(text):
    return AUDIENCE.sub(
        lambda m: "người tham dự" if past(m["phase"]) else "người sẽ xem", text
    )


# Canonicalize clock nouns only. A bare stop request must survive intact.
END_TIME = re.compile(
    r"\b(?:lúc|giờ|mốc|thời điểm) (?:(?:buổi|lượt|phiên) (?:chia sẻ|chiếu|phát) )?"
    r"(?:kết thúc|(?:ngừng|dừng) (?:chiếu|chia sẻ|phát))\b"
)


def canonical(probe):
    return END_TIME.sub("giờ kết thúc", actor(probe))
