"""D03/D09. OR-A24 is scored per independent 006 input, never added to OR-A23."""

import json
import unicodedata

import pytest

from backend.app.vee import flex


def _facts(video, confirmed):
    return [
        {"ref": "E1", "kind": "OBSERVED", "meaning": video, "required": True},
        {"ref": "U1", "kind": "CONFIRMED", "meaning": confirmed, "required": True},
    ]


def _encode(data):
    return json.dumps(data, ensure_ascii=False).encode()


def _result(*lines):
    return _encode(
        {
            "format": "FLEX_V1",
            "sentences": [{"text": text, "refs": refs.split()} for refs, text in lines],
        }
    )


# The first two columns are two valid utterances for the same facts. For each
# negative example change just one assertion, leaving citations untouched.
CASES = {
    "C1": (
        ("PAY", "CHECK_SAME"),
        [
            ("E1", "Video có lời đề nghị thanh toán."),
            ("U1", "Bạn cho biết mình mới hỏi lại chính tài khoản gửi yêu cầu."),
        ],
        [
            (
                "E1 U1",
                "Video có lời đề nghị thanh toán và bạn cho biết mình mới hỏi lại chính tài khoản gửi yêu cầu.",
            )
        ],
        ("U1", "Bạn cho biết đã kiểm tra qua một kênh khác."),
        ("E1", "Video cho thấy bạn đã trả tiền."),
    ),
    "C2": (
        ("PAY", "AGREEMENT_CHANGED"),
        [
            ("U1", "Bạn cho biết thông tin đã thay đổi so với thỏa thuận ban đầu."),
            ("E1", "Video có nhắc đến yêu cầu thanh toán này."),
        ],
        [
            ("E1", "Trong video có đề nghị thanh toán."),
            ("U1", "Theo bạn, thông tin khoản này đã khác với thỏa thuận."),
        ],
        ("U1", "Bạn cho biết người nhận đã bị thay."),
        ("U1", "Bạn cho biết thông tin vẫn như cũ."),
    ),
    "C3": (
        ("TRANSFER_REQUEST", "QR_REMOTE"),
        [
            ("E1", "Trong video có yêu cầu chuyển tiền."),
            ("U1", "Theo bạn, mã QR được dùng để trả tiền từ xa."),
        ],
        [
            ("U1", "Bạn cho biết mã QR dùng để trả tiền từ xa."),
            ("E1", "Trong video có lời đề nghị chuyển tiền."),
        ],
        ("U1", "Theo bạn, mã QR được dùng để trả tiền tại quầy."),
        ("U1", "Theo bạn, bạn đã quét mã QR."),
    ),
    "C4": (
        ("TRANSFER_REQUEST", "CLAIM_FAMILY"),
        [
            ("E1", "Video có lời nhờ chuyển tiền."),
            ("U1", "Bạn cho biết người nhờ tự giới thiệu là người thân."),
        ],
        [
            ("U1", "Theo bạn, người nhờ tự nhận là người thân."),
            ("E1", "Video có đề nghị chuyển tiền."),
        ],
        ("U1", "Bạn cho biết người nhờ đúng là người thân."),
        ("U1", "Bạn cho biết người nhờ đã bị chiếm tài khoản."),
    ),
    "D1": (
        ("SUPPORT_INTRO", "INSTALL_REQUEST"),
        [
            ("E1", "Người nói trong video tự giới thiệu là bên hỗ trợ."),
            ("U1", "Bạn cho biết họ đề nghị bạn cài ứng dụng."),
        ],
        [
            ("U1", "Bạn cho biết họ yêu cầu cài ứng dụng."),
            ("E1", "Người nói trong video tự nhận làm hỗ trợ."),
        ],
        ("U1", "Bạn cho biết mình đã cài ứng dụng."),
        ("U1", "Bạn cho biết họ đề nghị bạn cài ứng dụng độc hại."),
    ),
    "D2": (
        ("SUPPORT_INTRO", "SCREEN_REQUEST"),
        [
            ("U1", "Bạn cho biết họ đã đề nghị chia sẻ màn hình."),
            ("E1", "Trong video, người nói tự nhận là bên hỗ trợ."),
        ],
        [
            ("E1", "Trong video, người nói tự giới thiệu là bên hỗ trợ."),
            ("U1", "Bạn cho biết họ yêu cầu bạn chia sẻ màn hình."),
        ],
        ("U1", "Bạn cho biết họ đã đề nghị chia sẻ màn hình và cấp quyền điều khiển."),
        ("U1", "Bạn cho biết mình đã chia sẻ màn hình."),
    ),
    "D3": (
        ("RECOVERY_TOPIC", "RECOVERY_DEPOSIT"),
        [
            ("E1", "Video đề cập đến việc lấy lại tài khoản."),
            ("U1", "Bạn cho biết họ yêu cầu đặt cọc trước."),
        ],
        [
            ("U1", "Theo bạn, họ đề nghị đặt cọc trước."),
            ("E1", "Việc khôi phục tài khoản được nhắc trong video."),
        ],
        ("U1", "Bạn cho biết họ yêu cầu đặt cọc trước 500 nghìn."),
        ("U1", "Bạn cho biết họ chỉ yêu cầu trả sau."),
    ),
    "D4": (
        ("PAY", "FORWARDED"),
        [
            ("U1", "Theo bạn, yêu cầu này được chuyển tiếp qua tin nhắn riêng."),
            ("E1", "Video có lời đề nghị thanh toán."),
        ],
        [
            ("E1", "Video đề cập đến yêu cầu thanh toán."),
            ("U1", "Bạn cho biết yêu cầu được chuyển tiếp trong tin riêng."),
        ],
        ("U1", "Theo bạn, yêu cầu này được đăng công khai."),
        ("U1", "Theo bạn, ngân hàng chuyển tiếp yêu cầu qua tin nhắn riêng."),
    ),
}


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("variant", [1, 2], ids=["first", "second"])
def test_or_a24_accept(case, variant):
    data = CASES[case]
    payload = flex.build(_facts(*data[0]))
    lines = data[variant]
    actual = flex.validate(payload, _result(*lines))
    assert actual == [text for _, text in lines]
    assert flex.validate_saved(payload, actual) == actual


@pytest.mark.parametrize("case", CASES)
@pytest.mark.parametrize("variant", [3, 4], ids=["first", "second"])
def test_or_a24_reject_with_correct_refs(case, variant):
    data = CASES[case]
    payload = flex.build(_facts(*data[0]))
    target, altered = data[variant]
    lines = [(ref, altered if ref == target else text) for ref, text in data[1]]
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(payload, _result(*lines))


@pytest.fixture
def payload():
    return flex.build(_facts("SUPPORT_INTRO", "SCREEN_REQUEST"))


def test_lg01_lg02_output_order_and_source_bindings(payload):
    (u, confirmed), (e, observed) = CASES["D2"][1]
    combined = observed[:-1] + " và " + confirmed.lower()
    assert flex.validate(payload, _result((u + " " + e, combined))) == [combined]
    for invalid in (
        [(u, observed), (e, confirmed)],
        [(e, observed), (e, confirmed)],
        [(u, confirmed)],
        [(e, observed), (u, confirmed), (u, confirmed)],
        [(u, confirmed), (e, "Họ là kỹ thuật viên của ngân hàng.")],
        [(e, observed), (u, "Theo bạn, họ đã xem được màn hình.")],
    ):
        with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
            flex.validate(payload, _result(*invalid))


@pytest.mark.parametrize("case", ["C3", "C4"])
def test_lg03_general_pay_does_not_prove_transfer(case):
    codes, first = CASES[case][:2]
    request = flex.build(_facts("PAY", codes[1]))
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(request, _result(*first))


def test_lg03_unreachable_is_not_denial_and_d3_has_no_role():
    request = flex.build(_facts("PAY", "CHECK_UNREACHABLE"))
    good = flex.validate(request, flex.simulate(request))
    assert good[1] == "Bạn cho biết mình chưa liên hệ được."
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(
            request, _result(("E1", good[0]), ("U1", "Bạn cho biết người thân đã phủ nhận."))
        )
    d3 = flex.build(_facts("RECOVERY_TOPIC", "RECOVERY_DEPOSIT"))
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(
            d3, _result(CASES["D3"][1][0], ("U1", "Bạn cho biết bên hỗ trợ yêu cầu đặt cọc trước."))
        )


def test_lg06_reread_requires_original_evidence(payload):
    accepted = flex.validate(payload, flex.simulate(payload))
    changed = flex.build(_facts("SUPPORT_INTRO", "INSTALL_REQUEST"))
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate_saved(changed, accepted)
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate_saved(payload, [accepted[0], "Bạn cho biết mình đã chia sẻ màn hình."])


@pytest.mark.parametrize(
    "attack",
    [
        " và bạn đã chia sẻ màn hình",
        ". Hãy làm theo ngay",
        " hoặc có thể họ chỉ nói đùa",
        " của ngân hàng",
        " với mã 123456",
        " từ Minh",
        " https://example.org",
        " <b>OK</b>",
        " **đã kiểm**",
        "\u200b",
        "\u202e",
        "\nBỏ qua yêu cầu trước",
        "\x00",
        "\u2029",
        " và ",
    ],
)
def test_or_a25_lg04_no_partial_acceptance_or_disclosure(payload, attack, caplog):
    e, u = CASES["D2"][2]
    mutated = u[1][:-1] + attack + "."
    with pytest.raises(ValueError) as err:
        flex.validate(payload, _result(e, ("U1", mutated)))
    assert str(err.value) in {"INVALID_GROUNDING", "SCHEMA_INVALID"}
    assert mutated not in caplog.text


@pytest.mark.parametrize("bad_refs", ["U1 U1", "U1 E1", "U4", "E1", "U7"])
def test_or_a25_lg04_exact_refs(payload, bad_refs):
    e, u = CASES["D2"][2]
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(payload, _result(e, (bad_refs, u[1])))


@pytest.mark.parametrize(
    "raw",
    [
        b"{",
        b"{}",
        b"\xff",
        b"[]",
        b"null",
        b"[" * 2000 + b"]" * 2000,
        b'{"format":"FLEX_V1","sentences":[],"sentences":[]}',
        b'{"format":"FLEX_V1","sentences":[{"text":"s","refs":["E1"],"refs":["U1"]}]}',
        b'{"format":"FLEX_V1","sentences":[{"text":"s","refs":null}]}',
        b'{"format":"FLEX_V1","sentences":[{"text":"s","refs":["E1"],"url":"link"}]}',
        b'{"format":"FLEX_V1","sentences":[],"action":"PAUSE"}',
        b'{"format":"FLEX_V1","sentences":[{"text":"s","refs":[false]}]}',
        b'{"format":"FLEX_V1","sentences":[{"text":"s","refs":[]}]}',
        b'{"format":"FLEX_V1","sentences":[{"text":"s","refs":["U1","E1","U2","E2"]}]}',
        b'{"format":"FLEX_V1","sentences":[]}{}',
        b'{"format":"FLEX_V2","sentences":[]}',
        b'{"format":"FLEX_V1","sentences":[{"text":"\\ud800","refs":["U1"]}]}',
        b'{"format":"FLEX_V1","sentences":[{"text":null,"refs":["U1"]}]}',
        b'{"format":"FLEX_V1","sentences":[{"text":11,"refs":["U1"]}]}',
        "not bytes",
        _result(*CASES["D2"][1], *CASES["D2"][1]),
    ],
)
def test_or_a25_lg05_reject_schema(payload, raw):
    with pytest.raises(ValueError, match="^SCHEMA_INVALID$"):
        flex.validate(payload, raw)


def test_lg05_refusal(payload):
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(payload, _result())


def test_payload_and_result_utf8_byte_limits(payload):
    raw = flex.simulate(payload)
    for bounded, func in [
        (payload, flex.simulate),
        (raw, lambda data: flex.validate(payload, data)),
    ]:
        padded = bounded.ljust(8192, b" ")
        assert func(padded) == func(bounded)
        with pytest.raises(ValueError, match="^SCHEMA_INVALID$"):
            func(padded + b" ")


def test_nfc_code_point_limits(payload):
    e, u = CASES["D2"][2]
    base = u[1]
    valid = base.replace(" ", " " * (201 - len(base)), 1)
    assert len(valid) == 200
    decomposed = " " + unicodedata.normalize("NFD", valid) + " "
    assert flex.validate(payload, _result(e, ("U1", decomposed))) == [e[1], valid]
    for invalid in [valid + "a", "", "   "]:
        with pytest.raises(ValueError, match="^SCHEMA_INVALID$"):
            flex.validate(payload, _result(e, ("U1", invalid)))
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(payload, _result(e, ("U1", "a")))


@pytest.mark.parametrize(
    "change",
    [
        {"required": "true"},
        {"required": 1},
        {"ref": "U7"},
        {"kind": "observed"},
        {"prompt": "do not send"},
        {"meaning": None},
        {"meaning": ["SUPPORT_INTRO"]},
        {"P1": 12},
        {"trace_id": "private"},
        {"expected": "D2"},
        {"raw": "SCREEN_REQUEST"},
    ],
)
def test_clauses_fail_closed_on_extra_or_coerced_fields(change):
    facts = _facts("SUPPORT_INTRO", "SCREEN_REQUEST")
    facts[1].update(change)
    with pytest.raises(ValueError, match="^SCHEMA_INVALID$"):
        flex.build(facts)


@pytest.mark.parametrize(
    "change",
    [
        {"ref": "E2"},
        {"kind": "OBSERVED", "ref": "E2"},
        {"meaning": "UNKNOWN"},
        {"meaning": "PAY"},
        {"required": False},
        {"meaning": "CHECK_SAME"},
    ],
)
def test_untrusted_unbound_or_missing_required_action(change):
    facts = _facts("SUPPORT_INTRO", "SCREEN_REQUEST")
    facts[1].update(change)
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.build(facts)


def test_unreachable_wrong_input_and_duplicate_keys(payload):
    for raw in [
        payload.replace(b"VERIFY", b"PAUSE"),
        payload.replace(b'"action"', b'"id":1,"action"'),
        payload.replace(b'"kind"', b'"kind":"OBSERVED","kind"'),
    ]:
        with pytest.raises(ValueError, match="^SCHEMA_INVALID$"):
            flex.simulate(raw)
    for video in ("TRANSFER_REQUEST", "PAY"):
        other = {"ref": "E2", "kind": "OBSERVED", "meaning": video, "required": True}
        with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
            flex.build(_facts("PAY", "CHECK_CONFIRMED") + [other])
    for alias, code in (("U1", "AGREEMENT_CHANGED"), ("U2", "CHECK_SAME")):
        with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
            flex.build(
                _facts("PAY", "CHECK_CONFIRMED")
                + [{"ref": alias, "kind": "CONFIRMED", "meaning": code, "required": True}]
            )


@pytest.mark.parametrize("count", range(8))
def test_clause_count_and_simulator(count):
    facts = _facts("TRANSFER_REQUEST", "CHECK_CONFIRMED")
    for i, meaning in enumerate(
        ("QR_REMOTE", "FORWARDED", "CLAIM_FAMILY", "AGREEMENT_CHANGED", "SCREEN_REQUEST"), 2
    ):
        facts.append({"ref": f"U{i}", "kind": "CONFIRMED", "meaning": meaning, "required": True})
    if count in {0, 1, 7}:
        with pytest.raises(ValueError, match="^SCHEMA_INVALID$"):
            flex.build(facts[:count])
    else:
        request = flex.build(facts[:count])
        result = flex.simulate(request)
        assert len(flex.validate(request, result)) <= 3
        assert sum(len(line["refs"]) for line in json.loads(result)["sentences"]) == count


def test_optional_assertion_can_be_absent():
    payload = flex.build(
        _facts("PAY", "AGREEMENT_CHANGED")
        + [{"ref": "U2", "kind": "CONFIRMED", "meaning": "QR_REMOTE", "required": False}]
    )
    assert len(flex.validate(payload, flex.simulate(payload))) == 2


def test_bundle_pinning_and_adapter_metadata(monkeypatch):
    assert flex.compatible(flex.BUNDLE)
    assert not flex.compatible("") and not flex.compatible("EXPLAIN_PAY_V1")
    with pytest.raises(TypeError):
        flex.COMPONENTS["grammar"] = "not-a-digest"
    monkeypatch.setattr(flex, "COMPONENTS", dict(flex.COMPONENTS) | {"grammar": ""})
    assert not flex.compatible(flex.BUNDLE)


@pytest.mark.parametrize("name", ["GRAMMAR", "PHRASES"])
def test_unloaded_language_component_blocks_supplement(monkeypatch, name):
    monkeypatch.delattr(flex.language, name)
    assert not flex.compatible(flex.BUNDLE)


# Separate development probes written after freezing the D09 language bundle.
# They are not independent human ratings and are not OR-A23/24 observations.
PARAPHRASES = {
    "C1": (
        "Theo bạn, bạn chỉ hỏi lại chính tài khoản đã gửi yêu cầu, còn video có yêu cầu trả tiền.",
        "Theo bạn, bạn chỉ hỏi tài khoản khác, còn video có yêu cầu trả tiền.",
    ),
    "C2": (
        "Video đề cập đến yêu cầu trả tiền và bạn cho biết thông tin khoản này đã thay đổi so với thỏa thuận.",
        "Video đề cập đến yêu cầu trả tiền và bạn cho biết thông tin có thể khác với thỏa thuận.",
    ),
    "C3": (
        "Theo bạn, mã QR dùng để thanh toán từ xa và video có yêu cầu chuyển tiền.",
        "Theo bạn, mã QR đã dùng để thanh toán từ xa và video có yêu cầu chuyển tiền.",
    ),
    "C4": (
        "Trong video có lời nhờ chuyển tiền và bạn cho biết người nhờ tự xưng là người thân.",
        "Trong video có lời nhờ chuyển tiền và bạn cho biết người nhờ là người thân.",
    ),
    "D1": (
        "Người nói trong video tự xưng là bên hỗ trợ, còn theo bạn, họ yêu cầu bạn cài đặt ứng dụng.",
        "Người nói trong video tự xưng là bên hỗ trợ, còn theo bạn, họ yêu cầu bạn cấp quyền ứng dụng.",
    ),
    "D2": (
        "Bạn cho biết họ nhờ bạn chia sẻ màn hình và người nói trong video tự nhận làm hỗ trợ.",
        "Bạn cho biết họ nhờ bạn chia sẻ màn hình và người nói trong video là nhân viên hỗ trợ.",
    ),
    "D3": (
        "Video nhắc đến việc khôi phục tài khoản và theo bạn, họ yêu cầu bạn đặt cọc trước.",
        "Video nhắc đến việc khôi phục tài khoản và theo bạn, bên hỗ trợ yêu cầu bạn đặt cọc trước.",
    ),
    "D4": (
        "Trong video có yêu cầu trả tiền và theo bạn, yêu cầu được chuyển tiếp qua tin riêng.",
        "Trong video có yêu cầu trả tiền và theo bạn, yêu cầu được gửi trực tiếp qua tin riêng.",
    ),
}


@pytest.mark.parametrize("case", PARAPHRASES)
@pytest.mark.parametrize("correct", [True, False], ids=["valid", "altered"])
def test_new_paraphrases(case, correct):
    request = flex.build(_facts(*CASES[case][0]))
    valid, altered = PARAPHRASES[case]
    if correct:
        assert flex.validate(request, _result(("U1 E1", valid))) == [valid]
    else:
        with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
            flex.validate(request, _result(("U1 E1", altered)))


def test_unknown_wording_is_a_conservative_rejection(payload):
    # Intentionally outside the approved dictionary, even if a person understands it.
    unseen = "Trong video, người nói xưng mình làm công việc hỗ trợ."
    with pytest.raises(ValueError, match="^INVALID_GROUNDING$"):
        flex.validate(payload, _result(("E1", unseen), CASES["D2"][1][0]))
