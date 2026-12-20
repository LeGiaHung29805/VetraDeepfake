# Kiểm thử module 005 · Nguồn và thẻ tri thức

[Đặc tả](spec.md) · [Kế hoạch](plan.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m005)

**Chưa chạy sản phẩm.** Để duyệt tài liệu, mở [sources · 14 dòng](samples/sources.json) · [Schema](contracts/sources.schema.json) · [cards · 7 dòng](samples/cards.json) · [Schema](contracts/cards.schema.json) · [intake · 7 dòng](samples/intake.json) · [Schema](contracts/intake.schema.json). Đọc song song [ca xuyên lớp](../007-agent-evaluation/samples/cases.json) và [luồng 001](../001-agent-orchestration/quickstart.md). Dữ liệu dựng dùng bộ đề xuất vi-2. Không gửi mạng.

## US1 · Sàng lọc nguồn

Nhận URL công khai chưa rõ quyền. Chỉ lưu tham chiếu. Không cho xuất bản hoặc chuyển nội dung đến dịch vụ khác.

**Thao tác đối chứng** · Thử trực tiếp sổ DRAFT, phải từ chối toàn bộ thẻ. Giả lập quyền trong bộ thử riêng rồi đưa K04 vào kết quả, phải chặn.

**SC-01** · 14/14 nguồn tham khảo bị chặn khi thử xuất bản trực tiếp. Không chấp nhận tự duyệt.

## US2 · Áp dụng thẻ đúng tình huống

K02 chỉ gợi ý khi có phép đo hợp lệ, đủ hai kênh và còn thiếu DUBBED. Xác nhận Có mới được khớp. Thiếu tiếng thì loại.

**Thao tác đối chứng** · MEDIA_2 trước YES là HINT, sau YES đủ K02. MEDIA_3 trả NO nên không khớp. Thử mất kênh, sai bản, thiếu quyền.

**SC-02** · Đúng cả hai đối chứng trên mỗi thẻ. K02 chỉ khớp khi có đủ phép đo và xác nhận, K04 luôn bị loại khi rút.

## US3 · Giữ lịch sử và thu hồi

Ghim A ở R1, phát hành K05 trong R2, tạo B. Rút K05 và quay lui. B không dùng lại thẻ hoặc gợi ý dẫn xuất.

**Thao tác đối chứng** · ACCOUNT_1 cho cùng YES ở R1 và R2. Cả hai VERIFY, chỉ R2 đủ K05. Rút thẻ rồi đọc lại, vẫn giữ ADVANCE_FEE_REQUIRED đã xác nhận.

**SC-03** · Đúng toàn bộ ma trận R1/R2 và thu hồi. 0 gợi ý bị rút còn xuất hiện, 0 lỗi tra được ghi là MISS.

## Kiểm lỗi và hồ sơ nghiệm thu

Hai nguồn mâu thuẫn thì cách ly nội dung tranh chấp, ghi nguyên nhân và yêu cầu biên tập viên rà lại. Không lấy số lượt lặp làm bằng chứng. Không thẻ ngoài quyền, sai phiên bản hay đã rút xuất hiện. Mỗi thẻ đủ điều kiện phải trỏ được về đúng bản nguồn.

Sau khi có bản triển khai, chạy lại cùng đầu vào với mẫu cố định và tra từ khóa trên cùng bộ ca đủ quyền. Ghi mã ca, dự kiến, quan sát, bản ghim, phạm vi quyền, lý do sai lệch, số đạt/tổng và bằng chứng đã lược. Dùng M005 để chấm SC-04. Ghi BLOCKED khi chưa có điều kiện chạy, không thay số đo bằng kết quả kiểm tệp.

## US4 · Thẻ có nguồn và quyền hiện hành

Mở hồ sơ R2 đang khớp K05, rút thẻ, quay lui và đọc lại ở hai tab. So với trường hợp nguồn còn quyền nhưng sai phiên bản quyết định.

[Đối chứng X06, X08, X09, X10](../acceptance.md) · FR-07, FR-08 · SC-05. 0 thẻ sai bản hoặc đã rút được phục vụ. 100% trường hợp không kiểm chứng được nguồn đi đường dự phòng phù hợp quyền. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
