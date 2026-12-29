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
    "recipient": r"nguoi nhan|ben nhan|nguoi thu huong|ten nguoi huong|doi tac|toi tay ai|cho ai|ai nhan|ai huong|ai duoc xem|nguoi xem|nguoi du|ai xem|ten nguoi huong loi",
    "history": r"nhat ky|lich su|gio mo|moc gio|luc nao|may gio|thoi diem|phien ban|so hieu ban|ban so may|doi may|ma phien ban|ban phat hanh so",
    "origin": r"nguon(?: goc)?|xuat xu|nha phat hanh|tac gia|ai phat hanh|ai gui|don vi phat trien|noi gui|ai viet|ai tao ra|don vi phat hanh|ben phat hanh|ai moi|don vi gui|ben gui",
    "ticket": r"phieu|ma dat|ma ve|so ve|ma dang ky|ma giu cho|ma phieu|ma xac nhan dat",
    "sound": r"am luong|am thanh|muc loa|tieng to|tieng nho|do lon|to nho|muc tieng|tieng lon nho|muc am|do to|to co nao",
    "indicator": r"tin hieu|den hieu|dau hieu|dang phat|den bao|vien|bieu tuong",
    "selection": r"danh sach cua so|pham vi hinh anh|cua so nao|cua so da chon|cua so co the|vung hinh|khung hinh|vung chia se",
    "status": r"trang thai|tinh trang|ket qua giao dich|tien do|thanh cong|duoc ghi nhan|den dau|toi dau|hoan tat chua",
    "feedback": r"nhan xet|gop y|danh gia|loi binh|phan hoi|y kien|binh luan",
    "size": r"dung luong|kich thuoc|bao nhieu mb|chiem bao nhieu|ton bao nhieu bo nho|cho trong can",
    "permission": r"quyen truy cap|quyen su dung|cap quyen|nhung quyen|quyen nao|danh sach quyen|quyen da cap|quyen can|quyen ma",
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
        r"tai ve|xuat hoa don|ghi am|khoi phuc|mo khoa|doi lich|huy don|danh tinh|han muc|ma giam|giam gia|mien phi|"
        r"chinh (?:lai|truc tiep|nho|to|ve)|tat (?:di|am|tieng|loa|quyen)|rut quyen|tu choi quyen|"
        r"thu hoi|go bo|ha cap|cap nhat|chuyen sang|thanh toan ho|gui ho|xac nhan ho|"
        r"phai lam gi|lam the nao de (?:huy|sua|doi|bat|tat|them|xoa|gui|go|thay)|"
        r"chung minh|kiem chung|danh cap|gia mao|bao mat tuyet doi|ket luan|kiem tra giup xem"
    )
)
JOINT = re.compile(
    BOUNDARY.format(
        r"va|kem|dong thoi|them ca|cung voi|cung nhu|tien the|tien hoi|voi ca|va ca|cung luc|ngoai ra|thu hai|ca hai"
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


def stamp(item, topics):
    return digest(
        [
            item.policy,
            tuple(topics),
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


def requested_aspects(probe):
    # Keep clause boundaries before folding Vietnamese accents.
    spans = [fold(part) for part in re.split(r"[,;:?!.…\n]+", probe)]
    return {a for a, p in PATTERNS.items() if any(p.search(span) for span in spans)}


def shortlist(item, ranked):
    """Reserve explicit subjects, then fill remaining slots in original dense order."""
    authorized(item)
    require(len(ranked) == len(item.pool) and set(ranked) == set(item.pool), "BAD_POOL")
    requested = requested_aspects(item.row.probe)
    return tuple(sorted(ranked, key=lambda c: c.aspect not in requested)[:TOP_K])


def ambiguous(probe):
    # Disambiguate Vietnamese words whose folded forms also mean "don't".
    # Preserve actual negation, alternatives and corrections.
    text = re.sub(
        r"\b(dung lượng|dung luong|nội dung|sử dụng|đúng|chủ|chú|chữ)\b",
        " ",
        probe.casefold(),
    )
    text = re.sub(
        r"\b(?:được không|duoc khong)(?:\s+(?:ạ|a|vậy))?\s*[?!.]*$", " ", text
    )
    return unsafe_focus(text)


def minimum_parts(probe):
    text = re.sub(r"\b(lần|kém)\b", " ", probe.casefold())
    line = fold(text)
    # A final "với (ạ)" is a polite request, not a second requested field.
    linked = re.search(r"\bvoi (?!a$|nhe$|minh$|em$|toi$|ban$)\w+ \w+", line)
    # Require another passage for each additional independent conjunction,
    # even when a third subject has no keyword in this small ontology.
    joins = len(
        re.findall(r"\b(?:va|kem|lan|cung voi|cung nhu|dong thoi|ngoai ra)\b", line)
    )
    return max(1 + joins, 2 if linked or JOINT.search(line) else 1)


# An otherwise similar subject at another stage does not grant access.
FINISHED = re.compile(
    BOUNDARY.format(
        r"(?:da|vua) (?:chuyen tien|thanh toan|tra tien|cai xong|chia se xong|chieu xong)|"
        r"(?:sau khi|sau luc) (?:tra tien|thanh toan|cai|chieu|phat|chia se)|"
        r"(?:cai|tra tien|thanh toan|phat|chieu|chia se) xong|bien lai da tra"
    )
)
BEFORE = re.compile(
    BOUNDARY.format(
        r"(?:chua|truoc khi|truoc luc) (?:cai dat|cai|tra tien|thanh toan|chia se|phat|chieu)|"
        r"chua bat dau"
    )
)


def conflicts(stage, text):
    return bool(
        (stage in {"before", "preparing"} and FINISHED.search(text))
        or (stage == "done" and BEFORE.search(text))
    )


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
        shortlist(item, ranked)
    ):
        return Verdict("INVALID_SELECTION")
    probe = item.row.probe
    text = fold(probe)
    if ambiguous(probe):
        return Verdict("AMBIGUOUS_FOCUS")
    if conflicts(item.row.stage, text):
        return Verdict("WRONG_STAGE")
    if EXTERNAL.search(text):
        return Verdict("UNSUPPORTED_OPERATION")
    aspects = {c.aspect for c in chosen}
    requested = requested_aspects(probe)
    required = minimum_parts(probe)
    if len(chosen) < required:
        return Verdict("PARTIAL")
    if requested and not requested <= aspects:
        return Verdict("MISSING_ASPECT")
    if len(chosen) > 1 and requested != aspects:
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
    return Verdict("SUPPORTED", topics, stamp(item, topics))


def render(item, verdict, current, denied=()):
    """The provider supplies opaque IDs only. Recheck the live scope and complete grant."""
    require(current == item.policy, "STALE")
    if not verdict.topics:
        return []
    authorized(item, denied)
    require(
        verdict.reason == "SUPPORTED" and verdict.stamp == stamp(item, verdict.topics),
        "STALE",
    )
    index = {c.topic: c for c in item.pool}
    require(
        len(set(verdict.topics)) == len(verdict.topics)
        and set(verdict.topics) <= index.keys(),
        "BAD_PROOF",
    )
    chosen = tuple(index[k] for k in verdict.topics)
    require(pack(chosen, set(verdict.topics)) == chosen, "NO_SUPPORT")
    return replace(item, cards=chosen).answer()
