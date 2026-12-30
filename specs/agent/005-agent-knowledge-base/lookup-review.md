# Agent 005 · Kết quả tra thẻ trước AUTO_MISS

[D08 · Cách chứng minh đã đọc đủ và kiểm thu hồi](retrieval-contract.md) · Đã duyệt cùng OR-T1–OR-T4. [Bằng chứng local và giới hạn](retrieval-contract.md#đối-chứng-local-d08).

[D02 đã duyệt](../review-vee-v2.md) · [Danh mục 40 thẻ](catalog.md) · [Phát hành có quyền](authorized-release.md) · [Hợp đồng với 001](../001-agent-orchestration/contracts/orchestrator-local.md#trạng-thái-tra-cứu-kb)

## KB-01 · Một kết quả có thể kiểm chứng

Mỗi lần cần thẻ, xác minh quyền hồ sơ trước rồi kiểm phiên bản kho, phạm vi sử dụng, hiệu lực nguồn và danh sách thu hồi hiện hành. Nếu chỉ biết danh sách thẻ rỗng thì chưa đủ kết luận thiếu thẻ. Đầu ra nội bộ gồm status, reason, bản phát hành, việc, bản dữ kiện, nguồn lấy mới hay dùng lại, thời điểm kiểm và độ trễ nếu đo được. Chỉ MATCH kèm thẻ được phép hiển thị. Không thêm trường nhạy cảm vào phiên hoặc trace.

| Kết quả | Bằng chứng tối thiểu | Hành vi bắt buộc |
|---|---|---|
| NOT_RUN | PAUSE sớm, đang hỏi hoặc không cần thẻ | Không tăng bộ đếm tra thực. Tách thẻ bổ sung sau PAUSE |
| UNAVAILABLE / ERROR | Tắt kho, sai bản hoặc phạm vi, đọc lỗi, thiếu quyền nguồn, không chứng minh đã đọc hết | Giữ V2 còn quyền, báo lý do, không tính thiếu thẻ |
| REVOKED / QUARANTINE / EXPIRED | Nguồn hoặc thẻ liên quan bị rút, cách ly, hết hiệu lực | Ẩn phần phụ thuộc ngay khi biết, không thay bằng lời tự sinh |
| MATCH | Có thẻ đúng việc, đúng điều kiện và còn quyền | Dùng thứ tự 005, dẫn nguồn theo thẻ. Không xét sinh |
| HINT | Chỉ còn gợi ý hỏi có thể thay hướng dẫn | Trả quyền chọn cho 004. Không phát nếu đã dừng, chốt hoặc hết lượt |
| MISS / NEEDS_EVIDENCE | Chưa xác định thao tác, còn mâu thuẫn hoặc thiếu dữ kiện có ích | Hỏi nếu được phép, nếu không thì nêu giới hạn |
| MISS / NO_CARD | Bản ghim hợp lệ, đọc đủ mọi ứng viên liên quan, không có thẻ hợp lệ, gợi ý cần hỏi hoặc nguyên nhân chặn | Chỉ lúc này 001 mới xét các điều kiện còn lại. Không tự gọi từ 005 |

Khi có nhiều lý do, ưu tiên quyền hồ sơ. Nếu có thẻ độc lập còn quyền thì chỉ được trình bày phần đã chứng minh. Nếu không có thẻ dùng được, giữ lý do chặn cụ thể đã biết và ghi lỗi đọc riêng. Không hạ lỗi, bị rút hoặc không chắc thành NO_CARD. Nếu thiếu dữ kiện và thiếu thẻ cùng lúc thì giải quyết dữ kiện trước.

## KB-02 · Dùng lại và thay đổi dữ kiện

- Khóa dùng lại trong cùng hồ sơ gồm tổ chức, hồ sơ, action_ref, hành động, luật, KB, tập tín hiệu liên quan, tiến độ thao tác và hiệu lực nguồn. Chỉ dùng lại MATCH, HINT, MISS khi các thành phần còn khớp và quyền đã kiểm lại. Không tái sử dụng lỗi, không chuyển bản ghim ngầm.
- B4 phải có một lần tra ban đầu K35, gửi lại không tra mới, Q11 DONE cùng việc có một tra mới ra K39. Rút căn cứ thì loại dẫn xuất phụ thuộc. Q07 độc lập còn quyền vẫn giữ. Tách số lần thử lựa chọn trên bản sao, tra thực, dùng lại và kiểm hiệu lực.
- Góp chủ đề dùng đồng ý riêng. Không tự gửi phiếu từ dữ kiện, câu hỏi hoặc bản sinh. D2 từ chối góp vẫn có thể nhận lời giải thích local. Các biến thể bị chặn của OR-A17 có 0 phiếu và 0 lượt đặt.

## KB-03 · Bộ thử và quyền nguồn

| Cặp kiểm | Giữ nguyên | Chỉ thay đổi | Dấu hiệu sai |
|---|---|---|---|
| B1 và C2 | PAY, Q09 CHANGED, R06, P1 | Có K10 hoặc bản hợp lệ thiếu thẻ từ đầu | Đổi Rule, tạo lượt khi có thẻ |
| B4 trước DONE và D2 | Cùng lời tự giới thiệu, Q15 YES, R08 | Có K35 hoặc SCREEN_MISS_V1 | Thiếu E1 vẫn sinh, sinh khi có thẻ |
| D2 và biến thể thu hồi | Cùng dữ kiện | Chặn nguồn trước tra, sau tra, sau giao, trước đọc lại | Hiện chữ đã mất căn cứ, tăng số lượt |
| C3 và C4 | Cùng cấu hình trong từng phiên | Đổi đáp án có thể đổi thẻ trên bản sao | Ép hỏi chỉ để đạt số ca |

Tạo hồ sơ độc lập cho từng biến thể. Mỗi kho thử có mã, hash danh mục, nhóm điều kiện, phạm vi TEST và danh sách thẻ có chủ đích. Không xóa thẻ giữa phiên để tạo thiếu thẻ. Không coi danh mục mẫu là chứng từ quyền thật.

Với T005-1 và T005-R8-1, lập biên bản theo từng khẳng định gồm mã thẻ và phiên bản, họ nguồn độc lập, phạm vi trích dẫn, căn cứ quyền, ngày hết hạn, người rà và người duyệt độc lập, trạng thái và lý do. Tài liệu riêng giữ ngoài Git. Thiếu chứng từ, thiếu chữ ký hoặc khác hash thì không đưa vào kho được phép. Thử rút K35/K39 trên cả phiên đã ghim và tab đang mở. Đối chiếu lại 6 ca đổi K35 theo [T007-6](../007-agent-evaluation/tasks.md). Không mở thu thập tự động, không cấp quyền nguồn thật trong đợt này.

**Nghiệm thu** · OR-A05/06/13–17/19/23. Với mỗi ca lưu kết quả mong đợi, thực tế, số tra mới, dùng lại, lý do, thẻ hiển thị và số lượt giữ. Không có bằng chứng kiểm quyền thì đánh dấu BLOCKED. Không dùng chỉ số coverage thay tỷ lệ đúng.
