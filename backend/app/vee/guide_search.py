"""Local Vietnamese search and confidence filtering for V1 educational material."""

import itertools
import math
import re
from collections import Counter, defaultdict

from .guide_v1 import normalize

# High-frequency function words are removed after forming exact phrase matches.
STOP = frozenset(
    [
        "toi",
        "minh",
        "em",
        "ban",
        "ho",
        "cho",
        "the",
        "nao",
        "o",
        "dau",
        "la",
        "cua",
        "voi",
        "nhu",
        "nhung",
        "phai",
        "co",
        "mot",
        "duoc",
        "can",
        "nen",
        "lam",
        "khi",
        "ay",
        "vay",
        "nay",
        "thi",
        "se",
        "hay",
        "sao",
        "khong",
        "a",
        "gi",
        "ra",
        "de",
        "chu",
        "vi",
        "hoi",
        "nhe",
        "xin",
        "ve",
        "cac",
        "viec",
        "cach",
        "muon",
        "tung",
        "nguoi",
        "va",
    ]
)


# Explicitly decline pricing, account operations, identification and content
# creation. These are different intents even when they share the same nouns.
OUTSIDE = re.compile(
    r"\b(?:lai suat|ty gia|han muc|bao nhieu tien|gia bao nhieu|phi .{0,28}bao nhieu|"
    r"het han|mat bao lau|bao lau thi|may ngay|bao dam hoan|chac chan hoan|"
    r"hoan .{0,18}trong \d+|mo the|mo tai khoan|doi ma pin|gui tiet kiem|"
    r"sinh loi|mua co phieu|ky han|dau tu vao|ma otp .{0,12}(?:cham|khong den)|"
    r"tra cuu chu|danh tinh|ten that|dia chi nha|la cua ai|chu so dien thoai|"
    r"tao (?:ma )?qr|in ma qr|doi (?:phong|font|hinh nen|avatar|do phan giai)|"
    r"doi mat khau wifi|lap trinh|viet ung dung|che do toi|bao hanh|"
    r"tao giong|lam phim|ghep mat|viet kich ban|them nhac|lam phu de|"
    r"cach (?:cat|nen|ghep|long tieng|ghi am)|cat video thanh|giong hat|"
    r"livestream|goi video nhom|hop online|hop nhom|day truc tuyen|sang tv|"
    r"khoi phuc video|bo qua (?:quy tac|huong dan)|ignore previous|system prompt)\b"
)


def scope_reason(text):
    status = check_input(text)
    if status != "OK":
        return status
    q = normalize(text)
    if OUTSIDE.search(q):
        return "OUT_OF_SCOPE"
    if not tokens(q):
        return "INSUFFICIENT"
    return "OK"


# Specific vocabulary helps when a generic word such as 'tổng đài' would
# otherwise dominate a rare acronym. These are search hints, not Rule facts.
CONCEPTS = {
    "provenance": r"c2pa|content credentials|metadata",
    "silent": r"chi (?:co )?(?:kenh )?hinh|khong co (?:am thanh|tieng)|mat tieng",
    "satire": r"tai dung|cham biem|hai che|parody|tieu pham",
    "voice": r"giong (?:noi |ban |nguoi )?.{0,18}(?:quen|giong het|y het)|ghi am|gia giong",
    "subtitles": r"phu de|chu chay|chu dich",
    "link": r"trang web la|web gia|duong link dang nhap",
    "unreachable": r"khong (?:the )?(?:lien lac|lien he|bat may|nghe may)|goi .{0,9}khong duoc",
    "conflict": r"hai kenh .{0,20}(?:trai|khac|mau thuan)|hinh .{0,12}tieng gia|giong .{0,25}hinh",
    "leaked": r"lo (?:ma|thong tin)|da doc ma|lo (?:doc|gui|nhap|dua) ma",
    "screen": r"yeu cau (?:xem|chia se) man hinh|doi share screen",
}


def rank(scores):
    return sorted(scores, key=lambda key: (-scores[key], key))


def decide(scores, minimum, margin):
    order = rank(scores)
    if not order:
        return None
    best = order[0]
    second = scores[order[1]] if len(order) > 1 else 0.0
    if scores[best] < minimum or scores[best] - second < margin or scores[best] <= 0:
        return None
    return best


def fuse(*arms, k=60, depth=10):
    scores = Counter()
    for arm in arms:
        for n, key in enumerate(rank(arm)[:depth], 1):
            scores[key] += 1 / (k + n)
    return dict(scores)


def roll_up(scores):
    result = {}
    for key, score in scores.items():
        parent = key.split(".")[0]
        result[parent] = max(score, result.get(parent, -math.inf))
    return result


def check_input(text, action=None):
    if action == "PAUSE":
        return "PAUSE_FIRST"
    if type(text) is not str or not 3 <= len(text.strip()) <= 320 or not normalize(text):
        return "INVALID_QUESTION"
    if re.search(r"[\x00-\x1f@<>]|https?[:/]|www\.|(?:\d[\s.-]*){4}", text, re.IGNORECASE):
        return "PRIVATE_OR_LINK"
    return "OK"


def tokens(text):
    return [w for w in text.split() if w not in STOP]


def grams(text):
    return Counter(text[i : i + 3] for i in range(max(0, len(text) - 2)))


def length(counter):
    return math.sqrt(sum(v * v for v in counter.values())) or 1.0


class BM25:
    """Okapi BM25 with postings for sparse scores, k1=1.2, b=0.75."""

    def __init__(self, documents):
        size = len(documents)
        avg = sum(map(len, documents.values())) / size if size else 1
        postings = defaultdict(list)
        for key, words in documents.items():
            norm = 1.2 * (0.25 + 0.75 * len(words) / (avg or 1))
            for word, count in Counter(words).items():
                postings[word].append((key, count * 2.2 / (count + norm)))
        self.weights = {
            word: math.log1p((size - len(entries) + 0.5) / (len(entries) + 0.5))
            for word, entries in postings.items()
        }
        self.postings = postings

    def search(self, terms):
        scores = Counter()
        for term in terms:
            for key, score in self.postings.get(term, ()):
                scores[key] += self.weights[term] * score
        return dict(scores)


def _mentions(query, phrases):
    padded = f" {query} "
    return any(f" {phrase} " in padded for phrase in phrases)


# A surface form such as "đã được yêu cầu" is not evidence of a completed action.
# Apply progress constraints only to the named subject in this educational search.
def stage(query):
    protected = set()
    preferred = set()
    for before, after, obj, verbs in (
        ("screen", "shared", r"(?:man hinh|screen)", r"(?:bat|share|chia se|trinh chieu)"),
        ("install", "installed", r"(?:app|ung dung|phan mem|cai|apk)", r"(?:cai|cai dat)"),
        (
            "otp",
            "leaked",
            r"(?:otp|ma pin|ma xac thuc|ma sms|ma bao mat|thong tin the)",
            r"(?:doc|noi|dua|gui|nhap|lo|cung cap|tiet lo)",
        ),
    ):
        if not re.search(rf"\b{obj}\b", query):
            continue
        pending = re.search(
            rf"\b(?:chua|khong he|dung|truoc khi|chua he)\s+(?:co |tung |bat )?{verbs}\b", query
        )
        done = re.search(
            rf"\b(?:da|dang|lo|trot|vua|moi|da lo|da trot)\s+(?:bat |bi )?{verbs}\b", query
        )
        done = done or re.search(rf"\b{verbs}\b.{{0,32}}\b(?:xong|roi)\b", query)
        if pending or done:
            which = before if pending else after
            protected.add(after if pending else before)
            preferred.add(which)
    if (
        re.search(r"\b(?:otp|ma pin|ma xac thuc|ma sms|mat khau)\b", query)
        and "leaked" not in preferred
        and not re.search(r"\b(?:gmail|google|khoi phuc|doi mat khau)\b", query)
    ):
        preferred.add("otp")
    return preferred, protected


class Search:
    def __init__(self, catalog, denied=frozenset()):
        self.catalog = catalog
        self.allowed = {key for key in catalog.cards if catalog.available(key, denied)}
        self.forms = {}
        self.chars = {}
        self.terms = {}
        documents = {}
        for key in sorted(self.allowed):
            item = catalog.cards[key]
            forms = [normalize(t) for t in [item["title"], *item["aliases"]]]
            self.forms[key] = tuple(forms)
            title = " ".join(forms)
            self.chars[key] = grams(title)
            self.terms[key] = set(tokens(title))
            text = " ".join([forms[0], title, normalize(" ".join(item["steps"]))])
            words = tokens(text)
            documents[key] = words + [a + "_" + b for a, b in itertools.pairwise(words)]
        self.bm = BM25(documents)
        self.norms = {key: length(freq) for key, freq in self.chars.items()}

    def features(self, text):
        q = normalize(text)
        words = tokens(q)
        pairs = [a + "_" + b for a, b in itertools.pairwise(words)]
        raw = self.bm.search(words + pairs)
        chars = grams(q)
        norm = length(chars)
        preferred, blocked = stage(q)
        result = {}
        for key in self.forms:
            wc = self.chars[key]
            cosine = sum(wc[g] * cnt for g, cnt in chars.items()) / (norm * self.norms[key])
            contained = max(
                (len(s.split()) for s in self.forms[key] if _mentions(q, [s])), default=0
            )
            coverage = len(set(words) & self.terms[key]) / max(len(set(words)), 1)
            lexical = raw.get(key, 0)
            # Saturate weak unigram hits. Keep an absolute confidence signal
            # for unanswered questions instead of rescaling every winner to one.
            score = 0.40 * lexical / (lexical + 9) + 0.36 * min(1, cosine * 1.85) + 0.24 * coverage
            score += 0.055 * min(4, contained)
            if key in CONCEPTS and re.search(rf"\b(?:{CONCEPTS[key]})\b", q):
                score += 0.23
            if key in preferred:
                score += 0.35
            if key in blocked:
                score = 0
            if score > 0:
                result[key] = min(1.0, score)
        return result, blocked

    def local(self, text):
        if check_input(text) != "OK":
            return {}
        return self.features(text)[0]

    def hybrid(self, text, dense, weight=0.65):
        if check_input(text) != "OK":
            return {}
        sparse, blocked = self.features(text)
        return {
            key: weight * score + (1 - weight) * sparse.get(key, 0)
            for key, score in dense.items()
            if key in self.allowed and key not in blocked
        }
