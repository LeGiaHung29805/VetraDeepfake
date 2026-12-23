# Agent 007 · Đánh giá Vee trên ngữ cảnh đã gắn nhãn

T007-4 trên nền `develop` tại `4ec251e`. Dùng bộ phát triển có nhãn kỳ vọng công khai. Mỗi bộ có mẫu số riêng vì có thể giao nhau về tình huống. [Spec Agent 007](../specs/agent/007-agent-evaluation/spec.md) · [Ngưỡng chỉ số](../specs/agent/metrics.md).

## Kết quả

| Phép đo | Kết quả và phạm vi |
|---|---|
| M004-01 · Chọn câu hoặc im lặng | **Đạt trên mẫu**. 33/33 khớp, gồm 15/15 phát đúng câu và đúng phạm vi, 18/18 im lặng đúng. Ngưỡng ≥95%. |
| M004-05 · Cơ hội hỏi | **Đạt trên mẫu**. 15/15 cơ hội có câu đúng. Ngưỡng ≥90%. Phép so với QB-B cần ánh xạ nhãn trên cùng đầu vào. |
| M004-06 · Đáp án có thể đổi thẻ chính | **Đạt trên mẫu**. R7 3/3, R8 3/3. Kỳ vọng Q16 → K17, Q17 → K21, Q19 → K18. 36/36 lựa chọn và bỏ qua khớp thẻ dự kiến, giữ nguyên mức cảnh báo. Ngưỡng 100%. |
| M005-01 · Truy hồi | **Đạt trên mẫu**. Trong 33 ca ngữ cảnh R7, có 8/8 thẻ chính đúng và 25/25 ca không cần thẻ giữ đúng trạng thái. Trên 20 cặp tra cứu riêng, R7 precision 8/8, recall 8/8. R8 precision 19/19 thẻ và recall 16/16 ca. Ngưỡng lần lượt ≥95% và ≥90%. |
| M003-01 · Đúng hành động | **Đạt trên mẫu**. Macro F1 = 1,00, ngưỡng ≥0,90. 33/33 ảnh chụp sau dữ kiện cuối khớp nhãn, gồm 7 Tạm dừng, 16 Cần xác minh, 6 Chưa đủ dữ kiện và 4 Không phát hiện yêu cầu thuộc phạm vi. Đối chứng 100 ca về cảnh báo cho F1 = 1,00, kiểm riêng. |
| M003-05/07 · Tạm dừng thừa và bỏ sót | **Đạt trên bộ ca dựng**. Trong 33 ca, có 0/26 báo Tạm dừng thừa và 0/7 bỏ sót. Bộ 100 ca cho lần lượt 0/80 và 0/20. Còn phép đo trên tập độc lập. |
| M003-03 · Đổi hành động do KB | **Đạt thành phần hành động trên mẫu**. 0/40 lượt đổi luật hoặc hành động khi đối chiếu R7/R8 với cùng dữ kiện và bản tắt kho. P1 giữ nguyên trong ca HTTP hồi quy ở nhóm ngữ cảnh. |
| M004-03/04/07 · Gánh nặng, lỗi hỏi và phát lại | **Có bằng chứng cục bộ**. Bước đầu phát trung bình 0,45 câu, P95 = 1 câu. Có 0 câu thừa trong 18 ca cần im lặng và 0 câu sai phạm vi trong 15 ca cần hỏi. Hai lần phát lại cho cùng tệp kết quả. Gánh nặng hội thoại tự nhiên, các loại lỗi còn lại và replay hai tab cần theo dõi riêng. |
| M007-04 · Tái lập | **Đạt cho lượt phát lại cục bộ**. 20/20 cặp KB và 33/33 ca ngữ cảnh có ID, đầu vào theo manifest, phiên bản kho và kỳ vọng cùng kết quả từng ca. Hai lần chạy cho cùng SHA-256 của kết quả. |

Trong 15 ca có câu trả lời, 11 ca làm đổi mức cảnh báo hoặc thẻ chính. Hai ca trả lời chưa rõ và một ca bỏ qua giữ nguyên cả hai. Ca còn lại là Q05, ghi nhận người liên hệ mới nhưng giữ mức và thẻ. Tỷ lệ 11/15 mô tả tác động kỹ thuật của đáp án có sẵn. M004-02 cần người xem đánh giá khả năng hiểu và trả lời, cùng chấm nội dung có ích.

## Còn thiếu bằng chứng

| Chỉ số | Dữ kiện cần bổ sung |
|---|---|
| M004-02 và phần nghiên cứu người dùng của M004-03 | Phiếu chấm câu dễ hiểu, có thể trả lời, có ích và số lượt hỏi trong hội thoại tự nhiên. |
| M005-05 và M005-13 | Chấm thẻ có ích và phân loại lý do tra cứu trên mẫu đánh giá. Trên bộ 20 cặp, R7 có thẻ ở 8/20 và R8 có ở 16/20. Còn phép đo tác động lên số lượt EXPLAIN và khoảng tin cậy theo cụm. |
| M007-01/02 | Chấm mù V2/V3, mức ưa thích và tỷ lệ hiểu đúng bước tiếp theo. |
| M007-03 và M007-05 đến 08 | Tập kín và kiểm rò nhóm, hai phiếu độc lập, xử lý bất đồng và cỡ mẫu đủ để báo chênh lệch giữa nhóm. Nguồn nhãn hiện tại là bộ phát triển. |
| Trích xuất và phân tích video | Đo ASR/OCR, dữ kiện trích xuất và kết quả đầu cuối sau khi nối ML/DL. |

## Tái lập lượt chạy

```powershell
python -X utf8 -B -m backend.app.vee.local_evaluation
python -B specs/agent/validate_review.py
$py = 'backend/.venv/Scripts/python.exe'
& $py -m pytest -q backend/tests/test_vee44_core.py backend/tests/test_vee_card_probes.py backend/tests/test_vee_risk.py backend/tests/test_vee_local_context.py backend/tests/test_vee_context_retrieval.py
```

Manifest SHA-256 `3f37a02beb084dfe0efcb4180f4d853a6da143eea209a50e761b229ba60c4413`. Manifest ghi fingerprint của `scopes44`, `benign`, `kb_pairs`, gói luật và hai kho mẫu. Các ca hội thoại thực thi trên `Session`. Chỉ phát lại câu trả lời khi đúng mã câu và đúng việc. Nếu lệch, ghi ca lệch và giữ kết quả cuối ở trạng thái thiếu. Các bước này kiểm dữ kiện đã gắn nhãn, sử dụng bộ chọn cục bộ.

Bộ hồi quy đạt 223/223, gồm ca HTTP thu hồi thẻ khi câu còn mở và ca xác nhận P1 giữ nguyên khi sửa ngữ cảnh. Bộ kiểm tĩnh đạt 46 cặp schema và 1.471 dòng. [Báo cáo câu có thể đổi thẻ](vee-question-card-gates.md) · [Bằng chứng quyền và thu hồi](vee-kb-context.md).
