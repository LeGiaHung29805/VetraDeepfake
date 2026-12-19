"""Owner UI projection. Decision and assessment retain their own contracts."""


def wire_response(request, payload):
    """Keep the ENG03 API compatible with its closed response schemas."""
    if request.url.path.startswith("/web/"):
        return payload
    return {
        key: value
        for key, value in payload.items()
        if key not in {"vee_state", "vee_result_state", "knowledge_update_available"}
    }


def job_state(state, reason=None, mode=None, status=None):
    if state == "FAILED":
        if reason == "DECODE_FAILED":
            return "DECODE_ERROR"
        return "SERVICE_BUSY" if reason == "TIMEOUT" else "INCONCLUSIVE"
    if state == "COMPLETED":
        if status == "ABSTAIN":
            return "ABSTAIN"
        return {"B1": "PARTIAL_VISUAL", "B2": "PARTIAL_AUDIO"}.get(mode, "RESULT_AVAILABLE")
    return {
        "QUEUED": "QUEUED",
        "RUNNING": "EXTRACTING",
        "CANCELLED": "CANCELLED",
    }.get(state, "INCONCLUSIVE")


def context_state(out, *, direct=False):
    if out["finalized"]:
        return "RESULT_AVAILABLE"
    if direct:
        return "PAUSE"
    if out.get("pending_proposal"):
        return "VERIFY"
    if out.get("current_question") and not out["stopped"]:
        return "ASK_CONTEXT"
    return "EXPLAIN_EVIDENCE"


def result_state(action):
    return action if action in {"PAUSE", "VERIFY", "NO_MATCH"} else "INCONCLUSIVE"
