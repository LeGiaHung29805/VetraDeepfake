"""Present a self-opened question against one trusted operation in the session."""

OPERATIONS = {
    "AUTH": "chia sẻ mã xác thực hoặc mật khẩu",
    "PAY": "thanh toán hoặc chuyển tiền",
    "FIRST": "trả phí trước",
    "INSTALL_REQUEST": "cài ứng dụng",
    "SCREEN_REQUEST": "chia sẻ màn hình",
}
SOURCE_HINTS = {
    "POST": "Đối chiếu ngày đăng và mô tả với bản công bố gốc, nếu còn xem được.",
    "CHAT": "Xác minh tin nhắn qua một kênh liên hệ bạn đã biết.",
    "FILE": "Tìm bản gốc hoặc hỏi lại nguồn gửi trước khi dùng đoạn video để kết luận.",
    "LOST": "Chưa đủ căn cứ để đối chiếu nguồn. Hãy kiểm tra qua kênh liên hệ độc lập.",
}
DONE_FLAGS = {
    "AUTH": "SECRET_SHARED",
    "PAY": "MONEY_SENT",
    "FIRST": "MONEY_SENT",
    "INSTALL_REQUEST": "APP_INSTALLED",
    "SCREEN_REQUEST": "SCREEN_SHARED",
}


def offered_operations(scopes):
    return tuple(
        (scope.action_ref, code)
        for scope in scopes
        for code in OPERATIONS
        if code in (scope.direct | scope.confirmed)
    )


def issue_key(question_id, action_ref, operation):
    return f"{question_id}:{action_ref}:{operation}" if operation else question_id


def question_for_issue(questions, issue):
    question = questions[issue.question_id]
    if issue.question_id != "Q11":
        return question
    # The preview binds each answer to a single operation. It has no reliable
    # notion of an installment or other divisible action.
    return {
        **question,
        "prompt": f"Bạn đã {OPERATIONS[issue.operation]} theo yêu cầu này chưa?",
        "options": [option for option in question["options"] if option["code"] != "PARTIAL"],
    }


# A bundle change must review dependencies before this profile can write an answer.
CONTEXT_TARGETS = frozenset(f"Q{i:02d}" for i in range(1, 20) if i != 6)


def requirements(row, issue):
    """Each group needs one surviving witness on the same work item."""
    qid = issue.question_id
    if qid not in CONTEXT_TARGETS or qid != row["id"] or issue.active != (row["mode"] == "ACTIVE"):
        raise ValueError("Unreviewed question")
    if qid == "Q11":
        if issue.operation not in OPERATIONS:
            raise ValueError("Missing operation")
        return ((issue.operation,),)
    if issue.operation is not None:
        raise ValueError("Unexpected operation")
    if qid == "Q07":
        return ()
    return tuple((key,) for key in row["all"]) + ((tuple(row["any"]),) if row["any"] else ())
