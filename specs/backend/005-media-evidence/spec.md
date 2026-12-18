# backend/005 · Bằng chứng hình, tiếng và lời thoại

18/12/2026 · TESTED_SYNTHETIC · P0 cho manifest và xem tại máy · [Kế hoạch](plan.md) · [Công việc](tasks.md)

## User Scenarios & Testing

### US1 · P0

Chủ hồ sơ nghe lại đúng đoạn hoặc biết lý do thiếu kênh. Chuyên viên được phép đọc đúng phần được giao.

Kiểm độc lập với hai tài khoản A và B trên cùng tình huống. A là chủ, B không có quyền. Đổi vai hoặc mất quyền khi đang xem phải đóng chi tiết cũ.

## Requirements

- FR-01 · Giữ liên kết digest giữa video, timeline, Grad-CAM, dạng sóng, transcript và phân đoạn. Kiểm quyền metadata. Đọc byte từ xa thuộc FR-04. Từ chối khi không cùng nguồn hoặc ngoài thời lượng.
- FR-02 · Kiểm quyền theo hồ sơ và phân công trước khi trả manifest, bản đồ, lời trích, ảnh thu nhỏ khi đường tương ứng được bật. Thiếu bằng chứng thì trả mã lý do.

## Key Entities

Thông tin luồng, tài sản, đoạn bằng chứng, căn cứ thời gian và giới hạn kênh.

## Success Criteria

- SC-01 · Bản đồ khung đỉnh chỉ hiện tại 2000 ms của probe. Ca không tiếng trả trạng thái thiếu. Tua tới 6000 ms trên clip 5000 ms bị từ chối. Mất quyền không để lộ ảnh thu nhỏ.
- SC-02 · Không lộ dữ liệu cho B trong các ca đọc, quay lại trang hoặc dùng mã đã bị thu hồi. Quyền training không cho xem bằng chứng.

## Điều kiện tích hợp

Dựa trên kết quả của 001, quyền của 004 và hợp đồng frontend/002–003. Đối chiếu ca dựng trước khi bật tệp thật.

[Hợp đồng 004–008](../contracts-v2.md) · [Ca nghiệm thu](../contract-tests.md)

## US2 · Đọc đúng đoạn khi kênh hoặc tệp bị thiếu (P0 và phần đọc từ xa hoãn)

Chủ hồ sơ cần phân biệt bằng chứng đo trực tiếp, đoạn lời thoại và chi tiết minh họa khi mất một kênh.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-03 | Mọi đoạn có xuất xứ, giới hạn và căn cứ thời gian. Lời nhập không mốc không có nút tua. Không gắn ảnh khuôn mặt của clip khác cho đoạn bị thiếu. | SC-03 · Đoạn kết thúc đúng thời lượng hợp lệ. Đảo hai mốc, vượt 1 ms, sai digest hoặc ảnh giải thích thiếu lớp đích bị từ chối. Khi sync không đo được không hiện kết luận lệch. |
| FR-04 | Khi bật đọc từ xa, phân biệt tài sản hết hạn với hồ sơ đã xóa. Kiểm quyền trước trả thông tin kích thước hoặc byte. | SC-04 · Chủ đọc tệp hết hạn nhận 410 trong khi người ngoài nhận 404. Đọc một byte đầu trả 206, ngoài tệp 416. Sau rút quyền không cấp thêm byte. |

Đối chiếu EV01–04, A06, DB09 trong [bộ gốc](../../../tests/README.md), [ma trận dịch vụ](../contract-tests.md) và [ca nền](../009-backend-foundation/quickstart.md). Xem [kế hoạch](plan.md) và [task](tasks.md).

## US3 · Tua đúng căn cứ giữa các màn hình (P0)

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-05 | Dùng một nguồn mốc thời gian cho bằng chứng, xác minh và phản hồi. Tách đoạn minh họa khỏi mốc đo. | SC-05 · Mẫu 01, 03, 10, 14 dùng [6000,12000) ms. Mẫu 02 dùng [0,6000) ms. Mẫu 08 không tạo đoạn giả. Đổi video sai hash hoặc tráo evidence_id đều bị chặn. |
| FR-06 | Bằng chứng đo thật phải truy về kết quả 010 và đúng bản mô hình. | SC-06 · Đối chiếu clip ngoài train. Mốc hình khớp khung đã chấm, đoạn âm khớp cửa sổ đã đo. Nếu thiếu phép đo, chỉ trả lý do. Không sao chép Grad-CAM của probe. |
