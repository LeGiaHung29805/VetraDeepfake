# Vee · Câu hỏi có thể đổi thẻ hướng dẫn

Phạm vi Agent 004 yêu cầu 7 và M004-06, kết hợp kho mẫu Agent 005. Cơ sở `develop` tại `2948279`. [Spec câu hỏi](../specs/agent/004-agent-question-bank/spec.md#yêu-cầu-chức-năng) · [Các chỉ số Agent](../specs/agent/metrics.md#m004).

## Sai lệch và bản sửa

Phép phát lại trước đây truyền bộ chọn KB cho lõi. Đường mở phiên và trả lời HTTP dùng bộ chọn rỗng, nên Q16, Q17 và Q19 bị bỏ qua dù có đáp án giúp đổi thẻ chính. API nay dùng cùng bản KB mẫu đã ghim và cùng trạng thái thu hồi trong từng giao dịch để thử đáp án và trả thẻ. Việc thử đáp án chỉ chiếu dữ kiện trên bản sao trong bộ nhớ.

Chỉ dùng thẻ của việc đang quyết định hướng dẫn chính để xét ba câu này. Nếu thẻ bị thu hồi hoặc bản ghim không còn khả dụng, lần đọc tiếp theo ẩn câu hỏi khi không còn đáp án nào đổi được thẻ chính. Lệnh trả lời đến muộn bị từ chối. Số lượt đã hỏi không được cấp lại. Người dùng vẫn có thể tự mở câu hỏi ngữ cảnh nếu có quyền. Q18 và luồng kho phát hành có quyền riêng tiếp tục theo phạm vi hiện có.

## Cùng ngữ cảnh, cùng kỳ vọng ở R7 và R8

| Câu | Ngữ cảnh đã gắn nhãn | Lựa chọn đổi thẻ | Thẻ chính |
|---|---|---|---|
| Q16 | Đề nghị chuyển tiền cá nhân, chưa biết quan hệ, chưa liên hệ được qua kênh quen thuộc | Người thân trong gia đình | K17 |
| Q17 | Có yêu cầu thanh toán, chưa rõ mục đích khoản phí | Trả trước để nhờ lấy lại số tiền đã bị lừa | K21 |
| Q19 | Có yêu cầu thanh toán, chưa rõ cách dùng mã QR | Thanh toán ngay tại điểm bán | K18 |

Mỗi câu thử 5 đáp án và thao tác bỏ qua trên từng bản KB. **M004-06 đạt 6/6 lượt phát trên mẫu**, gồm ba lượt mỗi bản. Cả 6/6 nhánh dự kiến đổi sang đúng thẻ chính và 30/30 nhánh còn lại giữ nguyên thẻ. Luật và hành động giữ nguyên ở 36/36 nhánh. Có đối chứng tắt kho, ngữ cảnh chung, PAUSE và việc khác đang quyết định hướng dẫn chính. Các nhãn trong bảng mô tả khả năng đổi thẻ. Đánh giá mức dễ hiểu và hữu ích với người xem cần phép đo riêng.

Qua HTTP với nhãn phạm vi cấp ở lớp bằng chứng thử, phiên mở Q17 trong TEST_R8. Trả lời “Tôi chưa rõ” vẫn cho phép hỏi Q19 vì đáp án Q19 có thể đổi thẻ. Rút K18 khi Q19 đang mở làm API ẩn câu, từ chối lượt trả lời cũ và cho tự mở Q07. Ca này giữ nguyên hành động, P1 và số lượt đã hỏi khi thu hồi.

## Chạy lại

```powershell
$py = 'backend/.venv/Scripts/python.exe'
& $py -m pytest -q backend/tests/test_vee_context_retrieval.py backend/tests/test_vee44_core.py backend/tests/test_vee_card_probes.py
python -B specs/agent/validate_review.py
```

Phép kiểm dùng dữ kiện DEV_ONLY đã gắn phạm vi. Việc tự phát hiện các dữ kiện này từ video thật cần adapter ML/DL, ASR/OCR và phép đo riêng. M004-02 về mức hữu ích, khả năng trả lời và đối chứng QB-B thuộc các lượt nghiệm thu tiếp theo.
