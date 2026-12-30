# Agent 008 · Sổ quyết định, chi phí và quan sát AUTO_MISS

[Phiếu D06](../review-vee-v2.md) · [Hợp đồng 008](contracts/monitoring.md) · [Danh mục chỉ số](data-model.md) · [Nghiệm thu M01–M11](quickstart.md)

**Thiết kế bổ sung để duyệt.** Phần A cần cho OR-T4. Phần B và C mô tả khả năng vận hành về sau. Đợt local chỉ dùng dữ liệu thử. Chưa mở nhà cung cấp, đổi chính sách hay tạo quyền kích hoạt từ dashboard.

## A · Trace và dashboard hiện có

### MON-01 · Đọc được chuỗi quyết định

Gắn vào trace hiện có theo hồ sơ, việc, revision và lượt. Phân biệt thời điểm phát sinh với thời điểm quan sát được. Từng bước có trạng thái, lý do tiếng Việt, mã, phiên bản và thời gian khi thực sự đo. Không suy thời lượng bằng khoảng cách giữa hai sự kiện không cùng phép đo. Hiển thị rõ nguồn hiện hành, nguồn lịch sử, dữ liệu thiếu và dòng bị cắt.

| Mốc | Dữ liệu cần thấy | Đối chứng |
|---|---|---|
| Mở phiên | Mode và format đã ghim, cờ hiện tại, trạng thái P1, nguồn mẫu | Tắt cờ sau khi mở không sửa lịch sử |
| Luật và câu | Rule, hành động, lần phát chủ động/tự mở, số trả lời, bỏ qua và lý do dừng | PAUSE sớm vẫn có thể còn ngân sách |
| Kho | Mục đích tra, trạng thái, lý do, mới/dùng lại, phiên bản, thẻ còn quyền | Chỉ MISS/NO_CARD là thiếu thẻ. Phân biệt chưa tra, lỗi và bị chặn |
| Risk | Trạng thái Shadow theo revision, bản policy, số lượt ghi được | Không lộ điểm qua phản hồi cho người xem. Không suy NA bằng 0 |
| EXPLAIN | Điều kiện không đạt đầu tiên, giữ, quyền giao, giao giả lập, nhận, kiểm, loại, lần đầu trả, rút | Phân biệt chờ chưa giao, quá hạn chưa ghi kết quả và FALLBACK đã ghi |
| Chốt | Phiên bản, lần chốt đầu, mở sửa và chốt lại | Replay không thêm lượt. Chốt lúc PENDING không có nghĩa đã nhận kết quả |

Không đưa chữ FLEX, refs, mã định danh cá nhân, video, dữ kiện thô, prompt, chi phí theo cá nhân hoặc khóa truy cập vào trace. Chỉ hiển thị tên thẻ khi còn quyền. Giữ giới hạn đọc, cờ cắt, xử lý thiếu nguồn và hành vi 406/503 của hợp đồng 008. GET operator không sinh lượt dùng, ghi phiên, gọi model hoặc thay trạng thái.

### MON-02 · Cách đếm

- Ghi rõ cửa sổ [từ, đến), mốc as_of, múi giờ, nguồn, điều kiện lọc, đơn vị đếm và coverage. Đếm hồ sơ gốc khác số sự kiện. Hồ sơ được xếp nhóm theo mode đã ghim, không suy từ cấu hình hiện tại. Dữ liệu cũ không có mode vào nhóm chưa rõ.
- Bảng chuyển đổi theo nhóm lượt đặt trong cửa sổ, đọc trạng thái đến as_of. Báo số đủ cổng, đã đặt, đã giao giả lập, có lần gọi thật, ACCEPTED, trả lần đầu, FALLBACK và đang chờ. Đếm duy nhất từng lượt ở từng mốc. Không cộng các cột lồng nhau. Sự kiện giao của lượt đặt trước cửa sổ thuộc bảng hoạt động riêng.
- Tỷ lệ thiếu thẻ bằng số lần tra thực kết luận NO_CARD chia số lần tra thực hoàn tất có kết luận hợp lệ. Công bố riêng MATCH, HINT, NEEDS_EVIDENCE, lỗi, bị chặn, dùng lại và chưa tra. Không đổi cách tính chỉ số 008 hiện hành dưới cùng tên. Chỉ số mới phải có định nghĩa và phiên bản khi chốt API.
- Tỷ lệ từ chối nghĩa bằng số kết quả bị loại vì nghĩa trên số kết quả đã vào kiểm nghĩa. Tỷ lệ dự phòng trên lượt đặt đã đóng. Ghi riêng quá hạn còn treo, hủy trước giao, không rõ kết quả. Không có mẫu hoặc thiếu nguồn thì để null kèm lý do. Số 0 chỉ khi quan sát được.
- Kiểm với C1, F4 và A1. Kỳ vọng ba hồ sơ, hai lượt giữ, hai giao giả lập, một chấp nhận, một loại vì nghĩa, không có cuộc gọi thật. Thử callback trùng và đổi bộ lọc. Khi chặn m19, phần phụ thuộc phải hạ độ phủ, không đổi lượt chốt đã chứng minh từ nguồn phiên.

### MON-03 · Nghiệm thu người đọc

Với M01, bắt đầu khi mở trace, không mở DB hoặc đáp án. Ghi thời gian tới câu trả lời cuối, số đúng theo [bảy câu](quickstart.md#bảy-câu-kiểm-tra-nhanh), câu nhầm, thiết bị và cỡ màn hình. SC-01 cần 7/7 trong tối đa 120 giây. Người đã duyệt nội dung M01 chưa đồng nghĩa với có số đo này. D2 và F4 là ca mới để kiểm khả năng phân biệt chờ, được nhận và bị loại, không thay M01.

## B · Sổ quyết định kích hoạt

**REG-01** · Mỗi quyết định có mã riêng, thành phần, phiên bản và hash, phạm vi sử dụng, môi trường, quyền nguồn, chủ sở hữu, người duyệt, thời điểm hiệu lực/hết hiệu lực, bằng chứng, phụ thuộc, chế độ đề nghị, trạng thái duyệt và lý do. Lưu lịch sử bằng quyết định mới tham chiếu quyết định trước. Không sửa ngược bằng chứng cũ. Bản ghi thay đổi quyền phải được kiểm độc lập với người đề nghị.

**REG-02** · Dashboard cho operator đọc ba cột riêng gồm cấu hình mong muốn, điều kiện đã duyệt và chế độ thực sự quan sát. Phải phân biệt chưa được duyệt, đủ quyền nhưng đang tắt, đã bật có bằng chứng, bị chặn, hết hạn và đã thu hồi. Không suy đang hoạt động từ cờ bật. Không rõ trạng thái hoặc mất sổ thì giữ tính năng tùy chọn ở mức an toàn, không tăng quyền.

| Thành phần | Điều kiện xem xét | Khi thiếu |
|---|---|---|
| Rule, câu hỏi, mẫu | Khớp bản ghim, tương thích, có bằng chứng kiểm | Không âm thầm đổi bản phiên |
| KB | Phiên bản, quyền từng nguồn, hạn và sổ rút | Ẩn phần phụ thuộc, không giả MISS |
| Risk | Chỉ Shadow trong phạm vi đã duyệt | Không đổi cảnh báo, không mở điểm người dùng |
| AUTO_MISS | Chế độ thử, bộ kiểm đúng bản và cờ cho phép | V2 hoặc pilot tương thích |
| Nhà cung cấp thật | Có quyền gửi, phạm vi dữ liệu, hạn mức, đơn giá và bằng chứng kiểm riêng | Tắt, không chuyển dữ liệu |

**REG-03** · Kiểm đề nghị đúng nhưng sai hash, quyền hết hạn, chứng từ bị rút, hai quyết định xung đột, cờ bật trong khi bị chặn và thiếu nguồn lịch sử. Yêu cầu 0 lần tăng quyền ngoài phạm vi. Chỉ đọc từ giao diện operator. Nếu sau này cần ghi quyết định thì phải chốt hợp đồng phân quyền, kiểm toán và chống tự duyệt riêng.

## C · Gọi thật về sau, mặc định tắt

**COST-01** · Trước khi xem xét một nhà cung cấp, cần chốt dịch vụ và phiên bản, quyền gửi chính xác từng trường, xử lý lưu/xóa phía nhận, vùng dữ liệu, đồng tiền, đơn giá đầu vào/đầu ra theo ngày hiệu lực, trần token, chi phí tối đa mỗi lượt/ngày và người chịu trách nhiệm. Chỉ cho phép payload tối thiểu đã qua 006. Mặc định hạn mức thật bằng 0, không tự dùng hạn mức của dự án khác. Chưa có quyền thì không tạo kết nối thử.

**COST-02** · Đề nghị quản lý riêng ngân sách hồ sơ và ngân sách nhà cung cấp. Nếu được duyệt sau này, trước khi giao, giữ nguyên tử một suất và chi phí tối đa theo phạm vi, ngày Việt Nam và phiên bản hạn mức. Hai worker tranh suất cuối chỉ một worker thắng. Không gọi nếu giá chưa biết hoặc vượt trần. Hủy chắc chắn trước gửi có thể giải phóng phần giữ chi phí theo quy tắc đã duyệt, không hoàn lượt hồ sơ. Không rõ đã gửi thì giữ phần dự trù để đối soát, không gọi lại. Không tự đổi nhà cung cấp.

**COST-03** · Hiện số đặt, số giao, actual_calls đã chứng minh, số không rõ, token vào/ra, chi phí được xác nhận, phần giữ tạm, số suất còn lại và thời điểm cập nhật. Tính chi phí từng lượt theo đơn giá đúng phiên bản và đơn vị, không trộn tiền tệ. Không suy chi phí thực từ thời gian. Giả lập hiển thị 0 gọi ngoài, token và giá thực chưa đo. Cảnh báo khi hết hạn mức, không xác minh được quyền hoặc xuất hiện cuộc gọi ngoài trong chế độ thử.

**Nghiệm thu mô phỏng** · Kiểm hạn mức 0, hai worker tranh suất cuối, qua nửa đêm, khác múi giờ, đổi giá, mất phản hồi, rút quyền giữa đặt và giao, gửi lại và khởi động lại. Bao gồm đối chiếu tổng với từng lượt và số chưa xác định. Không có hoạt động thật trong đợt này.
