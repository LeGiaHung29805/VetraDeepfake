"""Offline retrieval evaluation on a new Vietnamese educational exercise.

DEV_ONLY. The prose, questions and complete relevance sets below were authored
for this exercise by an AI assistant. They have no independent human review.
They are neither TEST_R8 text nor evidence of permission to send that release.
Only the local selector uses existing policy codes. No credential or API access.
"""

import hashlib
import math
import re
import unicodedata
from collections import Counter
from dataclasses import replace
from time import perf_counter_ns

# Original exercise materials. No metadata, source extracts, ids, query strings
# or labels are concatenated into an embedding input.
_DOCUMENTS = {
    "K01": "Nhận biết phần sáng tạo bằng máy\n"
    "Xem mục hậu trường để biết nhóm làm phim đã dùng AI ở công đoạn nào. "
    "Ghi riêng lời công bố của tác giả và nhận xét của người xem.",
    "K03": "Hối đóng tiền khi đang gọi\n"
    "Hãy ngắt cuộc gọi nếu bên kia buộc bạn trả tiền ngay. "
    "Liên lạc riêng với người phụ trách trước khi quyết định nộp.",
    "K06": "Giữ kín thông tin mở khóa\n"
    "Không đọc mật khẩu hay mã OTP cho người đang hướng dẫn qua điện thoại. "
    "Tự mở trang đăng nhập quen thuộc khi cần vào tài khoản.",
    "K07": "Trước khi tải phần mềm học tập\n"
    "Tìm tên chương trình trong danh sách công cụ của trường. "
    "Kiểm tra nhà phát hành trước khi cài từ một lời mời.",
    "K10": "Phiếu thu khác với thông báo ban đầu\n"
    "Đặt hai thông báo thu tiền cạnh nhau và đánh dấu chỗ thay đổi. "
    "Hỏi phòng phụ trách xác nhận bằng văn bản trước khi trả.",
    "K12": "Tệp phim thiếu hẳn âm thanh\n"
    "Kiểm tra xem trình phát có liệt kê rãnh âm thanh nào không. "
    "Nếu tệp chỉ có hình, hãy xin lại bản xuất có tiếng.",
    "K14": "Xử lý giao dịch vừa hoàn tất\n"
    "Lưu biên lai và giờ chuyển khoản. "
    "Nếu nghi có nhầm lẫn, liên hệ ngay với ngân hàng qua kênh chính thức.",
    "K15": "Thông tin truy cập đã lọt ra ngoài\n"
    "Nếu đã tiết lộ mã đăng nhập, dùng thiết bị tin cậy để đổi mật khẩu. "
    "Đăng xuất các phiên lạ và báo cho bộ phận quản lý tài khoản.",
    "K18": "Quét mã ở quầy bán hàng\n"
    "Sau khi quét QR, đọc tên đơn vị nhận trên ứng dụng thanh toán. "
    "Nhờ thu ngân đối chiếu trước khi bạn bấm trả tiền.",
    "K21": "Mất tiền rồi lại được mời đóng phí\n"
    "Hãy cảnh giác khi có người hứa thu hồi tiền thất thoát nếu bạn nộp thêm phí. "
    "Lưu lại lời mời và hỏi đơn vị đã tiếp nhận vụ việc.",
    "K25": "Hình bị vỡ sau nhiều lần gửi\n"
    "Các ô vuông ở vùng chuyển động có thể xuất hiện khi video bị nén. "
    "Xin bản quay đầu tiên để so cùng một khung hình.",
    "K26": "Khuôn mặt khó quan sát\n"
    "Tìm đoạn người nói quay về phía máy và không bị che. "
    "Nếu gương mặt quá nhỏ, hãy ghi rõ giới hạn khi nhận xét.",
    "K27": "Tiếng nói bị lẫn tạp âm\n"
    "Nghe lại bằng tai nghe ở mức âm lượng vừa phải. "
    "Ghi dấu những đoạn bị rè và xin bản thu rõ lời hơn.",
    "K29": "Xác định ai thực sự phát biểu\n"
    "Tìm bản ghi của buổi nói chuyện được nhắc đến trong bài đăng. "
    "Đối chiếu tên diễn giả với người trong đoạn ghi hình.",
    "K30": "Lập dòng thời gian cho video\n"
    "Ghi riêng ngày quay và ngày bài viết xuất hiện trên mạng. "
    "Dùng lịch của ban tổ chức để kiểm tra thời điểm diễn ra sự kiện.",
    "K35": "Trước khi trình chiếu từ máy cá nhân\n"
    "Khoan bật chia sẻ màn hình nếu chưa rõ ai sẽ theo dõi. "
    "Hỏi người chủ trì xem có thể gửi riêng một trang tài liệu hay không.",
    "K39": "Màn hình đang phát cho người khác xem\n"
    "Tắt chế độ chia sẻ đang chạy và kiểm tra biểu tượng phát trên thanh công cụ. "
    "Rà lại những cửa sổ đã xuất hiện trong buổi hỗ trợ.",
    "K40": "Rà lại ứng dụng vừa cài\n"
    "Xem danh sách quyền mà chương trình mới đã nhận. "
    "Nhờ bộ phận kỹ thuật kiểm tra nếu bạn không nhận ra nhà phát triển.",
}

# Each tuple is (gold document ids, trusted direct facts, context flags, queries).
# Gold is an explicit annotation. An empty gold set means none of these documents
# answers that question. Never infer a label from a selector or embedding result.
_CASES = (
    (
        "K01",
        "DISCLOSE",
        "AI_DECLARED",
        (
            "Ê kíp nói dùng trí tuệ nhân tạo khi dựng phim, làm sao biết họ dùng ở phần nào?",
            "Cuối bài dự thi ghi có AI tham gia. Em nên tìm thông tin gì để chú thích cho lớp?",
        ),
    ),
    (
        "K03",
        "PAY PRESS",
        "",
        (
            "Họ đang giục tôi nộp học phí ngay trong cuộc gọi, tôi chưa trả thì làm sao?",
            "Người bán vé bảo chỉ giữ chỗ thêm vài giây và ép mình chuyển khoản liền.",
        ),
    ),
    (
        "K06",
        "AUTH",
        "",
        (
            "Bạn cùng nhóm muốn mình đọc dãy số dùng một lần vừa gửi về máy. Có nên nói không?",
            "Người hướng dẫn đòi mật khẩu cổng sinh viên để làm hộ, tôi chưa đưa.",
        ),
    ),
    (
        "K07",
        "INSTALL_REQUEST",
        "",
        (
            "Trợ giảng gửi đường tải một công cụ lạ, mình cần kiểm gì trước khi cài?",
            "Phần mềm làm bài thi còn chưa có trên máy. Làm sao chọn đúng nơi tải?",
        ),
    ),
    (
        "K10",
        "PAY",
        "AGREEMENT_CHANGED",
        (
            "Lúc đăng ký thì báo một mức, hôm nay lớp yêu cầu đóng nhiều hơn. Tôi phải kiểm gì?",
            "Ban tổ chức vừa sửa thông tin nhận tiền so với giấy mời đầu tiên.",
        ),
    ),
    (
        "K12",
        "",
        "NO_AUDIO",
        (
            "Bản xuất của em chỉ có luồng hình, không hề có đường tiếng. Em cần xin lại gì?",
            "Máy báo video có không rãnh âm thanh. Sao phim câm hoàn toàn?",
        ),
    ),
    (
        "K14",
        "PAY",
        "MONEY_SENT",
        (
            "Mình vừa bấm gửi tiền mua sách rồi mới thấy số tài khoản có vẻ sai.",
            "Ví báo thanh toán thành công nhưng cửa hàng bảo chưa nhận, tôi nên giữ thông tin nào?",
        ),
    ),
    (
        "K15",
        "AUTH",
        "SECRET_SHARED",
        (
            "Lỡ đọc OTP cho người gọi mất rồi, bây giờ phải làm sao với tài khoản?",
            "Tôi gửi mật khẩu hộp thư cho bạn qua chat rồi. Tôi cần bảo vệ hộp thư thế nào?",
        ),
    ),
    (
        "K18",
        "PAY",
        "STORE_QR",
        (
            "Ở căng tin có miếng dán QR để trả tiền cơm, trước khi xác nhận cần nhìn gì?",
            "Đứng cạnh thu ngân, tôi quét mã để mua đồ mà chưa biết tiền sẽ tới ai.",
        ),
    ),
    (
        "K21",
        "PAY",
        "REFUND_FEE",
        (
            "Có dịch vụ hứa lấy lại khoản tiền bị lừa nếu tôi trả công trước, có nên nộp?",
            "Tôi bị mất tiền đặt phòng, một người bảo phải đóng thêm lệ phí họ mới đòi hộ.",
        ),
    ),
    (
        "K25",
        "",
        "COMPRESSION_LIMIT",
        (
            "Qua mấy lượt gửi chat, chỗ chuyển động trong phim bị chia thành ô. Muốn so thì tìm bản nào?",
            "Video sau khi giảm dung lượng nhìn nhòe thành từng khối. Có thể do đâu?",
        ),
    ),
    (
        "K26",
        "",
        "FACE_INSUFFICIENT",
        (
            "Diễn giả đứng quá xa nên mặt bé tí. Chọn khung hình thế nào để xem kỹ?",
            "Suốt buổi, micro che gần hết mặt khách mời. Tôi nên ghi nhận hạn chế gì?",
        ),
    ),
    (
        "K27",
        "",
        "AUDIO_UNREADABLE",
        (
            "Thu được cả giọng và tiếng quạt nhưng ù quá chẳng nghe rõ câu nào.",
            "Bài ghi có tiếng người, cứ đến đoạn trả lời là rè. Em nên xử lý ra sao?",
        ),
    ),
    (
        "K29",
        "",
        "ATTRIBUTION_GAP",
        (
            "Một trang gán lời trong clip cho hiệu trưởng. Làm sao biết đúng người nói?",
            "Chú thích đề tên khách mời khác với tôi nhớ. Tôi muốn kiểm tra danh tính diễn giả.",
        ),
    ),
    (
        "K30",
        "",
        "DATE_CONTEXT_GAP",
        (
            "Bài mới lên sáng nay nhưng có người nói lễ hội từ năm ngoái, kiểm tra mốc nào?",
            "Cần phân biệt hôm quay hội thao với ngày đoạn phim được đưa lên mạng.",
        ),
    ),
    (
        "K35",
        "SCREEN_REQUEST",
        "",
        (
            "Bên hỗ trợ muốn xem màn hình máy mình. Tôi chưa bật, có cách nào chỉ đưa phần cần xem?",
            "Người lạ mời tôi trình chiếu cả desktop nhưng tôi chưa đồng ý.",
        ),
    ),
    (
        "K39",
        "SCREEN_REQUEST",
        "SCREEN_SHARED",
        (
            "Tôi đã cho người gọi xem toàn bộ desktop, làm cách nào biết đã ngắt hẳn?",
            "Mọi người trong phòng họp đang nhìn thấy cả màn hình máy tôi. Tôi muốn dừng lại.",
        ),
    ),
    (
        "K40",
        "INSTALL_REQUEST",
        "APP_INSTALLED",
        (
            "Tôi cài xong công cụ điểm danh do người khác gửi, giờ mới băn khoăn nó đọc được gì.",
            "Ứng dụng họ nhờ thêm vào điện thoại đã nằm trên máy. Tôi nên kiểm tra gì tiếp?",
        ),
    ),
    (
        "K25 K26",
        "",
        "COMPRESSION_LIMIT FACE_INSUFFICIENT",
        (
            "Clip bị nén vỡ hạt, người nói lại đứng xa đến mức không thấy mặt. Cần xem lại những gì?",
            "Mặt người dẫn bị khuất và bản video gửi lại còn bị vỡ thành ô nhỏ.",
        ),
    ),
    (
        "",
        "",
        "",
        (
            "Cách đổi phông chữ cho phụ đề tiếng Việt trên máy chiếu?",
            "Mình tìm lịch mở cửa của thư viện ở đâu?",
            "Em muốn đăng ký mượn chân máy quay cho câu lạc bộ.",
            "Tôi cần tạo mã QR dẫn tới sơ đồ lớp, không thu tiền.",
            "Có cách nào tăng thời gian sáng màn hình khi đọc sách?",
            "Tôi muốn ghép nhạc nền vào bài thuyết trình.",
        ),
    ),
)


def corpus(*, selector_times=None):
    """Return fresh public prose plus local-only labels, never a provider payload."""
    from backend.app.vee.bundle import load_bundle
    from backend.app.vee.engine import Scope, decide
    from backend.app.vee.sample_catalog import CURRENT, load_sample_kb

    docs = dict(_DOCUMENTS)
    bundle = load_bundle()
    local = load_sample_kb(CURRENT)
    # Match candidate ids for all arms. TEST_R8 content stays on the local side.
    local = replace(local, cards=tuple(c for c in local.cards if c["id"] in docs))
    if {c["id"] for c in local.cards} != docs.keys():
        raise ValueError("Selector mapping changed")
    queries = []
    for gold, facts, flags, texts in _CASES:
        scope = Scope(
            "ACT_A", direct=frozenset(facts.split()), flags=frozenset(flags.split())
        )
        decision = decide(bundle, scope)
        for text in texts:
            qid = "q_" + hashlib.sha256(text.encode()).hexdigest()[:12]
            start = perf_counter_ns()
            ids = [row["id"] for row in local.select(scope, decision.action)]
            if selector_times is not None:
                selector_times[qid] = (perf_counter_ns() - start) / 1e6
            queries.append(
                {
                    "id": qid,
                    "text": text,
                    "relevant": gold.split(),
                    "baseline": ids.copy(),
                    "eligible": ids.copy(),
                    "guidance": decision.text,
                    "rule": decision.rule,
                    "action": decision.action,
                }
            )
    if len({q["id"] for q in queries}) != len(queries):
        raise ValueError("Duplicate question")
    if {d for q in queries for d in q["relevant"]} != docs.keys():
        raise ValueError("Incomplete or unknown relevance labels")
    return docs, sorted(queries, key=lambda q: q["id"])


def _terms(text):
    """NFC, case folded, punctuation split, no stop-word or diacritic removal."""
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold())


def _rank(scores):
    return sorted(scores, key=lambda key: (-scores[key], key))


def _index(docs, k1=1.2, b=0.75):
    frequencies = {key: Counter(_terms(text)) for key, text in docs.items()}
    lengths = {key: sum(counts.values()) for key, counts in frequencies.items()}
    if not lengths or min(lengths.values()) == 0:
        raise ValueError("Empty corpus or document")
    avg = sum(lengths.values()) / len(docs)
    df = Counter(term for counts in frequencies.values() for term in counts)
    idf = {
        term: math.log1p((len(docs) - count + 0.5) / (count + 0.5))
        for term, count in df.items()
    }

    def search(query):
        terms = _terms(query)
        scores = {}
        for key, counts in frequencies.items():
            normalizer = k1 * (1 - b + b * lengths[key] / avg)
            score = math.fsum(
                idf[term] * tf * (k1 + 1) / (tf + normalizer)
                for term in terms
                if (tf := counts[term])
            )
            if score > 0:
                scores[key] = score
        return _rank(scores)

    return search


def _unit(vector):
    if not vector or any(
        type(v) not in (int, float) or not math.isfinite(v) for v in vector
    ):
        raise ValueError("Invalid embedding")
    length = math.hypot(*vector)
    if not math.isfinite(length) or length == 0:
        raise ValueError("Invalid embedding norm")
    return [v / length for v in vector]


def _rrf(left, right, k=60, depth=10):
    scores = Counter()
    for ranking in (left, right):
        for rank, key in enumerate(ranking[:depth], start=1):
            scores[key] += 1 / (k + rank)
    return _rank(scores)


def _ratio(n, d):
    return n / d if d else None


def _metrics(records):
    # Ranking quality on answerable questions only. The separate binary task is
    # answerability (any candidate vs none), not relevance of the first result.
    positives = [(gold, order) for gold, order in records if gold]
    n = len(positives)
    negatives = len(records) - n
    tp = sum(bool(order) for _, order in positives)
    fp = sum(bool(order) for gold, order in records if not gold)
    fn, tn = n - tp, negatives - fp
    out = {
        "queries": len(records),
        "answerable": n,
        "unanswerable": negatives,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "no_answer_accuracy": _ratio(tn, negatives),
        "false_answer_rate": _ratio(fp, negatives),
        "precision": _ratio(tp, tp + fp),
        "recall": _ratio(tp, n),
        "f1": _ratio(2 * tp, 2 * tp + fp + fn),
    }
    for k in (1, 3, 5):
        counts = [len(gold.intersection(order[:k])) for gold, order in positives]
        out[f"hit_at_{k}"] = _ratio(sum(count > 0 for count in counts), n)
        out[f"recall_at_{k}"] = _ratio(
            math.fsum(
                count / len(gold)
                for count, (gold, _) in zip(counts, positives, strict=True)
            ),
            n,
        )
    reciprocal = []
    ndcg = []
    for gold, order in positives:
        ranks = [i for i, key in enumerate(order, start=1) if key in gold]
        reciprocal.append(1 / ranks[0] if ranks else 0)
        dcg = sum(1 / math.log2(i + 1) for i in ranks if i <= 3)
        ideal = sum(1 / math.log2(i + 2) for i in range(min(3, len(gold))))
        ndcg.append(dcg / ideal)
    out["mrr"] = _ratio(math.fsum(reciprocal), n)
    out["ndcg_at_3"] = _ratio(math.fsum(ndcg), n)
    return out


def evaluate(docs, queries, doc_vectors, query_vectors):
    """Compare ordered ids on exactly the same questions. Scores are fractions.

    Baseline is the Vee structured selector with pre-annotated facts, including
    hypothetical card lookup after a PAUSE. Text-only retrieval has no such
    inputs. BM25 drops zero scores. Dense ranks all candidates by cosine. RRF
    fuses the first ten ranks from each text arm. There is no tuned rejection
    threshold, so expect unconditional dense/RRF retrieval on negatives.

    Local latency excludes network calls, embedding, corpus indexing, decoding
    and rule assignment. RRF measures BM25 then cosine then fusion. The local
    selector is timed only on this original fixed corpus with known scopes.
    """
    query_ids = {q["id"] for q in queries}
    if not queries or len(query_ids) != len(queries):
        raise ValueError("Missing or duplicate query")
    if set(doc_vectors) != set(docs) or set(query_vectors) != query_ids:
        raise ValueError("Embedding inventory does not match the corpus")
    vectors = {key: _unit(vec) for key, vec in doc_vectors.items()}
    search = _index(docs)
    ranks = {}
    methods = ("baseline", "bm25", "dense", "rrf")
    timings = {method: [] for method in methods}
    if docs == _DOCUMENTS:
        selector_times = {}
        corpus(selector_times=selector_times)
        if query_ids <= selector_times.keys():
            timings["baseline"] = [selector_times[q["id"]] for q in queries]
    for q in queries:
        key = q["id"]
        for attr in ("relevant", "baseline"):
            ids = q[attr]
            if len(set(ids)) != len(ids) or not set(ids) <= docs.keys():
                raise ValueError("Invalid document reference")
        start = perf_counter_ns()
        sparse = search(q["text"])
        boundary = perf_counter_ns()
        vector = _unit(query_vectors[key])
        cosine = {
            doc_id: math.fsum(a * b for a, b in zip(vector, candidate, strict=True))
            for doc_id, candidate in vectors.items()
        }
        dense = _rank(cosine)
        dense_end = perf_counter_ns()
        fused = _rrf(sparse, dense)
        fusion_end = perf_counter_ns()
        timings["bm25"].append((boundary - start) / 1e6)
        timings["dense"].append((dense_end - boundary) / 1e6)
        timings["rrf"].append((fusion_end - start) / 1e6)
        ranks[key] = {
            "baseline": list(q["baseline"]),
            "bm25": sparse,
            "dense": dense,
            "rrf": fused,
        }
    summary = {
        method: _metrics(
            [(set(q["relevant"]), ranks[q["id"]][method]) for q in queries]
        )
        for method in methods
    }
    for method, ms in timings.items():
        summary[method]["mean_ms"] = _ratio(math.fsum(ms), len(ms))
        summary[method]["p95_ms"] = (
            sorted(ms)[math.ceil(0.95 * len(ms)) - 1] if ms else None
        )
    return summary, ranks
