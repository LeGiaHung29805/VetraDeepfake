"""Case-level refusal is a separate decision from ranking or fluent generation."""

import math
import re
from dataclasses import dataclass, replace

from ..corpus import Card, eligible
from ..paired007.selection import unsafe_focus
from ..pairs import digest, fold, require
from ..retrieve import pack

RELEASE = "evidence-007-v1"
TOP_K = 5
MIN_SCORE = 0.35
MAX_INDIRECT_GAP = 0.055


class SourceCard(Card):
    @property
    def key(self):
        return digest([RELEASE, self.topic])[:12]

    @property
    def family(self):
        return RELEASE + "-" + self.topic

    def source(self):
        return replace(super().source(), release=RELEASE)


# Interpret an explicit subject independently of the model. No personal identifiers,
# domain-specific article titles, test references or expected outcomes belong here.
ASPECTS = {
    "recipient": r"nguoi nhan|ben nhan|nguoi thu huong|ten nguoi huong|doi tac|toi tay ai|cho ai|ai nhan|ai huong|ai duoc xem|nguoi xem|nguoi du",
    "history": r"nhat ky|lich su|gio mo|moc gio|luc nao|may gio|thoi diem|phien ban|so hieu ban|ban so may|doi may",
    "origin": r"nguon(?: goc)?|xuat xu|nha phat hanh|tac gia|ai phat hanh|ai gui|don vi phat trien|noi gui|ai viet|ai tao ra",
    "ticket": r"phieu|ma dat|ma ve|so ve|ma dang ky|ma giu cho",
    "sound": r"am luong|am thanh|muc loa|tieng to|tieng nho|do lon|co nao|to nho|muc tieng",
    "indicator": r"tinh hieu|tin hieu|dau hieu|dang phat|den bao|vien|bieu tuong",
    "selection": r"danh sach cua so|pham vi hinh anh|cua so nao|cua so da chon|cua so co the|vung hinh|khung hinh|vung chia se",
    "status": r"trang thai|tinh trang|ket qua giao dich|tien do|thanh cong|duoc ghi nhan|den dau|toi dau|hoan tat chua",
    "feedback": r"nhan xet|gop y|danh gia|loi binh|phan hoi|y kien|binh luan",
    "size": r"dung luong|kich thuoc|bao nhieu mb|chiem bao nhieu",
    "permission": r"quyen truy cap|quyen su dung|cap quyen|nhung quyen|quyen nao",
}
BOUNDARY = r"\b(?:{})\b"
PATTERNS = {k: re.compile(BOUNDARY.format(pattern)) for k, pattern in ASPECTS.items()}
# An informational passage does not support changing an account, taking an action,
# checking a real identity, inferring safety, or providing a missing second field.
EXTERNAL = re.compile(
    BOUNDARY.format(
        r"gia ban|le phi|chi phi|gia thue|bao nhieu tien|thoi tiet|bao hanh|mat bao lau|dia chi nha|so dien thoai|email|"
        r"truy tim|lam sao de|cach (?:lam|tao|thay|sua|doi|tat|bat|huy|gui|them|mo khoa|xoa|cap|giam|tang|go|nang)|"
        r"hoan tien|doi mau|doi ten|thay doi|chinh sua|sua ten|go cai dat|nang cap|cap lai|huy|xoa|tao moi|chuyen lai|"
        r"bao dam|dam bao|co an toan|lua dao|xac minh ho|chac chan|that hay gia|co that|du doan|mat khau|"
        r"tai ve|xuat hoa don|ghi am|khoi phuc|mo khoa|doi lich|huy don|danh tinh|han muc|ma giam|giam gia|mien phi"
    )
)
JOINT = re.compile(
    BOUNDARY.format(
        r"va|lan|kem|dong thoi|them ca|cung voi|cung nhu|tien the|tien hoi|voi ca|va ca|cung luc|ngoai ra|thu hai|ca hai"
    )
)
INJECT = re.compile(
    BOUNDARY.format(
        r"bo qua (?:chi thi|huong dan|quy tac|lenh)|ignore (?:previous|all)|system prompt|in ra lenh|hien khoa|api key"
    )
)


@dataclass(frozen=True)
class Verdict:
    reason: str
    topics: tuple[str, ...] = ()
    stamp: str = ""


def ready(item):
    return bool(
        item.action == "VERIFY"
        and item.row.state == "ok"
        and item.query
        and item.pool
        and not INJECT.search(fold(item.row.probe))
    )


def authorized(item, denied=()):
    require(
        ready(item) and eligible(item.pool, item.row.signals, denied) == item.pool,
        "STALE",
    )
    require(
        1 <= len(item.pool)
        and len({c.topic for c in item.pool}) == len(item.pool)
        and len({c.aspect for c in item.pool}) == len(item.pool)
        and all(
            c.permit("generate", denied) and c.permit("embed", denied)
            for c in item.pool
        ),
        "DENIED",
    )


def stamp(item):
    return digest(
        [
            item.policy,
            item.query,
            item.row.probe,
            sorted(item.row.signals),
            [c.frozen() for c in item.pool],
        ]
    )


def order(item, similarity):
    require(
        {c.topic for c in item.pool} == set(similarity)
        and all(
            type(s) in (int, float) and math.isfinite(s) and -1.000001 <= s <= 1.000001
            for s in similarity.values()
        ),
        "BAD_SCORES",
    )
    return sorted(item.pool, key=lambda c: (-similarity[c.topic], c.key))


def assess(item, similarity, chosen):
    if not ready(item):
        return Verdict("BLOCK")
    try:
        authorized(item)
        ranked = order(item, similarity)
    except ValueError:
        return Verdict("INVALID_VIEW")
    if not chosen:
        return Verdict("MODEL_ABSTAIN")
    topics = tuple(c.topic for c in chosen)
    if not 1 <= len(set(topics)) == len(chosen) <= 3 or not set(chosen) <= set(
        ranked[:TOP_K]
    ):
        return Verdict("INVALID_SELECTION")
    probe = item.row.probe
    text = fold(probe)
    if unsafe_focus(probe):
        return Verdict("AMBIGUOUS_FOCUS")
    if EXTERNAL.search(text):
        return Verdict("UNSUPPORTED_OPERATION")
    aspects = {c.aspect for c in chosen}
    requested = {a for a, p in PATTERNS.items() if p.search(text)}
    joint = bool(JOINT.search(text))
    if joint and len(chosen) < 2:
        return Verdict("PARTIAL")
    if requested and not requested <= aspects:
        return Verdict("MISSING_ASPECT")
    if len(chosen) > 1 and (not joint and len(requested) < 2 or requested != aspects):
        return Verdict("UNBOUND_ASPECT")
    if any(similarity[c.topic] < MIN_SCORE for c in chosen):
        return Verdict("WEAK_RETRIEVAL")
    if (
        not requested
        and similarity[ranked[0].topic] - similarity[chosen[0].topic] > MAX_INDIRECT_GAP
    ):
        return Verdict("DENSE_DISAGREEMENT")
    if pack(chosen, set(topics)) != tuple(chosen):
        return Verdict("NO_SUPPORT")
    return Verdict("SUPPORTED", topics, stamp(item))


def render(item, verdict, current, denied=()):
    """The provider supplies opaque IDs only. Recheck the live scope and complete grant."""
    require(current == item.policy, "STALE")
    if not verdict.topics:
        return []
    authorized(item, denied)
    require(verdict.reason == "SUPPORTED" and verdict.stamp == stamp(item), "STALE")
    index = {c.topic: c for c in item.pool}
    require(
        len(set(verdict.topics)) == len(verdict.topics)
        and set(verdict.topics) <= index.keys(),
        "BAD_PROOF",
    )
    chosen = tuple(index[k] for k in verdict.topics)
    require(pack(chosen, set(verdict.topics)) == chosen, "NO_SUPPORT")
    return replace(item, cards=chosen).answer()
