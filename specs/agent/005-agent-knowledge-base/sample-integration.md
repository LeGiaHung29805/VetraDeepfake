# Agent 005 · Tri thức mô phỏng trong Vee V2

[Phạm vi R8](release-r8.md) · [Hợp đồng phiên](../001-agent-orchestration/contracts/session-api.md) · [Ca kiểm API](../../../backend/tests/test_vee_sample_knowledge.py)

Chế độ thử dùng `TEST_R8`. Cả 40 thẻ vẫn là DRAFT. Hai thẻ K04 và K05 bị chặn theo sổ của bộ mẫu. Khi bật cả `VETRA_VEE_V2_SAMPLES=1` và `VETRA_VEE_V2_SAMPLE_KB=1`, chủ hồ sơ mới có thể dùng lời hướng dẫn Vetra biên soạn từ bộ mô phỏng. Server đối chiếu hồ sơ synthetic, hash thuộc danh sách video mẫu và ghim PostgreSQL môi trường fixture tiếng Việt. API trả nhãn mô phỏng cùng mã, phiên bản, tên và lời hướng dẫn được chọn. Sổ nguồn REFERENCE_ONLY chỉ dùng để kiểm, nên API không hiển thị trích đoạn, đường dẫn hay dữ liệu nguồn.

Phiên mới lưu digest của bản mô phỏng trong m15. Phiên cũ giữ bộ mặc định. Digest sai, cờ tắt, thiếu quyền, lỗi kho hoặc không đủ căn cứ đều dùng lời dẫn cục bộ. Hành động, P1, lựa chọn câu hỏi và ngân sách lượt hỏi giữ theo policy. Với Q15 Có, SCREEN_REQUEST và APP trên đúng phạm vi cho R08 VERIFY và cho phép K35. Nếu Q15 Không, phần trả lời không tạo tín hiệu dương. Q14 xác nhận cài ứng dụng xét K07 theo cùng quy tắc.

## Thu hồi trong phạm vi thử

Sổ `ku_revocations` dùng namespace theo tổ chức dành riêng cho Vee mẫu. Đường đọc lấy danh sách thu hồi hiện hành khi gửi một phản hồi API, kể cả đọc lại phiên đã chốt và phát lại lệnh cũ. Có thể thu hồi CARD, SOURCE hoặc RELEASE. Thu hồi nguồn ẩn mọi thẻ dùng nguồn đó. Giao diện đọc lại tối đa mỗi 5 giây khi đang hiện thẻ và tab đang mở. Nếu tab bị ẩn, nội dung phiên được dọn khỏi bộ nhớ và tra lại quyền khi mở.

Chạy lệnh trên máy cục bộ có cấu hình database Vetra. UUID dùng ở đây phải thuộc một tài khoản STAFF còn hoạt động và có quyền publisher của đúng tổ chức. Chỉ dùng target thuộc danh mục mô phỏng. Thu hồi ghi thêm sự kiện, không có thao tác hoàn tác trên cùng bản. Để diễn tập K35, dùng database test hoặc tổ chức thử riêng.

```powershell
python -m backend.app.vee.sample_knowledge_admin --test --publisher <UUID> CARD K35 SOURCE_WITHDRAWN
```

## Nghiệm thu

- API kiểm chủ hồ sơ, khách chưa đăng nhập, publisher khác tổ chức, tắt cờ, phiên cũ, hồ sơ ngoài fixture, Q15 Có/Không và Q14.
- API thử rút thẻ, nguồn và cả bản phát hành trên phiên đã chốt. Lệnh gửi lại vẫn dùng danh sách mới. P1 và R08 giữ nguyên.
- Chromium thử nhìn thấy K35 ở TEST_R8, rồi giấu thẻ theo lượt đọc khi publisher thu hồi. Bộ tĩnh R8 tiếp tục kiểm 162 ca điều kiện và 20 cặp R7/R8. Các chỉ số thực nghiệm tiếp tục ở trạng thái NOT_RUN.
