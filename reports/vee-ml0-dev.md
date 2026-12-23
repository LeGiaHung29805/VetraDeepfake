# Vee 002 · Đối chiếu N1–N3 ngày 24/12/2026

**Đạt các ngưỡng đã kiểm trên mẫu ML0**. Trong [20 chỉ số M002](../specs/agent/metrics.md#m002), 12 đạt trên mẫu, 2 có bằng chứng một phần, 6 chưa đo được. Nghiệm thu độc lập vẫn `NOT_RUN`. Chưa có kết quả trên video thật.

[Đầu ra, số đếm và mã băm](vee-ml0-dev.json) · [45 ca có nhãn](../backend/tests/ml0_cases.py) · [Bộ chấm](../backend/tests/ml0_evaluation.py) · [Kiểm thử tích hợp](../backend/tests/test_vee_ml0.py)

## Phạm vi phép đo

Chạy cục bộ từ nền `f9b21e0` với `ML0_VI_1`, cùng luật ENG03_44 cho hai lượt. Lượt A dùng mã chuẩn và kiểm với luật kỳ vọng. Lượt B chỉ đưa câu tiếng Việt cùng ID đoạn và nguồn MANUAL vào bộ trích. Vị trí việc là thứ tự trong đoạn. Đối chiếu sự kiện một-một theo mã, thao tác, vai, đích, việc, nguồn, ID bằng chứng và khoảng thời gian. Kiểm riêng phiên bản, trạng thái, cực tính và ID sự kiện. Với đầu vào tự khai, chỉ dùng lựa chọn được phép của câu hỏi đã cấp.

Đây là ca dựng công khai đã xem khi chỉnh luật. Bộ 007 đo hành động trên 100 văn bản, không dùng để suy nhãn sự kiện còn thiếu. Hai tập có thể trùng mẫu câu. Không cộng mẫu số hay tính khoảng tin cậy cho quần thể khi thiếu nhóm video hoặc người nói độc lập. Thử cố ý đảo cực tính và bỏ sự kiện dương cho thấy bộ chấm phát hiện cả hai chiều sai PAUSE.

| Mã | Kết quả trên mẫu | Điều kiện |
|---|---|---|
| M002-02 | 0/6 cặp sai vai, người nhận hoặc phạm vi | 0 lỗi |
| M002-03 | 50/50 sự kiện truy được nguồn, 4/4 lần sửa hoặc rút đúng | 100% cả hai |
| M002-04 | 0/12 đầu vào lỗi phát sự kiện, 6 mỗi kênh mô phỏng | 0 lỗi |
| M002-05 | Precision 30/30 = 100% | ≥ 95% |
| M002-06 | Recall 30/30 = 100% | ≥ 90% |
| M002-07 | Đúng cực tính 50/50 = 100% | ≥ 95% |
| M002-08 | 0/9 phủ định thành dương | ≤ 2% và 0 lỗi bắt buộc |
| M002-09 | 0/8 trích dẫn thành dương | ≤ 2% và 0 lỗi bắt buộc |
| M002-12 | 0/39 câu có ý bị bỏ toàn bộ. 45/45 có lời nhập, 6 câu không có sự kiện chuẩn | Một phần, chưa khóa ngưỡng |
| M002-13 | 0 lần đặt lượt EXPLAIN, 0 kết nối mạng trong phép đo | 0 gọi LLM |
| M002-14 | 0/13 lần chấp nhận sai nguồn | 0 lỗi |
| M002-16 | 0/2 nhóm bản sao bị đếm sai, giữ cả hai ID | 0 lỗi |
| M002-18 | 0/45 và 0/100 hành động sai. Tập 007 bỏ sót 0/20 PAUSE, phát thừa 0/80 | 0 lỗi bắt buộc |

## Theo nguồn và giới hạn

- **MANUAL** có 30 dương đúng gồm PAY 11, PRESS 7, APP 5, AUTH 2, FIRST 2 và lần lượt 1 DISCLOSE, RECOVER, REPOST. Không có dương thừa hoặc thiếu. Phân vai chỉ được kiểm trên cách gọi đơn giản và bí danh một chữ cái. Không ghép qua hai đoạn độc lập. Câu thiếu dấu, lời chồng, tên tự do, phủ định xa và nhiều yêu cầu lồng nhau cần kiểm riêng.
- **ASR và OCR** chỉ có văn bản mô phỏng. Mỗi kênh kiểm sáu lỗi gồm chưa được duyệt, rỗng, thiếu một mốc, mốc âm, vượt thời lượng và khoảng rỗng. Kiểm một nhóm sao chép mỗi chiều. Việc kiểm quyền, chất lượng và gắn đúng media thuộc adapter nguồn. Cả ba nguồn văn bản bị chặn với MISMATCH, DUBBED, UNVERIFIED_ORIGIN và SYNC.
- **Chat** có một phép thử sai nguồn bổ sung. Kiểm Q01, Q13, Q14 và Q15 với UNKNOWN, xác nhận và rút. Mã chờ không tự tạo quyết định dương.
- **SELF_REPORT** thử Q04 theo thứ tự UNKNOWN → YES → NO → YES → rút. Hành động tương ứng VERIFY → PAUSE → VERIFY → PAUSE → VERIFY. Không còn MISMATCH sau rút và PAY độc lập vẫn còn. Kiểm HTTP riêng trên cơ sở dữ liệu thử với đầu vào ML0 được đưa vào đầu phiên tại điểm khởi tạo. So toàn bộ P1 đã gắn tại năm trạng thái, 0/4 lần thay đổi P1, không có diễn giải. API minh họa chỉ chạy bộ trích trên đoạn OTP đã kiểm nguồn. Chưa mở API nhập transcript tùy ý.
- **Đối chiếu EE1 cũ** khớp 74/80 câu trọng tâm thuộc 8 mã quan sát được. Sáu ca APP khác nhãn cũ gồm EX_APP_2, 3, 5, 7, 8, 9. Mở, bấm liên kết hoặc tải phần mềm chưa đủ để kết luận có yêu cầu cài hay chia sẻ màn hình theo 003. Giữ nguyên mẫu cũ. Tách 30 câu thuộc ba mã chỉ tự khai. Tỉ lệ này không dùng thay macro F1 của 55 lớp.

**Chưa kết luận** M002-01 thiếu dự đoán độc lập đủ lớp, 10/11 thiếu bản chuẩn và kênh thật, 15 thiếu phép đo SYNC, 17 thiếu xác suất hiệu chỉnh, 20 thiếu hai người gán nhãn. M002-19 mới có kiểm kho mẫu. Cần khóa bộ kiểm riêng, chọn ngưỡng độ phủ và giải quyết khác biệt APP trước khi đo mở rộng.

## Tái lập

Dùng môi trường kiểm thử backend tại gốc repo. Ca HTTP cần PostgreSQL thử của dự án. Bộ chấm in JSON ra stdout và kiểm thử đối chiếu với tệp đã ghim.

```powershell
python -X utf8 -B -m backend.tests.ml0_evaluation
python -X utf8 -B -m pytest -q backend/tests/test_vee_ml0.py
```
