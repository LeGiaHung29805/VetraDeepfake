# Hợp đồng giữa worker và bộ suy luận

[001](../../001-analysis-api/spec.md) cung cấp tham chiếu đọc tệp riêng của một hồ sơ, SHA-256, hạn xử lý và [Job.pin](../data-model.md). Worker kiểm quyền, giải mã trong giới hạn rồi chuyển dữ liệu và gói đã kiểm cho bộ suy luận. Không chuyển hội thoại, danh tính, quyết định hoặc quyền góp mã. Không nhận đường dẫn, điểm hay gói do client chọn.

## Từ tín hiệu tới Technical v4.4

| Kênh dùng được | mode | status | strategy | p1 | fusion |
|---|---|---|---|---|---|
| Hình và tiếng | B3 | OK hoặc DEGRADED có lý do theo gói | M3 hoặc M4 đã ghim | Xác suất OR đã hiệu chuẩn | LOGISTIC cho M3 hoặc GATED cho M4 |
| Hình | B1 | DEGRADED | M1 | null trong bản đầu | Bỏ trường |
| Tiếng | B2 | DEGRADED | M2 | null trong bản đầu | Bỏ trường |
| Không có | NONE | ABSTAIN | null | null | Bỏ trường |

- Cả bốn dòng là job COMPLETED. `category=null` vì chưa có đầu bốn lớp được duyệt. B1/B2 ghi lý do mất kênh và giới hạn hiệu chuẩn. NONE vẫn có thể mở xác minh khi 002 hỗ trợ bản ghim. Thiếu calibration bắt buộc của B3 là lỗi gói.
- [ENG03 v4.4](../../../../contracts/ENG03_OpenAPI_v4.4.json) dùng `technical.p1` từ score. Branch43 có channel VISUAL/AUDIO, model_version, quality, status, reason. Chỉ thêm experiment thuộc enum. Fusion43 có temperature, g=null cho M3 hoặc giá trị cổng trong [0,1] cho M4, sync_valid=false với gói chưa đo đồng bộ. Không đưa logit, ngưỡng hay đường dẫn vào schema đóng.
- Nội bộ lưu logit cùng chiều tăng về giả, chất lượng và bản ghim. Nếu có ngưỡng được duyệt, so P1 chưa làm tròn bằng phép ≥. Điểm kỹ thuật không chọn hành động trong 002. Bằng chứng đi theo [005](../../005-media-evidence/plan.md).
- Trước nhận việc, thiếu gói hoặc tài nguyên bắt buộc trả 503, hàng đầy trả 429. Sau tiếp nhận, lỗi giải mã, quá hạn, thiếu bộ nhớ hoặc sai đầu ra kết thúc FAILED kèm mã sau chính sách thử lại. Không tạo P1 hoặc mở phiên. Khi bị xóa, hủy việc chưa xong và khóa đọc theo 009. Không chuyển sang điểm mẫu.
