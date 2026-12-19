# Backend 009 · Quyền sở hữu, kết quả và ngữ cảnh của một lần kiểm tra

18/12/2026 · [Trạng thái triển khai](../../../reports/backend-009-004.md) · Đã kiểm cục bộ trên dữ liệu dựng. [Cách chạy](../../../backend/RUNBOOK.md).

**Nhánh hiện tại** `feature/backend-009-api-retention-recovery` · **Trạng thái** TESTED_SYNTHETIC cho nền m11 và phần T021–T024, xem [phạm vi tích hợp](integration.md) và [bằng chứng](../../../reports/backend-009-completion.md). Dữ liệu thật, phục hồi production và phát hành model vẫn theo điều kiện của mốc sở hữu. [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Cách nghiệm thu](quickstart.md)

Người gửi cần mở lại đúng lần kiểm tra, biết lý do hướng dẫn thay đổi và xóa được dữ liệu của mình. Nhóm phát triển cần bổ sung hội thoại, chuyên viên và tri thức sau này mà vẫn đọc được hồ sơ cũ. Mốc nền này đi trước các mốc tích hợp. Chỉ đặc tả chỗ lưu và quy tắc trao đổi với agent tương lai. Việc xây agent, sinh câu hỏi, gọi mô hình ngôn ngữ và huấn luyện nằm ngoài phạm vi.

## User Scenarios & Testing

### US1 · Mở đúng kết quả của mình (P0 cho nền)

**Lợi ích** · Hai người có thể nhận cùng video. Kết quả riêng và thông tin họ bổ sung phải tách biệt.

1. A gửi clip, mất kết nối rồi gửi lại cùng thao tác. A nhận đúng một mã và một mục lịch sử. A chọn kiểm tra mới trên clip đó thì nhận mã khác. B gửi cùng tệp cũng nhận hồ sơ riêng.
2. Khi cả hai kênh đều yếu, A thấy lý do chưa thể chấm. Khi chỉ có tiếng, kết quả chỉ phát biểu về tiếng. Khi xử lý hỏng, A thấy lỗi và không nhận kết luận.
3. Trong lúc xử lý, nhóm vận hành đổi gói mô hình và biên tập viên phát hành tri thức. Khi mở lại, A thấy bộ phiên bản lúc tiếp nhận. Kiểm tra mới dùng bộ mới.

**Kiểm độc lập** · Dùng hai tài khoản, một tệp dựng, hai gói giả lập và một lần phát lại tác vụ. Đối chiếu lịch sử, căn cứ và bản ghim của từng hồ sơ.

### US2 · Tiếp tục, sửa và chốt ngữ cảnh (P0 cho nền)

**Lợi ích** · Người xem phân biệt được lời trong clip, lời tự khai và kết luận của hệ thống.

1. Với ca 01 đã có yêu cầu chuyển tiền, A nhập rằng mình bị giục. Khi tải lại trước xác nhận, A thấy đề xuất còn chờ. Hướng dẫn chưa đổi. Sau xác nhận, hướng dẫn chuyển từ xác minh sang tạm dừng. Sau thu hồi, hướng dẫn trở về xác minh. Mỗi bản giải thích được sự thay đổi.
2. A dừng hỏi rồi tự bổ sung dữ kiện. Mở lại trang không sinh thêm câu. Chọn chưa rõ khác với phủ nhận. Hai cửa sổ cùng sửa thì cửa sổ đến sau được thông báo tải lại.
3. A chốt hai lần do mất phản hồi. Hệ thống chỉ ghi một lần chốt. A sửa sau đó thì chuyên viên đang xem bản cũ mất quyền. Kết luận đã đóng vẫn mang số bản cũ.

**Kiểm độc lập** · Dùng chuỗi thao tác dựng sẵn, tắt toàn bộ kết nối sinh nội dung. Đọc lại sau từng bước và so kết quả kỹ thuật ban đầu.

### US3 · Kiểm soát chia sẻ và xóa (P0 cho nền)

**Lợi ích** · Người gửi có thể nhờ xem xét một phần hồ sơ, biết dữ liệu nào còn lại và chủ động rút quyền.

1. A cho xem hội thoại đã xác nhận. Chỉ chuyên viên nhận đúng ca được đọc phần đó. Cho phép cải thiện mô hình không mở quyền xem. Chưa cho góp mã thì hàng chờ tri thức trống.
2. Khi A đồng ý góp mã, biên tập viên chỉ thấy nhóm vấn đề đã lược thông tin. Muốn dùng cho người khác phải có nguồn độc lập, kiểm thử, duyệt và phát hành. Thu hồi thẻ có hiệu lực cả với hồ sơ cũ.
3. A xóa khi tác vụ còn chạy. Quyền đọc dừng ngay. Sau khi dọn hoặc phục hồi bản sao, hồ sơ A không xuất hiện lại. B vẫn truy cập được hồ sơ của B.

**Kiểm độc lập** · Thử từng quyền riêng, sau đó thử rút giữa hai lần đọc, xóa giữa hai lần ghi và khôi phục bản sao bị trễ.

### Edge Cases

- Bằng chứng nguy cấp đến trước kết quả kỹ thuật được phép hiện cảnh báo sớm. Chỉ mở xác minh sau khi có bản ghi kỹ thuật cuối hợp lệ, kể cả trường hợp từ chối chấm do thiếu tín hiệu.
- Video hết hạn trong khi hồ sơ còn hạn. Chủ vẫn xem được phần tóm tắt được phép giữ và lý do mất video. Không cấp lại quyền bằng cách tải lại trang.
- Không kiểm tra được hiệu lực nguồn thì dùng hướng dẫn cơ bản đã duyệt. Gửi lại thao tác sau xóa hoặc hết hạn không mở lại phiên. Khi quan sát AUTH trực tiếp có từ đầu, xử lý theo [ngoại lệ không hỏi](contracts/context.md) và [002 SC-06](../002-verification-policy/spec.md).

## Requirements

### Functional Requirements

| Mã | Cam kết với người dùng | Kiểm |
|---|---|---|
| FR-01 | Mỗi lần kiểm tra có một chủ, một mã, một bộ phiên bản. Chủ khác không thể đọc, liệt kê, gửi thay hoặc xóa. | SC-01 |
| FR-02 | Tách tiến trình, độ phủ từng kênh và kết quả cuối. Mỗi hồ sơ có tối đa một kết quả kỹ thuật bất biến, kể cả khi xử lý lại sau sự cố. | SC-01, SC-02 |
| FR-03 | Khôi phục đúng câu đang hỏi, câu đã hỏi, đề xuất, lựa chọn, dữ kiện còn hiệu lực và trạng thái dừng. Không chuyển sang lần kiểm tra khác. | SC-02, SC-03 |
| FR-04 | Chỉ tự khai đã xác nhận mới tham gia hướng dẫn. Lưu nguồn và quan hệ phụ thuộc. Thu hồi loại cả dữ kiện phụ thuộc, giữ lịch sử có giới hạn. | SC-02 |
| FR-05 | Mỗi lần sửa được chấp nhận có dấu vết riêng. Chốt rõ ràng theo bản hướng dẫn. Phát lại an toàn, báo xung đột và cho tải lại trước khi sửa tiếp. | SC-03 |
| FR-06 | Tách quyền xem media, xem hội thoại, cải thiện mô hình và góp mã. Kiểm lại quyền khi đọc, khi giao việc và khi trả kết quả. | SC-04 |
| FR-07 | Ngữ cảnh cá nhân chỉ có giá trị trong hồ sơ. Mã đóng góp chưa duyệt không thể hướng dẫn người khác. Chặn tri thức bị rút dù quay lui phiên bản. | SC-04 |
| FR-08 | Thông báo hạn giữ trước khi nhận tệp. Xóa khóa truy cập ngay, có biên nhận, theo dõi dọn bản sao và báo khi chưa dọn xong. | SC-05 |
| FR-09 | Người vận hành phân biệt được lần gửi, hồ sơ, lượt chốt và lỗi. Nhật ký và bản xuất tóm tắt loại nội dung riêng. | SC-06 |

### Key Entities

- **Hồ sơ** thuộc một chủ, chứa căn cứ theo kênh và tối đa một kết quả kỹ thuật. **Phiên xác minh** nằm trong hồ sơ, có thể chưa mở.
- **Lượt** ghi thao tác của người dùng. **Dữ kiện** có nguồn, trạng thái và lịch sử thay thế. **Bản hướng dẫn** chỉ ra căn cứ có hiệu lực khi ra quyết định. **Lần chốt** xác nhận một bản cụ thể.
- **Biên nhận** ghi hành động đã tiếp nhận. **Quyền** giới hạn mục đích và hồ sơ. **Yêu cầu chuyên viên** trỏ tới một lần chốt. **Bản phát hành tri thức** có nguồn riêng và có thể bị thu hồi.

## Success Criteria

### Measurable Outcomes

| Mã | Điều kiện đạt trên bộ ca dựng |
|---|---|
| SC-01 | Ba lần kiểm tra có chủ đích và một lần gửi lại tạo đúng ba hồ sơ. Không lần truy cập chéo nào thành công. Không hồ sơ nào có hai kết quả kỹ thuật. |
| SC-02 | Ca 01 có ba trạng thái hướng dẫn theo thứ tự xác minh → tạm dừng → xác minh. Điểm mẫu 0,79 và phiên bản đo giữ nguyên. Khôi phục sau từng thao tác cho đúng tập dữ kiện. |
| SC-03 | Hai thao tác khác nhau trên cùng bản chỉ một thành công. Gửi lại cùng thao tác thêm 0 lượt. Mỗi phiên tối đa ba câu chủ động, toàn bộ ca nền có 0 cuộc gọi sinh nội dung. |
| SC-04 | Kiểm riêng cả bốn mục đích, không lần nào mở nhầm phạm vi. Chưa cho phép thì có 0 đóng góp. Thẻ đã rút xuất hiện 0 lần trong hướng dẫn đang hiển thị cả sau quay lui. |
| SC-05 | Từ khi nhận xóa, mọi lần đọc nội dung đều bị chặn. Kiểm kê sau dọn và sau phục hồi còn 0 tệp, bản dẫn xuất hoặc phiên có thể dùng của hồ sơ đó. Trước gửi thấy chính sách và hạn. Sau xóa phân biệt đã nhận, đang dọn, bị chặn và đã kiểm xong qua biên nhận, không lộ hồ sơ. |
| SC-06 | Với 3 hồ sơ, 4 lần chốt và 2 lỗi cùng ca, báo đúng 1 ca ảnh hưởng. Quét nhật ký và bản tóm tắt tìm 0 chuỗi đánh dấu riêng tư. |

## Assumptions

Dùng ca tổng hợp của [bộ nghiệm thu](../../../tests/README.md). SC là điều kiện đích. Chỉ công nhận phạm vi có [bằng chứng](../../../reports/backend-009-004.md). Phần nền kiểm bằng dữ liệu dựng và thao tác định trước. Nghiệm thu dịch vụ thật thuộc 001–008 và operations/001. Thời hạn ngoài bản thử cần được chốt theo từng loại dữ liệu trước khi mở nhận clip thật.

## US4 · Tích hợp đúng hợp đồng (P0)

Người phát triển giao diện cần biết thao tác nào đã mở, dữ liệu trả về và cách xử lý lỗi mà không phải đoán từ ví dụ.

| Mã | Yêu cầu | Ca nghiệm thu |
|---|---|---|
| FR-10 | Giữ bản gốc v4.4. Mọi thao tác đã bật có hợp đồng máy đọc cho quyền, header, dữ liệu vào, phản hồi và lỗi. | SC-07 · So 11 thao tác gốc đã nối và 13 thao tác bổ sung với [ma trận HTTP](contracts/http.md). 0 phản hồi JSON thành công có schema rỗng. Thử yêu cầu hợp lệ và thiếu thông tin bắt buộc. Kiểm riêng client cũ và mới. |
