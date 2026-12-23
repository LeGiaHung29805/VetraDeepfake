# Vee · Nghiệm thu cục bộ trên dữ liệu dựng

[Tiêu chí đánh giá](../metrics.md) · [Bộ 100 tình huống](benign.md) · [33 ca theo phạm vi](../acceptance44.md) · [Quy trình khóa tập độc lập](independent.md)

Chạy từ gốc repository với bộ ghim hiện hành.

```powershell
python -X utf8 -B -m backend.app.vee.local_evaluation
```

Báo cáo JSON ghi hash bộ cấu hình, ma trận dự đoán, mẫu số, mã ca sai, câu hỏi và đối chứng kho tri thức. Hash bộ ghim ở lượt nghiệm thu là `1e1b9d9d4784f2273bbaa7926f0b6d60db304f840220fa3a01c87141956cd4bc`. Các đầu vào đã được tác giả gắn nhãn theo hợp đồng. Mọi số dưới đây dùng để kiểm hồi quy trên dữ liệu dựng.

## T003-3 và T003-4 · Cùng 100 tình huống và nhãn

Cả ba vế giữ nguyên dữ kiện, nhóm, phạm vi việc và thứ tự chọn. Đối chứng siết nâng mọi VERIFY lên PAUSE. Đối chứng nới hạ PAUSE xuống VERIFY khi thiếu AUTH dương.

| Chính sách | PAUSE thừa / ca không cần PAUSE | Bỏ PAUSE / ca cần PAUSE | Macro F1 |
|---|---:|---:|---:|
| ENG03_44 | 0/80 | 0/20 | 1,0000 |
| Siết mọi VERIFY | 28/80 | 0/20 | 0,6471 |
| PAUSE chỉ khi AUTH | 0/80 | 13/20 | 0,8325 |

20 họ có 4 ca hợp lệ và 1 ca đối chứng rủi ro. Những biến thể trong cùng họ phụ thuộc nhau. Phiên bản hiện hành khớp 28 VERIFY, 40 NO_MATCH, 12 INSUFFICIENT và 20 PAUSE trên dữ kiện đã gắn nhãn. Kết quả không dùng để ước lượng tỷ lệ ngoài thực tế.

## T004-4 · Chọn câu và im lặng

33 ca ENG03_44 có 15 kỳ vọng hỏi và 18 kỳ vọng im lặng. Cả 33 khớp bộ chọn, với 0 câu thừa, 0 cơ hội bị bỏ và 0 câu sai trên bộ này. Bộ kiểm cũ vẫn chạy riêng 49 đường đi QB-C.2. So QB-B với ENG03_44 cần ánh xạ ngữ nghĩa của câu, ngữ cảnh và nhãn cơ hội hỏi trên cùng ca. Kết quả đó giữ NOT_RUN.

## T005-4 và T006-4 · Ảnh hưởng của thẻ và phản hồi cục bộ

| Phép so | TEST_R7 | TEST_R8 |
|---|---:|---:|
| Có thẻ trên bộ 20 cặp cùng đầu vào | 8/20 | 16/20 |
| Đổi hành động chỉ do thẻ | 0/20 | 0/20 |

Bản HTTP thử Q15 Có cho K35. Mở Q11, xác nhận đã chia sẻ cho K39. Khi sửa tiến độ về chưa thực hiện, thẻ trở lại K35. Khi sửa Q15 thành Không hoặc rút căn cứ, thẻ phụ thuộc biến mất. Câu tự mở dùng 0 lượt chủ động. P1 và phiên bản kỹ thuật được kiểm qua các lần chốt, mở lại và chỉnh sửa. Q07 chỉ thêm gợi ý về nguồn còn xem được. Trong ca PAUSE, Q11 giúp chuyển lời dẫn sau sự cố mà vẫn giữ PAUSE.

## Phần cần bằng chứng khác

Các phép đo đọc hiểu với người dùng, so V3, ASR/OCR và đánh giá độc lập giữ NOT_RUN. Các tệp scorecard chính giữ nguyên. Chỉ chọn phiên bản triển khai thật sau khi có dữ liệu được cấp quyền và phép đo phù hợp.

<a id="pause-kb"></a>

## 23/12/2026 · M001-04 và OR-A01 trước khi sửa

**[Đã sửa và kiểm lại trên mẫu](../../../reports/vee-early-pause.md)**. Giữ ca dưới đây để đối chiếu mã cũ.

Trên `7f09551`, [đường tạo phản hồi](../../../backend/app/vee/service.py) trong `_view` đã có quyết định từ `current.result` nhưng còn gọi `sample_reader()` trước khi dựng `VeeSessionView`. [Phép đo P95](../../../reports/vee-risk-p95.md) đạt mức tăng tối đa cho phép trên hai cấu hình. Cả hai vế của phép đo đó đều có thể chờ cùng một lần tra kho.

**Cách tái hiện ở HTTP** trên schema PostgreSQL thử riêng, dùng [fixture OTP khi P1 chờ](../../../backend/tests/test_vee_risk_shadow.py) và [hàm mở phiên](../../../backend/tests/test_vee_session_api.py).

1. Bật VETRA_VEE_V2_SAMPLES và VETRA_VEE_V2_SAMPLE_KB. Tạo hồ sơ mẫu `03-voice.mp4`. Ghi `evidence(c, rid, row.source_sha256)` như trong `test_failed_first_snapshot_with_pending_p1`, chưa chạy worker. Chỉ tải tệp lên mà chưa có căn cứ thì nhận INSUFFICIENT và không được dùng làm ca dương.
2. Bọc `sample_knowledge.projection` bằng hai sự kiện đồng bộ. Khi vào hàm với kho bật và có bản ghim, báo đã vào rồi chờ mở khóa trước khi gọi hàm gốc. Gọi `open_session` ở luồng khác. Kiểm phản hồi sau 500 ms kể từ lúc vào hàm, luôn mở khóa trong `finally`.
3. Cả hai lần có căn cứ đều chưa trả khi giữ kho. Sau mở khóa trả HTTP 200, PAUSE, P1 PENDING và không có câu hỏi. Đây là kiểm thứ tự, 500 ms chỉ là thời gian giữ giả lập. Không dùng hai lượt này để tính P95 hoặc kết luận về mạng hay UI.
4. Khi kiểm [T001-5/6](../001-agent-orchestration/tasks.md#or-a01), xác nhận API trả PAUSE trước khi cho phép tra xong hoặc bỏ qua tra lần đầu. Kiểm thêm lúc UI thật sự hiển thị, kho lỗi và quyền bị rút.

## 23/12/2026 · Điểm đo của phiên và bản kho

Hai lượt phát lại chuẩn cho cùng kết quả và cùng [manifest T007-4](../../../reports/vee-007-labeled-context.md). Trên 33 ca R7, 3 ca đã PAUSE trước câu trả lời. NAME, NAME_EXTRA, INSTALL_PRESS và SCREEN_PRESS chuyển từ VERIFY sang PAUSE sau trả lời. Cả 7 ca đều đúng ở bước cuối. Phải có nhãn mốc đầu đủ căn cứ để xác định trễ. NAME_LIMIT đã dùng 3 lượt trước khi phát lại, nên số câu mới ở bước đầu không phản ánh gánh nặng cả phiên.

**Thăm dò riêng** bằng cách đổi bản kho trên bản sao trong bộ nhớ. Giữ nguyên câu hỏi, phạm vi và luật cùng hành động cuối ở 33 ca. SCREEN, SCREEN_PRESS, SCREEN_BANK, SCREEN_OTHER_DENIED, SCREEN_KNOWN và NO_SAME_SCOPE chuyển từ không có thẻ sang [K35](../005-agent-knowledge-base/catalog.md#k35--yêu-cầu-chia-sẻ-màn-hình). [Schema gốc](contracts/scopes44.schema.json) cố định TEST_R7. Sáu chênh lệch này chưa có nhãn R8 độc lập. Không tính thành lỗi, điểm truy hồi hoặc thay đổi manifest chuẩn.

Chạy đoạn Python sau tại gốc dự án để đối chiếu hai bản trong bộ nhớ.

```python
from backend.app.vee.local_evaluation import MODULE, context_comparison, load_bundle, read_rows
rows = read_rows(MODULE, "scopes44")
assert {x["release"] for x in rows} == {"TEST_R7"}
bundle = load_bundle()
_, r7 = context_comparison(bundle, rows)
_, r8 = context_comparison(bundle, [dict(x, release="TEST_R8") for x in rows])
assert len(r7["cases"]) == len(r8["cases"]) == 33
for a, b in zip(r7["cases"], r8["cases"], strict=True):
    assert all(a[k] == b[k] for k in ("id", "question", "question_scope"))
    assert all(a["after"][k] == b["after"][k] for k in ("action", "rule"))
    if a["before"]["action"] != "PAUSE" and a["after"]["action"] == "PAUSE":
        print("PAUSE", a["id"])
    if a["after"]["card"] != b["after"]["card"]:
        print("KB", a["id"], a["after"]["card"], b["after"]["card"])
```
