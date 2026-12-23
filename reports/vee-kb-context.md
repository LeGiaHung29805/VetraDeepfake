# Vee · Nghiệm thu ngữ cảnh và tri thức cục bộ

Phạm vi Agent 005 T005-3, T005-4, T005-R8-2 và ngữ cảnh Agent 004 Vee V2. Môi trường dùng video dựng, worker fixture và schema riêng của `vetra_test`. Luồng TEST_R8 dùng danh mục mô phỏng. Luồng có quyền dùng biên nhận giả lập riêng cho K35 và K39. Ngưỡng giữ theo [bảng chỉ số](../specs/agent/metrics.md).

## Ngữ cảnh và quyền hiển thị

| Tình huống | Kết quả kiểm |
|---|---|
| Q15 xác nhận yêu cầu chia sẻ màn hình | R08 VERIFY, K35. Q15 Không không đưa K35. |
| Q14 xác nhận yêu cầu cài ứng dụng trên hồ sơ khác | K07 cho thao tác cài đặt. |
| Q07 bổ sung chỉ còn file video | Thêm hướng dẫn tìm bản gốc, giữ quyết định và thẻ. Rút Q11 vẫn giữ Q07. |
| Q11 đang mở khi phát hành bản 2 | Phiên cũ giữ bản 1, phiên mới dùng bản 2. |
| Rút nguồn D03 trước khi Q11 được trả lời | K35 ẩn trên cả hai bản. Ca xác nhận đã chia sẻ vẫn hiện K39 với nguồn hợp lệ của bản ghim. |
| Gửi lại cùng câu trả lời Q11 rồi sửa về chưa làm và rút | Cùng lệnh trả cùng phiên. Sau sửa và rút, K35 đã bị thu hồi vẫn ẩn. Q15 và Q07 còn hiệu lực, số lượt hỏi chủ động giữ ở 1. |
| Đã chốt với K39 rồi rút nguồn D02 | Đọc lại ẩn K39, giữ quyết định, P1, đáp án, số lượt hỏi, phiên bản và trạng thái đã chốt. |
| Quay lui và kiểm quyền | Phục hồi được bản hợp lệ. Từ chối kích hoạt lại bản đã mất quyền. Kiểm hồ sơ khác chủ, khác tổ chức, quyền chưa cấp và nguồn hết hạn. |
| Q07 và Q11 tự mở sau cảnh báo OTP | Giữ PAUSE, giữ 0 lượt hỏi chủ động. Q11 cập nhật hướng dẫn theo tiến độ đã xác nhận. |

Ca đổi bản giữ nguyên toàn bộ P1, quyết định và số câu hỏi ở 7 lần đối chiếu trước bước chốt trên hồ sơ đầu tiên. Trường hợp sửa và rút được kiểm cả bằng API. [Ca HTTP đời phiên](../backend/tests/test_vee_published_knowledge.py) · [Ca ngữ cảnh cục bộ](../backend/tests/test_vee_local_context.py).

## Đo trên bộ mẫu đã ghim

| Đo lường | TEST_R7 | TEST_R8 |
|---|---:|---:|
| Precision thẻ trả về | 8/8 | 19/19 |
| Recall theo ca có thẻ đúng | 8/8 | 16/16 |
| Im lặng đúng trong ca không có thẻ phù hợp | 12/12 | 4/4 |
| Số ca có thẻ trên cùng 20 đầu vào | 8/20 | 16/20 |
| Đổi luật hoặc hành động chỉ do dùng kho | 0/20 | 0/20 |

R8 thêm thẻ đúng kỳ vọng ở 8 cặp, giữ 8 cặp vốn có thẻ và giữ 4 cặp không có thẻ. Các kỳ vọng được soạn theo điều kiện của kho. Mức hữu ích với người dùng, độ chính xác ngoài mẫu và tác động tới lượt EXPLAIN cần phép đo riêng.

- 162/162 ca của hợp đồng R8 đạt kiểm tĩnh. Trong đó 126/126 chạy trên bộ chọn thẻ dùng chung với API, gồm 18 ca dương, 18 ca thu hồi thẻ, 18 ca bản cũ và 72 ca điều kiện, phạm vi hoặc xung đột. 36 ca hết hạn và thiếu quyền của K23–K40 giữ ở lớp hợp đồng. Kiểm HTTP hết hạn và quyền đã có cho nhóm phát hành K35/K39.
- Chọn câu hoặc im lặng đúng 33/33 ở M004-01. Trong bộ này, 15/15 cơ hội hỏi được phát, 18/18 ca cần im lặng giữ im lặng. Ca gửi lại Q11 giữ nguyên trạng thái và thẻ qua API, góp bằng chứng cục bộ cho M004-07. Ca sửa/rút góp bằng chứng cho thành phần xóa dẫn xuất của M002-03.

## Đối chiếu M005

| Metric | Trạng thái trong đợt này | Bằng chứng hoặc phần còn thiếu |
|---|---|---|
| M005-01 Truy hồi | Đạt trên mẫu | R8 precision 19/19 và recall theo ca 16/16, vượt ngưỡng mẫu 95% và 90%. |
| M005-02 Độ mới | Một phần | Ca nguồn hết hạn trả 0 thẻ. Chưa đo P95 phát hiện thay đổi đến quyết định duyệt trên vận hành. |
| M005-03 Thu hồi và xâm nhập | Một phần | Các ca HTTP kiểm quyền, thu hồi và đọc lại đạt. Chưa đủ bộ kiểm nguồn đầu vào chứa chỉ thị và kết quả đến muộn cho mọi phạm vi. |
| M005-04 Thu thập | Một phần | Hồi quy kho biên tập kiểm chống trùng và cổng đồng ý trên mẫu. Chưa đo hiệu suất thu thập trên nguồn thật. |
| M005-05 Độ phủ có ích | Một phần | 16/20 ca có thẻ đúng kỳ vọng và 4/4 ca không cần thẻ không nhận thẻ ở R8. Chưa chấm hữu ích, HINT, lỗi tra cứu và lý do MISS theo giao thức đầy đủ. |
| M005-06 Căn cứ đúng phạm vi | Chưa đo | Chờ hai người duyệt đối chiếu từng khẳng định cần phát hành. |
| M005-07 Nguồn độc lập | Chưa xác nhận | 18/18 thẻ mới có ít nhất hai mã họ trong dữ liệu. Điều này chỉ xác nhận kiểm cấu trúc. Cần đối chiếu tính độc lập của nội dung. |
| M005-08 Đúng loại hành động | Đạt trên mẫu | Không sai trong 40 lượt chọn thẻ của 20 cặp. Có ca K35/K39, K07/K40 và ca nhiều phạm vi. |
| M005-09 Quyền hiển thị | Đạt cho nhóm thử | Các ca chưa duyệt, thiếu quyền, hết hạn, đổi bản, thu hồi và quay lui của nhóm K35/K39 đạt trên PostgreSQL thử. Chưa nghiệm thu phát hành các nhóm còn lại. |
| M005-10 Ghi nhận khoảng trống | Chưa đo | Chưa có phép đo hàng biên tập trên nhãn mù đủ quyền. |
| M005-11 Quyền và rút phản hồi | Một phần | Có kiểm đồng ý và cập nhật phản hồi của kho biên tập. Chưa đo dọn dẫn xuất trong 24 giờ và chặn lộ nhóm dưới ngưỡng trên luồng R8. |
| M005-12 Giá trị sau biên tập | Chưa đo | Cần theo dõi các chủ đề đã đóng vòng xem xét theo tháng. |
| M005-13 Tác động R8 so với R7 | Một phần | Độ phủ mẫu tăng 40 điểm phần trăm, không thêm thẻ sai hoặc đổi hành động. Chưa có khoảng tin cậy đăng ký trước về hữu ích hay tác động đến số lượt đặt EXPLAIN. |

## Phạm vi 73 chỉ số Vee

[Scorecard mẫu](../specs/agent/007-agent-evaluation/samples/scorecard.json) có 73 mã với trạng thái mẫu `NOT_RUN`. Một số phép đo DEV_ONLY đã được lưu riêng và dùng để kiểm hồi quy. Chưa có kết luận 73/73 đạt.

| Nhóm | Số mã | Bằng chứng hiện có và phần còn mở |
|---|---:|---|
| M001 | 12 | Shadow ghi đúng 34 ca HTTP và 2 ca hợp đồng. Lượt đo trước đạt trần tăng P95 10% cho cả mở kết nối mới và dùng lại kết nối. Recall độc lập, cảnh báo nhầm và đồng thuận chuyên gia còn mở. [Risk và P95](vee-risk-p95.md) |
| M002 | 20 | Có kiểm phạm vi và sửa/rút trên dữ kiện dựng. Chưa đo ASR/OCR, độ phủ trích xuất, hiệu chuẩn và gắn nhãn thật. |
| M003 | 8 | 0/80 PAUSE thừa và 0/20 bỏ PAUSE ở đối chứng dựng. Chưa thẩm định trên tập độc lập. [Đối chứng](../specs/agent/007-agent-evaluation/local-regression.md) |
| M004 | 7 | 33/33 chọn câu hoặc im lặng đúng trên mẫu. Còn đánh giá độ hữu ích, gánh nặng hỏi và hiệu quả truy hồi theo câu trên tập đủ nhãn. |
| M005 | 13 | Xem bảng trên. |
| M006 | 5 | Đã kiểm căn cứ, lưu, thu hồi và fallback của EXPLAIN giả lập. Chưa đo chất lượng hiểu của người dùng và nhà cung cấp thật. [EXPLAIN](vee-explain-acceptance.md) |
| M007 | 8 | Có đối chứng phát triển. Còn khóa tập độc lập, chấm mù, phân tích theo nhóm và kết luận phát hành. |

## Tái lập

```powershell
python -B specs/agent/validate_review.py
python -X utf8 -B -m backend.app.vee.local_evaluation
$py = 'backend/.venv/Scripts/python.exe'
& $py -m pytest -q backend/tests/test_vee_card_probes.py backend/tests/test_vee44_core.py backend/tests/test_vee_risk.py backend/tests/test_vee_local_context.py backend/tests/test_vee_sample_knowledge.py backend/tests/test_vee_published_knowledge.py backend/tests/test_vee_session_api.py backend/tests/test_vee_risk_shadow.py backend/tests/test_knowledge_workflow.py
```
