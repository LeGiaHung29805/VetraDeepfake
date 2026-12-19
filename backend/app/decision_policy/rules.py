"""policy-4.4 takes only source-labelled observations and confirmed answers."""

from ..storage.db import one, rows


def direct_auth(c, r):
    """Only an observation can suppress questions. PAUSE and self-reports are insufficient."""
    return (
        one(
            c,
            """SELECT 1 FROM content_events WHERE request_id=:r
        AND label='AUTH' AND polarity='DIRECT' LIMIT 1""",
            r=r,
        )
        is not None
    )


def decide(events, facts):
    direct = {code for code, p in events if p == "DIRECT"}
    negative = {code for code, p in events if p == "NEGATED"}
    yes = {k for k, v in facts.items() if v == "YES"}
    no = {k for k, v in facts.items() if v == "NO"}
    signals = direct | yes
    conflict = bool((direct & no) | (negative & yes) | (direct & negative))
    reasons = sorted(signals) + (["CONFLICT"] if conflict else [])
    if (
        "AUTH" in signals
        or ("PAY" in signals and signals & {"PRESS", "MISMATCH"})
        or ("PRESS" in signals and signals & {"APP", "FIRST"})
    ):
        action = "PAUSE"
    elif conflict or signals & {"PAY", "FIRST", "APP", "PRESS", "MISMATCH", "UNVERIFIED_ORIGIN"}:
        action = "VERIFY"
    elif (signals | no | negative) - {"DUBBED"} or any(p == "QUOTED" for _, p in events):
        action = "NO_MATCH"
    else:
        action = "INSUFFICIENT"
    return action, reasons


def evaluate(c, r):
    events = rows(c, "SELECT label,polarity FROM content_events WHERE request_id=:r", r=r)
    facts = rows(
        c,
        "SELECT fact_code,value FROM fact_versions WHERE request_id=:r AND effective_until IS NULL",
        r=r,
    )
    return decide([(e.label, e.polarity) for e in events], {f.fact_code: f.value for f in facts})


ADVICE = {
    "PAUSE": "Tạm dừng. Không gửi mã, chuyển tiền hay cài ứng dụng. Gọi lại qua số đã lưu.",
    "VERIFY": "Xác minh qua một kênh độc lập trước khi làm theo yêu cầu.",
    "INSUFFICIENT": "Chưa đủ dữ kiện. Hãy xin bản gốc hoặc hỏi lại người gửi.",
    "NO_MATCH": "Chưa thấy dấu hiệu khớp quy tắc. Kết quả này không bảo đảm an toàn.",
}
