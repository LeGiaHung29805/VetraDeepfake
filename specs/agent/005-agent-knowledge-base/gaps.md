# 005 · Kho đề xuất chủ đề còn thiếu

[Phiếu duyệt](../review-r8.md) · [27 sự kiện mô phỏng](samples/gap_intake.json) · [Schema](contracts/gap_intake.schema.json) · [6 ảnh chụp nội bộ](samples/gap_queue.json) · [Schema](contracts/gap_queue.schema.json)

## FR-GAP-01 · Tách phục vụ người xem và học từ phản hồi

Là người xem, tôi cần nhận hướng dẫn ngay cả khi từ chối góp dữ liệu. Trả mẫu trước, chỉ xem xét phản hồi theo mục đích đã được đồng ý riêng. Tắt mặc định, không tự chọn, không ghép vào điều khoản sử dụng tính năng. Người xem có thể từ chối hoặc rút mà không thay đổi P1, hành động, quyền đọc hồ sơ hay số câu còn lại.

Ví dụ lời mời sau khi chốt, tách khỏi câu hỏi xác minh. “Bạn có muốn góp chủ đề còn thiếu để nhóm biên tập cải thiện hướng dẫn không? Chỉ ghi mã chủ đề đã chọn. Bạn có thể từ chối hoặc rút lại.” Khi triển khai phải nêu rõ thời hạn, cách rút và cách xử lý dữ liệu. Không dùng phản hồi này để huấn luyện hay tạo thẻ trực tiếp.

## FR-GAP-02 · Phân loại theo thứ tự

| Kiểm tra | Xử lý | Có thêm phiếu? |
|---|---|---|
| Người có quyền yêu cầu rút | ERASE, xóa liên kết, kiểm lại dẫn xuất, dừng dùng ngay | Không |
| Không đồng ý hoặc chưa quyết định | DROP trước khi lưu | Không |
| Có bí mật, dữ liệu riêng, chữ tự do hoặc không thuộc danh mục | DROP, không ghi nội dung vào log | Không |
| MATCH, HINT, ERROR | Lần lượt giữ hướng dẫn, làm rõ khi còn được hỏi, xử lý lỗi | Không |
| REVOKED, EXPIRED, NO_RIGHTS, QUARANTINE | Chuyển kiểm tra nguồn, không dùng lỗi quyền để xin thêm lượt LLM | Không |
| MISS nhưng thiếu dữ kiện, ngoài phạm vi hoặc mẫu sẵn có đã đủ | CLARIFY nếu chưa chốt và đủ điều kiện, hoặc LOCAL | Không |
| MISS đủ căn cứ, thiếu nội dung hữu ích và có đồng ý | Khử trùng theo người góp đã giảm nhận diện, chủ đề và cửa sổ. QUEUE cho tín hiệu đầu, DUPLICATE cho lần lặp | Một phiếu duy nhất |

Các thao tác REPAIR, REVIEW_RIGHTS chỉ nêu tuyến xử lý vận hành đã được phép, không xuất dữ liệu cá nhân. Khi không biết lý do chính xác, không ghi. Không suy MISS từ NONE ở đường đọc cũ.

## FR-GAP-03 · Giảm dữ liệu và rút đồng ý

- `gap_intake` là bảng ca thử trước bộ lọc. Các hàng từ chối, mã token A01–C13 và `clean=false` đều là dữ liệu giả để kiểm nhánh. Không lưu bảng này như nhật ký người thật. `stored` chỉ cho biết có ghi mới tại bước đó. Một phiếu từng ghi có thể bị xóa ở bước sau.
- Nếu được duyệt, kho riêng giới hạn quyền chỉ giữ mã chủ đề đóng, cửa sổ, bản KB, mã đồng ý và khóa loại trùng theo cửa sổ. Liên kết cần cho quyền rút nằm riêng, không dùng mã yêu cầu, định danh tài khoản hoặc mã xuyên đợt làm khóa công khai. Không ghi video, âm, OCR, câu chat, tên, OTP, liên kết, P1 hoặc nội dung bí mật.
- Đề xuất cửa sổ cố định 30 ngày theo UTC, ngưỡng 5 người góp khác nhau mỗi chủ đề và bộ ghim. Không đếm lần tải lại hoặc các lần gửi trùng. Ẩn cả chủ đề và số lượng dưới ngưỡng ở giao diện biên tập. Không cho truy vấn tùy ý, xuất chênh theo từng người hay lọc nhóm nhỏ. Ngưỡng không bảo đảm ẩn danh.
- Khi nhận lệnh rút đã xác thực, dừng sử dụng ngay. Đề xuất dọn phiếu và liên kết trong 24 giờ, tính lại tổng, ẩn nhóm tụt ngưỡng và rà mọi phiếu phụ thuộc. Dọn dữ liệu chi tiết khi hết cửa sổ, giữ lại tổng đã được phép nếu không tái nhận diện, mặc định xóa sau 90 ngày. Xóa hồ sơ phải chạy kiểm tra dẫn xuất. Nếu không chứng minh được quyền thì dừng dùng. Chỉ duy trì thẻ khi còn đủ nguồn độc lập và quyền đã duyệt.

## FR-GAP-04 · Từ đề xuất tới thẻ

Nhóm biên tập xem chủ đề đủ ngưỡng, rà nhu cầu trùng, tìm nguồn ngoài độc lập, viết khẳng định và phản ví dụ, duyệt hai vai trò rồi kiểm hồi quy trước tạo phiên bản bất biến. Số lượt đề xuất không là bằng chứng đúng. Không giảm mức ưu tiên vấn đề hiếm nhưng có hậu quả lớn. Các cảnh báo an toàn từ nguồn công khai được rà riêng và không cần mở nhóm phản hồi nhỏ. Khi có thẻ mới, chỉ hồ sơ mới dùng bộ mới. Không tự động crawl hoặc xuất bản.

## Ca nghiệm thu

- G_01–G_08 · Sáu mã góp chủ đề màn hình. Gửi trùng không tăng tổng. Rút A06 còn 5, đủ để nhóm biên tập xem xét K35.
- G_09–G_14 · Nhóm bản dịch từ 5 xuống 4 sau khi B05 rút. Ảnh chụp nội bộ SUPPRESSED phải có candidate null, không xuất cho biên tập. Không hiểu việc ẩn nhóm là thu hồi mọi nguồn độc lập của K33.
- G_15–G_27 · Thiếu dữ kiện, quyền, lỗi, cô lập, đã có thẻ, từ chối và dữ liệu không hợp lệ đều không tạo phiếu. Trường hợp thử mạng, đồng thời, phân quyền thật, lệnh rút trùng hoặc đến muộn còn cần nghiệm thu sau duyệt.
- [M005-10 đến M005-13](../metrics.md#r8) đo đề xuất đúng, bảo vệ đồng ý, độ hữu ích sau biên tập và tác động R7/R8. Không thu nhiều phiếu làm mục tiêu riêng.

Căn cứ thiết kế gồm [NIST Privacy Framework](https://www.nist.gov/privacy-framework) cho quản lý rủi ro riêng tư và [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) cho truy nguyên dẫn xuất. Ngưỡng, thời hạn và cấu trúc trên là đề xuất dự án, cần duyệt trước khi thu dữ liệu thật.
