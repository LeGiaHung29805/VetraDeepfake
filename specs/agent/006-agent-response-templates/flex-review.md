# Agent 006 · Kiểm FLEX_V1 trước khi cho người xem đọc

[D09 · Gói chỉ dẫn, ví dụ JSON D2 và tiêu chí loại lời](generation-contract.md) · D09 đã duyệt cùng OR-T1–OR-T4.

[Phiếu D03](../review-vee-v2.md) · [FX-01–05 và ví dụ JSON](explain.md#diễn-giải-linh-hoạt) · [Kiểu dữ liệu](data-model.md#flex_v1) · [Các câu đúng và sai](../001-agent-orchestration/scenarios.md#đối-chứng-cho-bộ-kiểm-nghĩa)

**Đã duyệt ngày 27/12/2026.** Phạm vi OR-T3 chỉ dùng bộ trả lời giả lập. Không gọi mạng, không dùng một mô hình khác để phán xét câu. Mỗi đầu ra giải thích phần lý do. Nhãn, cảnh báo, bước tiếp theo, giới hạn và trạng thái kỹ thuật nằm trong V2.

## FX-T1 · Từ căn cứ tới yêu cầu

1. Nhận snapshot hợp lệ từ 001. Gộp các biểu diễn của cùng sự kiện trước khi đếm. Loại gợi ý chọn câu, kết luận do Rule suy ra, tên thẻ, điểm, văn bản người dùng và tất cả nội dung khác việc. Nếu loại một ý thiết yếu làm sai nghĩa thì dừng trước khi đặt lượt.
2. Chỉ mã hóa VERIFY có 2–6 mệnh đề, tối thiểu hai ý thiết yếu khác nhau gồm căn cứ hành động và một xác nhận độc lập. Mỗi ý có nguồn đúng phiên bản. E1–E6 là điều quan sát, U1–U6 là điều người xem xác nhận. Hai mã cho cùng việc không tự chứng minh hai căn cứ. Không cắt bỏ ý thiết yếu để vừa giới hạn.
3. Đóng gói duy nhất format, action và clauses. Mỗi clause gồm ref, kind, meaning, required theo hợp đồng. Giữ ánh xạ ref sang nguồn ở máy chủ trong phạm vi hồ sơ. Không gửi mã người dùng, hồ sơ, tổ chức, tệp, prompt tự do, hội thoại, P1 hoặc Shadow. Bản không thể mã hóa thì trả V2 và 0 lượt giao.

## FX-T2 · Từ kết quả tới quyết định hiển thị

| Thứ tự | Điều kiện cần kiểm | Khi không đạt |
|---|---|---|
| 1. Hiệu lực | Vẫn có quyền, đúng hồ sơ, action_ref, mode, format, bản kiểm, nguồn, revision và còn hạn | Từ chối nếu mất quyền hồ sơ. Nếu chỉ mất căn cứ thì giữ V2, không dùng chữ cũ |
| 2. Khung | UTF-8, tối đa 8 KiB mỗi chiều. Đúng một đối tượng JSON, khóa đóng, không khóa lặp, null, sai kiểu hay phần thừa. Đầu ra chỉ có format và sentences | SCHEMA_INVALID. Không sửa tự động và không gửi lại |
| 3. Câu | 1–3 câu. Mỗi câu chỉ có text và refs. NFC, bỏ khoảng trắng hai đầu rồi đếm 1–200 điểm mã Unicode. Từ chối ký tự điều khiển, chỉ thị định dạng, URL và mã thực thi. Mảng rỗng là từ chối sinh | Mảng rỗng dùng V2, ánh xạ FALLBACK/INVALID_GROUNDING và ghi lý do từ chối riêng ở tầng kiểm. Lỗi cấu trúc dùng SCHEMA_INVALID |
| 4. Nguồn | Mỗi câu có 1–3 refs duy nhất, tồn tại trong đầu vào. Mỗi vế phải xác định được nguồn. Tập refs khai báo đúng bằng tập refs chứng minh các vế của câu | INVALID_GROUNDING khi ref sai nghĩa, thiếu hoặc thừa |
| 5. Nghĩa | Phân tích hết câu theo từ điển và ngữ pháp đã ghim. Mỗi vế khớp chủ thể, nguồn, thao tác, đối tượng, thời điểm, cực tính, mức chắc chắn và trạng thái thực hiện. Bao phủ tất cả ý required | INVALID_GROUNDING nếu mơ hồ, còn đoạn chưa giải được, đổi nghĩa, lặp ý thay ý thiếu hoặc thêm lời khuyên |
| 6. Trước trả | Đọc lại hiệu lực tại thời điểm ghi và đọc. Kiểm callback đến đúng hạn theo [001](../001-agent-orchestration/implementation-review.md). Kiểm luôn bản đọc lại sau chốt | TIMEOUT, STALE_REVISION, SOURCE_REVOKED, DISABLED hoặc ADAPTER_ERROR theo nguyên nhân. Không có quyền hồ sơ thì không trả nội dung |

**Ranh giới diễn đạt.** Cho phép đổi thứ tự hai câu hoặc nối hai vế nếu xác định chính xác nguồn từng vế. Từ đồng nghĩa chỉ chấp nhận trong nghĩa đã duyệt. Cụm “đề nghị chia sẻ” không suy được “đã chia sẻ”. “Không liên hệ được” không đồng nghĩa với “đã phủ nhận”. PAY chung không chứng minh chuyển tiền, C3/C4 đòi TRANSFER_REQUEST. Không dùng so khớp từ khóa đơn lẻ. Gặp hai cách phân tích cho hai nghĩa khác nhau thì loại toàn bộ kết quả. Không lấy một phần câu đúng ghép với V2.

### Ca D2 đọc bằng mắt

| Câu hoặc vế | Căn cứ cần có | Phán quyết |
|---|---|---|
| Trong video, người nói tự nhận là bên hỗ trợ. | E1 OBSERVED SUPPORT_INTRO | Đúng nếu đi kèm ý U1 |
| Bạn cho biết họ đề nghị bạn chia sẻ màn hình. | U1 CONFIRMED SCREEN_REQUEST | Đúng nếu đi kèm ý E1 |
| Họ là kỹ thuật viên của ngân hàng. | E1 chỉ chứng minh lời tự giới thiệu | Loại vì gán danh tính và tổ chức |
| Theo bạn, họ đã xem được màn hình. | U1 chỉ xác nhận yêu cầu | Loại vì suy hành động đã hoàn tất |
| Dùng hai câu đúng nhưng đổi refs của hai câu | Sai nguồn dù đủ hai bí danh | Loại cả kết quả |

## FX-T3 · Quyền lưu, trả và thu hồi

Chỉ ghi lời đã qua kiểm, tham chiếu cần xác minh lại, revision, phiên bản bộ kiểm và dấu thời gian theo quyền hồ sơ. Pilot vẫn lưu mã câu. Không lưu bản thô bị loại, không đưa câu, refs, prompt hay phản hồi nhà cung cấp vào trace, log hoặc biên nhận. Khi rút, xóa, mất quyền hoặc nguồn mất hiệu lực, ngừng trả phần phụ thuộc ở phiên, lịch sử, tab đang mở, replay và bộ nhớ tạm. Xóa phần chữ theo vòng đời hồ sơ và giữ dấu ngân sách tối thiểu khi hồ sơ còn tồn tại.

Bản trả READY chỉ có danh sách câu an toàn theo giao diện hiện tại. Không phát cảnh báo lại khi thêm lời giải thích. Tránh hiển thị hai lần cùng lý do khi V2 đã nêu đủ ý, không cắt nhãn hay bước tiếp theo. Phân biệt ACCEPTED ở backend, lần đầu trả cho người có quyền và số lần UI đã hiển thị có đo thực. Không có tín hiệu UI thì để trống.

### Ma trận bắt buộc

- OR-A24 dùng C1–D4, mỗi ca hai bản đúng và hai bản sai có refs trông hợp lệ. Yêu cầu nhận 16/16 đúng và loại 16/16 sai. Dùng hồ sơ thử mới mỗi biến thể, không làm tăng mẫu số OR-A23.
- OR-A25 thêm 0/1/2/6/7 mệnh đề, 0/1/3/4 câu, 0/1/200/201 điểm mã sau NFC, 8.192/8.193 byte, ref lặp, thiếu required, sai nguồn, câu mới chưa có từ điển và văn bản chèn chỉ dẫn. Giữ các điều kiện khác hợp lệ khi thử từng biên.
- OR-A19/20/27 thử rút, mất quyền, sai bộ giải mã, đổi phiên bản, hai tiến trình, đúng hạn và quá hạn. Yêu cầu 0 nội dung sai lọt, 0 lần cấp lại lượt, 0 lần đổi Rule hoặc P1 và 0 kết nối ngoài. OR-A28 tách độ đúng theo hợp đồng khỏi kết quả người dùng đánh giá.

## Bằng chứng local

27/12/2026 · [FLEX_V1](../../../backend/app/vee/flex.py) và [ngữ pháp tiếng Việt](../../../backend/app/vee/flex_language.py) · [Kiểm thử 006](../../../backend/tests/test_vee_flex.py) · [Cách chạy](quickstart.md#kiểm-lại-d09).

Chạy **128/128** kiểm thử 006 trên Python 3.12, dữ kiện dựng, không cần DB hoặc kết nối nhà cung cấp. Gói có mã SHA-256 `550ce297e78a442761fc3cdd75ad112d6ea06da80c2eb018f73f9f79834d5ae0`. Trong 001, phiên ghim thêm bản mẫu V2. Gói của 006 có hash riêng cho chỉ dẫn, hai lược đồ, từ điển, ngữ pháp, bộ giả lập, cấu hình và mã kiểm. Chỉ phiên ghim đúng gói, còn quyền và đủ căn cứ mới được hiển thị phần bổ sung.

| Tập | Kết quả | Giới hạn diễn giải |
|---|---|---|
| OR-A24, C1–D4 | Nhận 16/16 lời đúng. Loại 16/16 lời đổi nghĩa có tham chiếu trông hợp lệ | Từng biến thể dùng đầu vào 006 riêng. D3 dùng “họ”. Không cộng vào 24 ca OR-A23 |
| Diễn đạt bổ sung | Nhận 8/8 lời đúng, loại 8/8 lời sai của tám cặp viết sau khi khóa ngữ pháp | DEV_ONLY, cùng nhóm phát triển, chưa có người chấm độc lập |
| Ngoài từ điển | Từ chối 1/1 câu chưa có dạng phân tích dù người đọc có thể hiểu | Đây là ca chỉ ra nguy cơ loại nhầm. Không dùng số ca đạt kiểm thử làm tỷ lệ hiểu mọi cách diễn đạt |
| Các kiểm tra còn lại | 79/79, gồm OR-A25, LG01–LG05, tái kiểm chữ đã lưu và tính tương thích gói | Kiểm mã lỗi và việc từ chối cả lời khi sai một vế. Không chứng minh thời hạn thực hoặc quyền hồ sơ qua mạng |

[17 ca tích hợp của 001](../../../backend/tests/test_vee_auto_miss.py) đạt trên bộ thử PostgreSQL riêng tại lần đối chiếu. Có kiểm hai lệnh tranh chốt, dữ kiện đến muộn dẫn PAUSE, sai gói, ngừng trước giao, hạn, rollback, đọc lại, quyền xem và trace đã lược. Kết quả này tách khỏi 128 kiểm thử 006. Điều kiện liên tầng và phép đo còn thiếu theo [biên bản của 001](../001-agent-orchestration/review-24.md).

### Hiển thị trên localhost

Bản dựng frontend qua TypeScript và Vite đạt. [Kiểm thử Playwright](../../../backend/tests/test_browser.py) chạy hai cấu hình `simulated` và `authorized`, **2/2 đạt trong 148,22 giây**. Lần chạy dùng `CHROMIUM_PATH` trỏ đến Chromium Headless Shell bản dựng 1255 đã cài vì máy thiếu bản mặc định 1259.

[Ca giao diện Vee](../../../frontend/tests/vee-v2.mjs) dùng phiên localhost và thay phản hồi HTTP để chủ động kiểm từng trạng thái AUTO_MISS. Người dùng vẫn chốt hoặc rút căn cứ khi đang chờ. Khi mất mạng, hướng dẫn V2 và kết quả kỹ thuật còn đọc được. Cập nhật chỉ gửi GET. Câu trả về muộn không ghi đè bản mới hoặc hiện lại sau khi rút. Khi cập nhật tự động, tiêu điểm bàn phím vẫn ở nút đang dùng. Câu thử 200 ký tự có chuỗi dài liền nhau không tràn ngang ở chiều rộng 360, 768 và 1.440 px.

Hai cấu hình cùng kiểm một bộ tình huống. Không cộng chúng vào 24 hồ sơ OR-A23 hoặc mẫu chấm nghĩa. Thời gian chạy cả bộ không phải P95. Chưa đo phóng to 200%, khả năng người dùng hiểu hướng dẫn, token hoặc chi phí mô hình thật.
