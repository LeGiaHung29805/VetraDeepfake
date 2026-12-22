# Agent 005 · Tri thức mô phỏng trong Vee V2

[Phạm vi R8](release-r8.md) · [Hợp đồng phiên](../001-agent-orchestration/contracts/session-api.md) · [Ca kiểm API](../../../backend/tests/test_vee_sample_knowledge.py)

Chế độ thử dùng `TEST_R8`. Cả 40 thẻ vẫn là DRAFT. Hai thẻ K04 và K05 bị chặn theo sổ của bộ mẫu. Khi bật cả `VETRA_VEE_V2_SAMPLES=1` và `VETRA_VEE_V2_SAMPLE_KB=1`, chủ hồ sơ mới có thể dùng lời hướng dẫn Vetra biên soạn từ bộ mô phỏng. Server đối chiếu hồ sơ synthetic, hash thuộc danh sách video mẫu và ghim PostgreSQL môi trường fixture tiếng Việt. API trả nhãn mô phỏng cùng mã, phiên bản, tên và lời hướng dẫn được chọn. Sổ nguồn REFERENCE_ONLY cung cấp tên và đường dẫn HTTPS do Vetra ghi sẵn để mở bài gốc khi người dùng bấm. API không lấy văn bản, ảnh hoặc dữ liệu nhúng từ trang nguồn. Chạy demo local không cần biên nhận nguồn, duyệt hay kích hoạt release.

Phiên mới lưu digest của bản mô phỏng trong m15. Phiên cũ giữ bộ mặc định. Digest sai, cờ tắt, hồ sơ ngoài phạm vi mẫu, lỗi kho hoặc không đủ căn cứ đều dùng lời dẫn cục bộ. Hành động, P1, lựa chọn câu hỏi và ngân sách lượt hỏi giữ theo policy. Với Q15 Có, SCREEN_REQUEST và APP trên đúng phạm vi cho R08 VERIFY và cho phép K35. Nếu Q15 Không, phần trả lời không tạo tín hiệu dương. Q14 xác nhận cài ứng dụng xét K07 theo cùng quy tắc.

## Tình huống chia sẻ màn hình

| Thẻ | Tình huống và lời dẫn Vetra biên soạn | Trang gốc để đối chiếu |
|---|---|---|
| K35 | Có người yêu cầu chia sẻ màn hình, chưa xác nhận đã chia sẻ. Hoãn chia sẻ và liên hệ dịch vụ qua kênh chính thức. | [D02 · FCA](https://www.fca.org.uk/consumers/screen-sharing-scams), [D03 · ASD](https://www.cyber.gov.au/alert/australian-businesses-targeted-with-fake-it-support-calls), [US06 · FTC](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams) |
| K39 | Người dùng xác nhận đã chia sẻ theo cùng yêu cầu. Dừng nếu phiên còn mở, kiểm tra thông tin có thể đã hiện và liên hệ dịch vụ nếu cần. | [D02 · FCA](https://www.fca.org.uk/consumers/screen-sharing-scams), [US02 · FTC](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed), [US06 · FTC](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams) |

## Thu hồi trong phạm vi thử

Sổ `ku_revocations` dùng namespace theo tổ chức dành riêng cho Vee mẫu. Đường đọc lấy danh sách thu hồi hiện hành khi gửi một phản hồi API, kể cả đọc lại phiên đã chốt và phát lại lệnh cũ. Có thể thu hồi CARD, SOURCE hoặc RELEASE. Thu hồi nguồn ẩn mọi thẻ dùng nguồn đó và toàn bộ link đi cùng thẻ. Giao diện đọc lại tối đa mỗi 5 giây khi đang hiện thẻ và tab đang mở. Nếu tab bị ẩn, nội dung phiên được dọn khỏi bộ nhớ và tra lại quyền khi mở.

Chạy lệnh trên máy cục bộ có cấu hình database Vetra. UUID dùng ở đây phải thuộc một tài khoản STAFF còn hoạt động và có quyền publisher của đúng tổ chức. Chỉ dùng target thuộc danh mục mô phỏng. Thu hồi ghi thêm sự kiện, không có thao tác hoàn tác trên cùng bản. Để diễn tập K35, dùng database test hoặc tổ chức thử riêng.

```powershell
python -m backend.app.vee.sample_knowledge_admin --test --publisher <UUID> CARD K35 SOURCE_WITHDRAWN
```

## Nghiệm thu

- API kiểm chủ hồ sơ, khách chưa đăng nhập, publisher khác tổ chức, tắt cờ, phiên cũ, hồ sơ ngoài fixture, Q15 Có/Không và Q14.
- API thử rút thẻ, nguồn và cả bản phát hành trên phiên đã chốt. Lệnh gửi lại vẫn dùng danh sách mới. P1 và R08 giữ nguyên.
- Chromium kiểm Q15 Có → K35 và Q11 Đã thực hiện xong → K39, đúng ba link theo từng thẻ. Sau khi chốt và thu hồi, lượt đọc kế tiếp ẩn cả thẻ và link, giữ R08 VERIFY và P1 mẫu 79%. Ngưỡng local là 2/2 ca chọn đúng thẻ, 6/6 link đúng theo từng thẻ, 0 thẻ hoặc link còn hiện sau thu hồi.
- Lượt đối chiếu 22/12/2026 đạt 18 ca hồi quy API, hợp đồng và Chromium. Preview localhost kiểm 2/2 thẻ, 6/6 link và đọc lại phiên đã chốt. Chromium trên schema thử kiểm 0 thẻ và 0 link còn hiện sau thu hồi.
- Bộ tĩnh R8 tiếp tục kiểm 162 ca điều kiện và 20 cặp R7/R8. Các chỉ số thực nghiệm tiếp tục ở trạng thái NOT_RUN.
