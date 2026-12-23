# Vee · Risk Policy v1.0 · Shadow cục bộ

Ngày 23/12/2026 · `feature/agent-001-risk-shadow` · [Công thức](../specs/agent/001-agent-orchestration/risk-score.md) · [Chỉ số](../specs/agent/metrics.md#risk-policy-v10) · [Phiếu JSON](vee-risk-scorecard.json) · [Chạy lại](../backend/app/vee/README.md#risk-policy-v10-trên-localhost)

**Đã đo lại sau khi tối ưu kết nối.** Xem [biên bản mới](vee-risk-p95.md) và [phiếu kết quả](vee-risk-p95-scorecard.json). Số đo bên dưới giữ làm đối chứng trước khi sửa.

## Phạm vi

Vee V2 chọn hành động bằng Rule 003. Chỉ phiên mới của mẫu cục bộ có bật cờ mới ghim VETRA_RISK_1.0. Tác vụ [Shadow](../backend/app/vee/risk_shadow.py) chạy sau khi API gửi phản hồi. [m18](../backend/migrations/versions/m18_vee_risk_shadow.py) lưu số liệu nội bộ theo hồ sơ và revision. Các phép thử dùng schema tạm trong vetra_test. Không nâng schema public, thay mô hình, bật dịch vụ ngoài hay đưa điểm lên giao diện. Điểm là mức ưu tiên cảnh báo. Đợt này chưa đánh giá xác suất gian lận hay thiệt hại thực tế.

## Kết quả theo tiêu chí

| Mã | Quan sát DEV_ONLY | Kết luận |
|---|---|---|
| M001-05 | Cả 13/13 RP cần PAUSE trên đường ứng dụng có PAUSE ngay lần đầu khi P1 còn chờ. Thử riêng lỗi bộ tính ngay lần đầu với OTP có PAUSE 1/1. Nhóm đối chứng R8 có 20/20 PAUSE. | Đạt trên từng bộ tổng hợp. Tách RP34 ở hợp đồng |
| M001-06, 07, 08 | Không có nhãn độc lập và phân xử chuyên gia. 0/80 cảnh báo nhầm trên nhóm R8 là số kiểm hồi quy | NOT_RUN cả ba trên HOLDOUT |
| M001-09 | 0/6 lần cộng trùng. H09 kiểm liên kết PAY và FIRST qua lời, thêm chữ, thêm xác nhận. Kiểm hai tab, gửi lại lệnh, giao tác vụ nền lặp | Đạt |
| M001-10 | 0/20 thay đổi khi so TEST_R7 và TEST_R8, 0/1 khi thu hồi K35, 0/2 khi EXPLAIN giả lập hoàn tất và khi rút lời giải thích | Đạt trên 23 cặp |
| M001-11 | 0/9 thay đổi P1 đã gắn. Sáu lệnh màn hình và ba lệnh OTP, gồm lỗi Shadow. Đảo P1 0,01 thành 0,99 bằng đầu vào mô phỏng cũng không làm đổi điểm | Đạt |
| M001-12 EXACTNESS | 34/34 ảnh chụp ở ứng dụng, 2/2 ca PARTIAL ở tầng hợp đồng, 14/14 luật | Đạt |
| M001-12 LATENCY_MS | P95 bộ tính 0,0029 ms trên 6.800 lượt, giới hạn 50 ms | Đạt ở cấp thành phần |

### Các ca kiểm

- [RP01–36](../specs/agent/001-agent-orchestration/samples/risk_policy.json) được [kiểm từng trường](../backend/tests/test_vee_risk.py) với luật thật, không dùng đáp án để chọn quyết định. [Đường HTTP](../backend/tests/test_vee_risk_benchmark.py) dùng hồ sơ upload mẫu, đưa dữ kiện đã gắn nhãn vào bộ tạo scope phía máy chủ. Q11 đi qua lệnh mở và trả lời của chủ hồ sơ. RP21 đưa cờ xung đột vào tầng Rule. RP28 giả định có liên kết cùng khoản từ nguồn tin cậy. Không có liên kết thì lưu riêng và đánh dấu cần rà. RP33 và RP34 lần lượt đạt 62 và 97 ở hợp đồng. Tùy chọn PARTIAL bị ẩn và API từ chối với mã 422.
- [H01, H02 và H07](../backend/tests/test_vee_risk_shadow.py) đi qua phiên, PostgreSQL và API. OTP cho 90–100 rồi 100. Xác nhận Q15 cho 45–55, Q11 DONE cho 55, sửa thành PREPARING cho 48, rút Q11 trở về 45–55. Rút yêu cầu duy nhất cho NA. Chỉ đọc revision hợp lệ, kể cả khi tác vụ của phiên bản mới bị lỗi.
- H03–06, H08–12 dùng lõi phiên và bộ chiếu dữ kiện. Kiểm 58 → 93 → 58 khi thêm rồi rút thúc ép, hai thao tác cùng việc 55 và 45, hai việc tách riêng, trích dẫn, xung đột và khử trùng. Lời và chữ là nhãn tổng hợp. Không chạy ASR/OCR thật.
- B0–B3 dùng cùng snapshot. Kiểm ngưỡng riêng trên 26 ca có đủ loại và cả hai cận của khoảng, gồm hai ca hợp đồng. 5 BASE_ONLY, 3 CONFLICT và 2 NA không vào phép so tổng điểm. Chưa có cơ sở xếp hạng trọng số theo thiệt hại.
- Kiểm thêm phiên cũ, đổi quyền, đăng xuất trước giao, tắt cờ, đọc lại, trễ revision, thiếu bảng, xóa hồ sơ, lỗi tính và khóa trường đầu vào. Tác vụ nội bộ có thể bị mất nếu tiến trình dừng. Không tự tái tạo điểm từ GET.

## Đo độ trễ

Windows, Core i5-11400H 6 nhân, 12 luồng, Python 3.12.14, tải tuần tự trên máy phát triển. Đồng hồ đơn điệu, phân vị theo thứ tự ceil(p × n). Mỗi snapshot chạy khởi động một lượt rồi đo 200 lượt. Thời gian bắt đầu khi nhận snapshot hợp lệ và kết thúc khi có kết quả trong bộ nhớ. Không tính đọc quyền, ghi PostgreSQL hoặc truyền HTTP. Không có hàng đợi riêng, lỗi hoặc timeout trong 6.800 lượt.

| Trạng thái | Lượt | P50 (ms) | P95 (ms) |
|---|---:|---:|---:|
| EXACT | 3.800 | 0,0024 | 0,0027 |
| RANGE | 1.000 | 0,0023 | 0,0027 |
| BASE_ONLY | 1.000 | 0,0025 | 0,0029 |
| CONFLICT | 600 | 0,0025 | 0,0029 |
| NA | 400 | 0,0028 | 0,0031 |
| Tổng | 6.800 | 0,0024 | 0,0029 |

Đo lại ngay trong tác vụ nền của 34 hồ sơ API có 57 lần tính gồm 34 lúc mở và 23 lần cập nhật. P50 **0,014 ms**, P95 **0,020 ms**, tối đa **0,025 ms**. Mọi lần đều có dòng tương ứng trong PostgreSQL. Số đo chỉ bao gồm phần nhận snapshot đến khi có kết quả, theo M001-12.

### M001-04 · Độ trễ đến hành động đầu tiên

Đo từ lúc nhận POST tại ASGI đến gói thân phản hồi đầu tiên. Dùng OTP mẫu 03 với căn cứ có sẵn, P1 còn PENDING. Mỗi lần mở hồ sơ mới, đảo thứ tự theo cặp, bỏ 5 cặp làm nóng cho mỗi cấu hình. Tách hai cấu hình vì chi phí kết nối khác nhau.

| Cấu hình PostgreSQL | Cặp đo | V2 P50 / P95 (ms) | Shadow P50 / P95 (ms) | Thay đổi P95 | Trần +10% |
|---|---:|---:|---:|---:|---|
| Mở kết nối mới mỗi lần như fixture NullPool | 40 | 138,990 / 238,841 | 135,661 / 278,182 | +16,47% | Vượt |
| Dùng lại kết nối với pool_pre_ping như ứng dụng local | 100 | 21,107 / 25,472 | 20,941 / 24,231 | −4,87% | Đạt |

Cả 140 cặp khớp toàn bộ phản hồi sau khi bỏ ID hồ sơ. Mỗi nhánh có 0 câu, 0 lượt EXPLAIN, một lần chiếu KB mẫu có sẵn trong V2 và PAUSE ở lần đầu. Tác vụ Shadow không thêm lượt gọi. V2 vẫn chiếu kho cục bộ trước khi gửi phản hồi. Chưa chứng minh tính độc lập với độ trễ của một kho ngoài tiến trình. Không gộp hai nhóm, không suy ra Shadow làm Vee nhanh hơn. **Chưa kết luận M001-04 đạt trên mọi cấu hình.** Cần đo lại khi có tải đồng thời và tách thời gian mở kết nối trước khi mở rộng.

### Bằng chứng tái lập

- Kiểm hồi quy `backend/.venv/Scripts/python.exe -m pytest -q backend/tests -k vee` đạt 170 ca ở lượt hồi quy, 5 ca bỏ qua do cờ trình duyệt và benchmark. Sau khi bổ sung, bộ Risk riêng đạt 55/55 gồm 44 ca lõi, 9 ca vòng đời và 2 bài tích hợp, đo tải bằng [các lệnh này](../backend/app/vee/README.md#risk-policy-v10-trên-localhost). Các lượt có ca trùng nhau.
- Mã bộ luật ENG03_44 là `1e1b9d9d4784f2273bbaa7926f0b6d60db304f840220fa3a01c87141956cd4bc`. Phiếu theo [schema 007](../specs/agent/007-agent-evaluation/contracts/scorecard.schema.json) dùng SHA-256 của nội dung chuẩn hóa xuống dòng LF, nối UTF-8 theo thứ tự risk_policy.json, benign.json, kb_pairs.json và ba tệp backend/tests/test_vee_risk*.py theo tên tăng dần. Nhóm DEV_ONLY dùng ca cố định và lặp trên cùng máy. Không đặt khoảng tin cậy quần thể.
- Mẫu 007 trong specs vẫn là khuôn trống. Phiếu riêng lưu 19 dòng theo thành phần. Bản chạy chưa phục vụ đánh giá độc lập, mở điểm cho người dùng hoặc quyết định phát hành.
