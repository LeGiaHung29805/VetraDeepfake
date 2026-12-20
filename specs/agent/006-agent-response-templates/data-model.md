# Vee · Module 006 · Dữ liệu và ràng buộc

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m006)

[templates · 22 dòng](samples/templates.json) · [Schema](contracts/templates.schema.json)

## Quy tắc hiển thị

`action` giới hạn mẫu theo quyết định đã có. Dấu * dành cho thông báo phụ. `requires` là phép AND trên mã có nguồn và sự kiện giao diện. `slots` phải trùng chính xác tên biến trong `text`. `fallback` trỏ mẫu cơ bản cùng hành động, OMIT nếu có thể bỏ thông báo phụ, null tại mẫu cơ bản. Từ chối vòng lặp và mã lạ.

| Nhóm | Mã | Điều kiện |
|---|---|---|
| Nền | BASE_PAUSE, BASE_VERIFY, BASE_INSUFFICIENT, BASE_NO_MATCH | Luôn sẵn tiếng Việt cục bộ khi còn quyền |
| Cụ thể | AUTH_NOW, PAY_NOW, PAY_CHECK, SOURCE_CHECK | Lần lượt theo AUTH, PAY+PRESS, PAY hoặc CONFLICT và hành động của mẫu |
| Giới hạn | LIMIT_SYNC, ABSENT | Phép đo và xác nhận hợp lệ, hoặc thiếu kênh |
| Thao tác | PROPOSE, ACCEPT, DECLINE, RETRACT, UNCLEAR, SECRET, STOP, CHANGE | Chỉ phản hồi lệnh thực tế hoặc lỗi nhập đã kiểm |
| Vòng đời | WITHDRAWN, TIMEOUT, RELOAD, FINAL | Nguồn bị rút, hết giờ, lệch phiên, chốt thành công |

1. Kiểm quyền trước khi dựng. Không hiển thị bản cũ nếu đã mất quyền. Chọn đúng một mẫu nền hoặc một mẫu cụ thể cùng hành động. PAUSE ưu tiên AUTH_NOW rồi PAY_NOW. VERIFY ưu tiên SOURCE_CHECK khi xung đột rồi PAY_CHECK. Luôn hiện cảnh báo trước mọi lời giải thích hoặc yêu cầu xác nhận.
2. Chỉ thêm thông báo có căn cứ hiện hành. Mã SOURCE_CHECK ở đây là ID mẫu, độc lập với cờ xét Q07/Q08. `MISSING_CHANNEL` do lớp hiển thị ánh xạ từ kênh thiếu, tương ứng `CHANNEL_MISSING` của bộ ca. Không dùng LIMIT_SYNC khi thiếu phép đo, nguồn bị rút hoặc DUBBED không còn YES.
3. `fact` lấy nhãn tiếng Việt từ từ điển ghim. `channel` thuộc hình ảnh, âm thanh hoặc cả hai. `before`, `after` là nhãn của hai quyết định thực sự khác nhau cùng hồ sơ. Cấm chuỗi chat, URL, tên, số, lời thoại và biểu thức. Kết xuất văn bản thuần. Bất kỳ biến thiếu, thừa, sai nguồn hoặc chưa lọc đều bỏ biến thể và dùng fallback. Thiếu mẫu nền thì dùng câu dự phòng đã kiểm của backend cùng hành động, ghi lỗi bản phát hành.
4. Không tự tạo số đo, dẫn đoạn hoặc trích dẫn nguồn ngoài. Giữ riêng nội dung từ 005. Một thông báo trạng thái cho một thay đổi, không giành tiêu điểm và không lặp lúc tải lại. Bố trí điều khiển xác nhận, từ chối, dừng và sửa có nhãn rõ. Ghi nhận lỗi theo ID, không ghi văn bản.
5. Kiểm mẫu qua giao diện hiện có trước khi mở thêm trường. Nếu không biểu diễn được thông báo, dùng trạng thái đã công bố hoặc chờ duyệt hợp đồng. V3 mô phỏng chỉ thay lời diễn đạt phần được phép theo [001](../001-agent-orchestration/contracts/orchestration.md).

## Đối chiếu trường

Áp [quy ước chung](../README.md#du-lieu). Tên trước dấu chấm chỉ tập mẫu, sau dấu chấm là trường mỗi dòng. Kiểu, giá trị được phép, giới hạn và điều kiện bắt buộc nằm trong schema tương ứng.

- `templates.id`, `templates.action`, `templates.text`, `templates.requires`, `templates.slots`, `templates.fallback`, `templates.sources`.

## Hợp đồng hiển thị hai trục

Đây là quy ước ghép dữ liệu trong giao diện, giữ API v4.4. Không dùng trạng thái màn hình thay cho hành động gốc. Khi PAUSE có hiệu lực, hiển thị cảnh báo trước cả hai phần và không chờ dịch vụ diễn giải.

| Người xem cần hiểu | Nguồn và cách hiển thị | Khi thiếu |
|---|---|---|
| Tín hiệu kỹ thuật | Nhánh đã dùng, P1 có điều kiện, giới hạn, tham chiếu đoạn có thật từ detector và đúng R. Chỉ cho xem bản đồ nếu có bằng chứng do mô hình tạo. | Ghi kênh thiếu, lý do ABSTAIN hoặc chưa hiệu chuẩn. Ẩn số chưa có. Không dùng P1 để xác nhận danh tính hay xác suất lừa đảo. |
| Hành động và lý do | Hành động theo V và các căn cứ cùng yêu cầu. Phân biệt lời trong clip, chữ trên hình và thông tin người xem đã xác nhận. | Mã nhận diện không có đoạn thì không cho tua. Nêu mâu thuẫn và cho sửa tự khai. |
| Việc có thể làm tiếp | Thuộc trục hành động. Ưu tiên mẫu cơ bản, thêm hướng dẫn từ thẻ hợp lệ có nguồn, nói rõ điều chưa xác minh. | Thẻ bị rút hoặc lệch phiên bản thì gỡ phần đó. Hết quyền xem thì gỡ cả kết quả. |

Mỗi khẳng định cụ thể phải truy được về đúng loại căn cứ trước khi xuất. Không dùng mã sự kiện làm E-ID hay dùng công bố để xác thực nguồn. Nếu một câu trộn hai nguồn, tách câu hoặc bỏ phần không có căn cứ. V3 chỉ mô phỏng diễn đạt phần được duyệt theo 001.

### Ví dụ duyệt giao diện

- **Phim có công bố AI** · “Hệ thống ghi nhận tín hiệu can thiệp ở phần hình. Bản đăng có công bố sử dụng AI. Chưa thấy yêu cầu khớp quy tắc cảnh báo. Hãy đối chiếu thông báo với bản gốc nếu cần kiểm nguồn.”
- **Phát ngôn được gán cho người nổi tiếng** · “Chưa xác minh được người phát ngôn hoặc bối cảnh. Bạn có thể tìm bản đầy đủ từ đơn vị đăng ban đầu.” Chỉ dùng khi có ngữ cảnh tương ứng. Không cần xác định danh tính thật để đề nghị đối chiếu.
- **Mã khuyến mại nghe rõ** · “Đoạn này chưa có yêu cầu thuộc nhóm hệ thống đánh giá.” Dùng khi nội dung đã đọc được và không có mã nghiệp vụ. Nếu mất tiếng thì nêu giới hạn do thiếu tiếng.
