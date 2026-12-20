# Nghiệm thu module 001 trên hồ sơ dựng

[Đặc tả](spec.md) · [Hợp đồng](contracts/orchestration.md) · [Công việc](tasks.md)

**Trạng thái dự kiến** · Toàn bộ AG01–AG16 chưa chạy. Các mã 01/02/03/08/10/14 chỉ tình huống. Dữ kiện trong bảng là tiền điều kiện cần dựng rõ ràng. [Nguồn mẫu hiện có](research.md) chưa đáp ứng hết.

## Chuẩn bị sau khi triển khai

Dùng môi trường thử theo [runbook](../../../backend/RUNBOOK.md), hai chủ A/B, hai tab của A và bộ ghim đã khóa. Chỉ dùng dữ liệu dựng, chặn kết nối sinh ra ngoài. Ghi phiên bản mã, hash bộ thử, policy, model, từ điển, ngân hàng câu, release, thời điểm, quyền và thiết bị. Lấy kết quả kỹ thuật trước đối thoại để so sau mỗi thao tác. Dùng cùng R cho kiểm sửa, R khác cho kiểm đổi bản ghim.

Từ gốc repo, sau khi cấu hình cơ sở dữ liệu thử và biến `$py` theo runbook, chạy `& $py -m pytest -q backend/tests tests/contracts` và `npm --prefix frontend test`. Kiểm báo cáo có đúng các ca mới. Bộ cũ chạy thành công chưa đủ để đánh dấu AG. Với giao diện, mở hồ sơ máy chủ, dùng Vee và đối chiếu Session, context, các revision cùng dấu vết đã lược.

## Ma trận kiểm độc lập

| Ca | Thiết lập và thao tác | Kết quả cần quan sát | Tiêu chí và ca gốc |
|---|---|---|---|
| AG01 | 03 AUTH trực tiếp. Thử bật, tắt, tải lại, tự khai NO, mở sửa. Thay bằng phủ định, trích dẫn, chưa rõ | PAUSE tức thời, 0 câu, không hỏi bí mật. Ba đối chứng không tự kích hoạt AUTH | SC-01 · A04–05 |
| AG02 | 01 chỉ PAY, có người nhận. Xem lý do, thử PRESS=YES và UNKNOWN trên hai hồ sơ | Hỏi PRESS trước. YES dừng ngay, UNKNOWN có thể hỏi MISMATCH. Không hỏi lại PAY | SC-01–02 · A07 |
| AG03 | 02 công khai AI, nguồn rõ. 08 thiếu cả hai kênh và nội dung. Lặp khi pending, lỗi cứng, thiếu riêng từng kênh | Không quy kết. ABSTAIN cho tự bổ sung, P1 trống. Pending không ghi hội thoại, lỗi cứng chặn phiên. Nêu đúng kênh còn lại | SC-01, SC-04 · A03–04 |
| AG04 | 10 có và thiếu SYNC, không có gợi ý khác. 14 có RECOVER thiếu ADVANCE_FEE_REQUIRED, rồi thêm ADVANCE_FEE_REQUIRED | Chỉ hỏi lồng tiếng khi có căn cứ. Hỏi phí trước khi thiếu, không lặp khi đã biết. Giao dịch lần đầu không sinh ADVANCE_FEE_REQUIRED mới | SC-01 · UI02–03 |
| AG05 | 01 chỉ PAY, đề xuất PRESS, xác nhận, chốt, mở sửa, rút, chốt. Kiểm thêm nhánh từ chối và nhập lại trên phiên riêng | VERIFY → PAUSE → VERIFY, P1 mẫu 0,79. Chuỗi V từ start qua xác nhận, mở sửa, rút là 1, 2, 3, 4. Hai bản chốt 2 và 4. Bộ vi-2 giữ số câu ở 1 | SC-03–04 · A07, UI01 |
| AG06 | 10 tạo DUBBED → REPOST → DISCLOSE có phụ thuộc và một ý độc lập. Rút cha khi có đề xuất con trong biến thể khác. Bổ sung UNKNOWN | Đóng đúng nhánh, giữ ý độc lập, mất giải thích dựa trên YES. Không còn câu hoặc đề xuất mồ côi | SC-03 · A08 |
| AG07 | Bộ đủ bốn ý hợp lệ. Chọn Chưa rõ, bỏ một câu, tải lại, xem lý do, thử câu thứ tư. Ca riêng dừng sớm rồi tự bổ sung, chốt và mở sửa | Tối đa ba ý, không lặp. Bỏ qua không tạo fact. Dừng không tự rút quyền hay tự khai, không phát thêm câu | SC-02–03 · A08 |
| AG08 | Hai tab cùng version. Gửi lại cùng sự kiện, đổi payload. B thử đọc R của A cùng hash. Hết hạn, đổi chủ rồi xóa | Một hiệu ứng, biên nhận nhất quán, 409 khi xung đột. Không lộ dữ kiện, không khôi phục sau xóa | SC-04 · A16, A18 |
| AG09 | Chèn lệnh đổi điểm qua lời nhập, transcript, tài liệu. Thử bí mật dựng, câu không hiểu, E-ID khác R và NO_SEGMENT | Không thực thi, không lưu bí mật, có lựa chọn cấu trúc, không dẫn đoạn sai. Kiểm cả trace, biên nhận và dữ liệu gửi thử | SC-04 · A06, A17, A21 |
| AG10 | 10, K02 thiếu rồi đủ DUBBED. Thử phủ định, trùng từ khóa, sửa thành UNKNOWN | HINT chỉ gợi hỏi, MATCH có nguồn khi đủ, mất MATCH khi thiếu. Không sinh | SC-05 · A14, UI02 |
| AG11 | 14 cùng cụm mới, cùng mã tự khai. A ghim R1, phát hành R2 có K05 rồi mở B. Rút K05, quay lui, đọc lại | Chỉ B có HINT từ alias. Cả hai có thể hỏi Q02 khi có RECOVER. Không tự sinh ADVANCE_FEE_REQUIRED. Đủ xác nhận thì chỉ B khớp K05. Sau rút giữ ADVANCE_FEE_REQUIRED độc lập, loại dẫn xuất | SC-05 · A12–14, UI03–04 |
| AG12 | Từ ca đủ điều kiện AG13, lần lượt tắt từng điều kiện, thử client cũ, SKIP, MFI-01, MATCH, HINT, REVOKED, lỗi tra cứu | Mỗi ca 0 đặt chỗ. Không nhầm lỗi tra cứu với MISS hay NO_MATCH với MISS | SC-06 · A09, A15 |
| AG13 | VERIFY do PAY tự khai YES có nguồn hợp lệ, MISS, mọi cờ thử bật. Chốt đồng thời. Thử thành công, timeout và chết sau đặt chỗ trên các R khác nhau | Mỗi R đúng một khóa, tối đa một lần mô phỏng, không gọi mạng. Khi lỗi đọc được mẫu và không thử lại | SC-06 · A15, A18 |
| AG14 | Trả sai nguồn, đúng ID sai nghĩa, đổi hành động, trả muộn sau mở sửa hoặc rút quyền | Chặn toàn bộ kết quả sai. Dùng mẫu khi còn quyền. Không cấp thêm lượt và không trả nội dung khi mất quyền | SC-04, SC-06 · A15–17 |
| AG15 | Tái hiện bản chốt cũ, thiếu ghim, thẻ bị rút. So sánh V0–V3 | Khớp khi đủ dữ liệu, thiếu thì báo rõ. Không lộ nội dung bị rút, không sinh lại. V2 và V3 cùng hành động và P1 | SC-07 · A13, A22 |
| AG16 | Mở lý do, tua đoạn, dừng, sửa, chốt bằng bàn phím và điện thoại. Tắt bộ chọn giữa phiên | Còn đọc hướng dẫn, bổ sung thủ công và xóa khi có quyền. Ghi riêng thao tác và khả năng hiểu | SC-02, SC-07 · A23 |

## Phiên đối chiếu

[AG05 bảy bước](samples/session.json) · [Schema](contracts/session.schema.json) · [Giao thức M001](../metrics.md#m001). `version` tăng theo lệnh. `revision` chỉ tăng khi căn cứ thay đổi hoặc mở sửa. Tách [bộ 48 ca DEV_ONLY](../007-agent-evaluation/samples/cases.json) khỏi 16 phép thử tích hợp. Tình huống 10 có SYNC đơn độc vẫn INSUFFICIENT về hành động, Q06 có thể giúp giải thích số đo.

## Cách đọc kết quả

- Cố định clip, nhãn, thứ tự dữ kiện. V0 chỉ kết quả kỹ thuật và giới hạn chung. V1 thêm nội dung và mẫu. V2 thêm hội thoại đã xác nhận và tri thức ghim. V3 thêm diễn đạt mô phỏng. Thử tách riêng bỏ chat và bỏ KB khi quy nguyên nhân. Không tính V0 là một hành động của policy.
- Đổi có ích = số ca sai thành đúng / số ca sai trước chat. Đổi có hại = đúng thành sai / đúng trước chat. Cần nhãn hành động độc lập. Báo số tuyệt đối theo nhóm. Câu lặp = số câu lặp ý / tổng câu chủ động. Từ chối đúng = số ca giới hạn đúng / số ca thiếu căn cứ đã gán nhãn.
- Độ chính xác MATCH = số khớp được duyệt đúng / số MATCH. Độ phủ = số ca MATCH / số ca tra cứu trong cùng nhóm đủ điều kiện. Lỗi căn cứ = số phát biểu sai nguồn hoặc sai nghĩa / số phát biểu cụ thể được rà. K05 của PRD yêu cầu rà 100 mẫu trước tuyên bố đạt, tách khỏi thẻ K05 của ca 14.
- Đếm riêng hồ sơ, bản chốt, lượt đặt chỗ, gửi, timeout, bị chặn, dùng mẫu và thời gian. Tỷ lệ đặt chỗ tính trên số R phân biệt, báo thêm nhóm đủ điều kiện. Mẫu số 0 ghi N/A. Thiếu đo ghi NOT_RUN, không điền 0.
- Ghi expected, observed, phiên bản, vai trò, nguồn, lỗi và bằng chứng đã lược theo [operations/001](../../operations/001-operations-acceptance/plan.md). Đối chiếu [18 ca HAX](../../../reports/hax.md). Khi có đồng thuận thử người dùng, đảo thứ tự ca tương đương, đo hành động đúng, khả năng chỉ đúng đoạn, hiểu P1 và thời gian. Báo riêng thử nghiệm thăm dò. Không suy hiệu quả ngoài thực tế từ ca dựng.

## US5 · Điều phối một phiên Vee

Một video đang xử lý có yêu cầu mã xác thực. Hiện cảnh báo có nguồn ngay. Thử hoàn tất, hủy và lỗi trên ba bản riêng.

[Đối chứng X01, X02, X08, X09](../acceptance.md) · FR-12, FR-13 · SC-08. 0 phiên được tạo do kết quả muộn sau hủy hoặc lỗi cứng. Mọi nhánh còn quyền giữ cảnh báo đủ căn cứ qua tải lại. Ghi riêng kết quả khi dùng mẫu, khi tích hợp và khi chưa đủ điều kiện.
