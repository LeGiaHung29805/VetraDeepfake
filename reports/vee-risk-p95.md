# Vee · Kiểm lại P95 trước tích hợp

23/12/2026 · Agent 001, OR-A26 · [Bản đầu](vee-risk-shadow.md) · [Số liệu từng cặp](vee-risk-p95.csv) · [Phiếu 007](vee-risk-p95-scorecard.json) · [Cách chạy](../backend/app/vee/README.md#đo-độ-trễ-trả-pause)

## Kết luận M001-04

P95 trả PAUSE khi bật Shadow nằm trong ngưỡng tăng tối đa 10% ở cả hai cấu hình. Cả 320 cặp có cùng phản hồi sau khi bỏ mã hồ sơ. Mỗi lần mở phiên đều trả PAUSE ngay lúc P1 đang chờ, không phát câu hỏi, không gọi EXPLAIN. V2 vẫn lấy thẻ mẫu tại chỗ một lần để giữ nội dung hiện hành. Shadow không bổ sung lượt tra. Chưa đo độ trễ khi có dịch vụ kho bên ngoài.

| Cấu hình | Cặp | V2 P50 / P95 (ms) | Shadow P50 / P95 (ms) | Chênh P95 | Trần +10% |
|---|---:|---:|---:|---:|---|
| Kết nối mới, số cũ ở 7e6a672 | 40 | 138,990 / 238,841 | 135,661 / 278,182 | +16,47% | Vượt |
| Kết nối mới, tái hiện có đo kết nối | 40 | 142,067 / 277,052 | 165,426 / 343,839 | +24,11% | Vượt |
| Kết nối mới, sau sửa | 160 | 112,279 / 227,904 | 111,797 / 223,946 | −1,74% | Đạt |
| Dùng lại kết nối, sau sửa | 160 | 21,055 / 30,397 | 20,598 / 30,728 | +1,09% | Đạt |

So với V2 cùng cấu hình, chênh lệch P95 sau sửa lần lượt là −3,958 ms và +0,331 ms. Mức dao động giữa các lượt chưa cho phép kết luận bật Shadow làm ứng dụng nhanh hơn. Mốc 10% áp dụng riêng từng cấu hình, không gộp kết quả.

## Vì sao sửa đường xác thực

Trước khi gửi gói dữ liệu đầu, Vee web lấy ba kết nối cho cổng kiểm tra hệ thống, xác thực cookie và giao dịch phiên. Giao dịch phiên còn xác thực lại bearer vừa cấp. Khi tái hiện, phần lấy kết nối dao động mạnh, trong khi P95 của phần còn lại của Shadow thấp hơn V2. Không có bằng chứng cho thấy phép cộng điểm gây ra mức tăng 16,47%.

| Lượt đo | Số lần lấy kết nối mỗi POST | P95 lấy kết nối V2 / Shadow (ms) | P95 phần còn lại V2 / Shadow (ms) |
|---|---:|---:|---:|
| Tái hiện, kết nối mới | 3 | 202,802 / 285,574 | 101,881 / 84,385 |
| Sau sửa, kết nối mới | 2 | 165,317 / 167,215 | 72,392 / 79,648 |
| Sau sửa, dùng lại kết nối | 2 | 0,866 / 0,781 | 29,835 / 29,651 |

Lấy tổng thời gian của các lần `engine.connect()` trong từng POST rồi tính phân vị. Phần còn lại bằng thời gian POST trừ tổng đó trên từng lượt. Không cộng các phân vị vì chúng có thể thuộc các lượt khác nhau.

[Phần xác thực](../backend/app/access/http.py) kiểm cookie, CSRF hoặc bearer trong cùng giao dịch với [lệnh Vee](../backend/app/vee/api.py). Cổng phục hồi vẫn tách riêng. Khóa đọc phiên đăng nhập và người dùng được giữ đến lúc kết thúc giao dịch. Đóng giao dịch trước khi gửi phản hồi. Tác vụ nền giữ token ngắn hạn rồi mở giao dịch và kiểm quyền lại. Không dùng chung kết nối giữa yêu cầu và tác vụ nền. FastAPI tối thiểu 0.121 để dùng phạm vi phụ thuộc theo hàm. Bản cài theo uv.lock vẫn là 0.168.3.

## Giao thức đo

- Trên máy Windows i5-11400H, Python 3.12.14, PostgreSQL cục bộ, mỗi nhánh dùng hồ sơ mới của video mẫu OTP 03 đã có dữ kiện minh họa. Đo tuần tự từ khi nhận POST tại ASGI đến gói thân đầu tiên. Bỏ 5 cặp làm nóng, đảo thứ tự bật và tắt trong từng cặp. Dùng đồng hồ đơn điệu và phần tử thứ ceil(0,95 × n) của dãy tăng dần. V2 là cùng bản mã với cờ Shadow tắt.
- Cả hai lượt có đo kết nối đều dùng pool riêng cho đăng ký, tạo dữ liệu thử và dọn hồ sơ ngoài phép đo. Ứng dụng nhận POST và tác vụ nền dùng đúng cấu hình của lượt đó, gồm NullPool khi mở kết nối mới. Tệp CSV có 40 cặp `before-pause` từ bản chạy gốc kèm bộ đo, 160 cặp `pause` và 160 cặp `pooled` sau sửa. Mỗi cặp có hai dòng. Số cũ +16,47% chỉ có trong biên bản gốc.
- [Bài đo](../backend/tests/test_vee_risk_benchmark.py) kiểm cả số lần lấy kết nối, P95, phản hồi, số lượt KB và EXPLAIN, số bản ghi Shadow. [Kiểm giao dịch](../backend/tests/test_vee_risk_shadow.py) bao gồm thất bại khi commit, thử lại lệnh, cookie kèm Authorization, CSRF sai, đăng xuất, sai quyền và kết nối đóng trước khi chạy tác vụ nền.
- Dữ liệu tổng hợp dùng cho hồi quy. Các phép đo không đại diện tải nhiều người dùng, môi trường triển khai thật hoặc đánh giá độc lập.

## Evaluation Metrics của Agent 001

| Mã | Kết quả cục bộ | Phạm vi |
|---|---|---|
| M001-01 | 0/3 đặt chỗ sai, 0/1 đặt trùng | EXPLAIN giả lập. Thiếu opt-in, chưa xác nhận, có K35 và ca hai tab chốt đồng thời |
| M001-02 | 3/6 hồ sơ không gửi, 3/6 gửi một lượt giả lập, 1/6 dùng kết quả | Ba ca không đủ điều kiện ở trên và ba ca hợp lệ gồm thành công, sai căn cứ và timeout. Không gọi nhà cung cấp ngoài |
| M001-03 | 0/3 dùng revision cũ, 0/2 dùng nguồn bị thu hồi, 0/3 trả kết quả sai quyền | EX-12, EX-11 và EX-13. Kiểm đăng xuất, hết hạn và xóa hồ sơ |
| M001-04 | Cả hai cấu hình đạt ngưỡng thay đổi P95 | 160 cặp cho từng cấu hình, xem bảng trên |
| M001-05 | PAUSE ngay 13/13 RP bắt buộc qua HTTP, 1/1 lỗi tính khi P1 chờ và 20/20 đối chứng R8 | Tách các nhóm. RP34 chỉ ở hợp đồng |
| M001-06–08 | NOT_RUN | Giữ riêng đánh giá độc lập |
| M001-09 | 0/6 cộng trùng | Ba tập nguồn ở H09, hai tab, phát lại lệnh, giao tác vụ lặp |
| M001-10 | 0/23 thay đổi | 20 cặp thẻ, một lần thu hồi K35 và hai thay đổi EXPLAIN |
| M001-11 | 0/9 thay đổi P1 đã gắn | Sáu lệnh về màn hình và ba lệnh OTP |
| M001-12 | 34/34 đúng qua HTTP với scope mẫu và 2/2 đúng ở hợp đồng | RP01–36, 14 luật. API từ chối PARTIAL. H01–12 vẫn kiểm ở lõi và API |
| M001-12 | 57 lần trong tác vụ nền, P50 0,014 ms, P95 **0,022 ms**, tối đa 0,030 ms | 34 ảnh khi mở và 23 lần trả lời Q11. Thời gian từ snapshot hợp lệ đến kết quả bộ tính. Trần 50 ms |

### Thời gian bộ tính trên 200 vòng lặp

| Nhóm | Lượt | P50 (ms) | P95 (ms) |
|---|---:|---:|---:|
| EXACT | 3.800 | 0,0027 | 0,0052 |
| RANGE | 1.000 | 0,0027 | 0,0051 |
| BASE_ONLY | 1.000 | 0,0028 | 0,0055 |
| CONFLICT | 600 | 0,0029 | 0,0057 |
| NA | 400 | 0,0031 | 0,0062 |
| Tổng | 6.800 | 0,0028 | 0,0054 |

Không có lỗi hay timeout khi tính trên tập đo. Số đo này loại thời gian tạo snapshot, lấy kết nối và ghi PostgreSQL. Không có hàng đợi riêng cho phần tính. Kiểm tình huống lỗi, thiếu bảng, chặn phiên cũ và rút dữ kiện thuộc tập kiểm riêng.

[Phiếu kết quả](vee-risk-p95-scorecard.json) giữ các mẫu số và nhóm riêng. SHA-256 của manifest lấy trên UTF-8, xuống dòng LF, nối lần lượt risk_policy.json, benign.json, kb_pairs.json trong specs, ba tệp backend/tests/test_vee_risk*.py theo tên tăng dần, test_vee_explain.py, test_vee_explain_acceptance.py và reports/vee-risk-p95.csv. Không tính khoảng tin cậy quần thể trên kịch bản tổng hợp lặp lại.

## Kiểm hồi quy

Đạt 189/189 bài trong lượt kiểm phiên Vee, EXPLAIN giả lập, danh tính, quyền và hợp đồng API. Hai bài đo PAUSE được chạy riêng. Kiểm tĩnh đạt 46 cặp schema, 1.471 dòng, 73 mã chỉ số. Ruff, kiểm khóa phụ thuộc, kiểm 42 tệp gốc, biên dịch Python, kiểm kiểu và build frontend đều đạt.

```powershell
backend/.venv/Scripts/python.exe -m pytest -q --tb=short -s backend/tests/test_vee_risk.py backend/tests/test_vee_risk_shadow.py backend/tests/test_vee_risk_benchmark.py::test_scoped_rp_http_storage backend/tests/test_vee_session_api.py backend/tests/test_vee_protocol.py backend/tests/test_vee_explain.py backend/tests/test_vee_local_context.py backend/tests/test_vee_published_knowledge.py backend/tests/test_vee_sample_knowledge.py backend/tests/test_vee44_core.py backend/tests/test_identity_consent.py tests/contracts backend/tests/test_vee_explain_acceptance.py
```

Bản gốc đối chiếu ở `7e6a672`, bản tối ưu ở `fix/agent-001-risk-p95`. Cờ Shadow giữ mặc định tắt. Không nâng schema public, thay đổi ML/DL hoặc chạy đánh giá độc lập.
