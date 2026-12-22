# Phiếu duyệt EXPLAIN · Agent 001 và 006

**Đã duyệt 22/12/2026 · Phạm vi triển khai là bản giả lập localhost**

[Agent 001 · Cổng, trạng thái, quyền và hạn mức](001-agent-orchestration/explain.md) · [Agent 006 · Hợp đồng dữ liệu và kiểm câu](006-agent-response-templates/explain.md)

## Trải nghiệm đề xuất

Vee vẫn là một Agent. Khi người dùng chốt lần đầu, họ có thể chọn **Giải thích thêm** nếu quyết định là **Cần xác minh** và Vee có đủ căn cứ xác nhận nhưng kho chưa có thẻ phù hợp. Hướng dẫn cục bộ xuất hiện ngay. Nếu kết quả bổ sung qua kiểm, Vee thêm 1–3 câu giúp người dùng hiểu căn cứ. Những phiên đã có thẻ phù hợp dùng thẻ và lời hướng dẫn hiện có với 0 lượt EXPLAIN.

Lượt đầu đề nghị chạy local bằng bộ sinh giả lập, dữ kiện dựng và danh sách mã câu Vetra đã duyệt. Đánh giá độc lập, ML/DL, ASR/OCR thật và mở nhà cung cấp thật thuộc các quyết định riêng.

## Ví dụ đi từ video mẫu đến kết quả

**Hồ sơ giả lập A · Yêu cầu thanh toán, đủ căn cứ nhưng chưa có thẻ phù hợp**

1. Video dựng có lời nhờ thanh toán. Backend lưu căn cứ `PAY` trong một yêu cầu và chọn **R06 – Cần xác minh**. Ví dụ lấy dữ kiện có cấu trúc đã gắn nhãn sẵn cho fixture. Điểm P1 giả lập **38%** được hiển thị ở khu kỹ thuật.
2. Người dùng trả lời Q10 **Đã liên hệ qua kênh quen thuộc và họ xác nhận**. Vee ghi đó là lời người dùng, gắn với đúng yêu cầu thanh toán. Hướng dẫn cục bộ tránh nhắc lại đúng bước người dùng đã thực hiện. R06 vẫn do luật quyết định.
3. Người dùng chọn **Giải thích thêm** cùng lần chốt đầu. Kho thử cố định trả MISS vì không có thẻ đủ điều kiện trên snapshot này. Backend lưu V2 trước và giữ một lượt. Bộ sinh giả lập nhận các mã tương đương với “có lời nhờ thanh toán trong video” và “người dùng cho biết đã xác nhận qua kênh quen thuộc”.
4. Bộ kiểm xác nhận mã câu và tham chiếu còn đúng. Người dùng thấy thêm “Trong video có lời nhờ thanh toán. Bạn cho biết đã liên hệ qua kênh quen thuộc và nhận được xác nhận.” **R06, P1 38% và số lần hỏi giữ nguyên.** Ca mẫu ghi 1 đặt chỗ, 1 chuyển giao giả lập, 0 ra mạng, 1 dùng kết quả sau khi giao diện nhận được.
5. Nếu sau đó người dùng mở sửa và rút câu Q10, phần bổ sung biến mất. Vee cho xem V2 mới theo các dữ kiện còn hiệu lực. Chốt lại không tạo thêm lượt.

Hồ sơ minh họa kết hợp [mẫu câu SIM_ONE](006-agent-response-templates/samples/explanation.json) và [đối chứng PAY + REFUND_FEE](007-agent-evaluation/samples/kb_replay.json). MISS ở đây do fixture quy định trên kho đã ghim và đọc thành công. Việc tắt kho hoặc thu hồi thẻ trong demo TEST_R8 không tạo cơ hội EXPLAIN.

**Hồ sơ mẫu B · Q15 Có và Q11 Đã chia sẻ**

Ca chia sẻ màn hình trên TEST_R8 cho R08 VERIFY. Q15 Có hiện K35. Sau Q11 Đã thực hiện xong, Vee hiện K39. Khi kho trả MATCH, Vee dùng lời dẫn và thẻ hiện tại, **0 đặt chỗ**. Nếu nguồn chung bị thu hồi, kết quả tra cứu là REVOKED và Vee vẫn dùng lời dẫn V2 còn hiệu lực, **0 đặt chỗ**.

**Hồ sơ giả lập C · Đúng mã nguồn nhưng sai ý**

Nếu bộ sinh dùng bí danh của lời người dùng nhưng đề xuất câu “Vetra xác nhận người gửi là người quen của bạn”, 006 loại cả phần bổ sung. Người dùng giữ hướng dẫn V2. Lượt đã đặt kết thúc, tải lại chỉ đọc kết quả có quyền.

## Ca nghiệm thu

Các ca dưới đây là tiêu chí cần đạt sau khi triển khai bản giả lập. Cột **Đặt/Giao/Mạng** đếm theo hồ sơ gốc. Giao là một lượt chuyển tới bộ sinh giả lập. Khi một hàng có nhiều biến thể, chạy từng biến thể thành ca riêng.

| Ca | Điều kiện hoặc sự cố mô phỏng | Kỳ vọng hiển thị và số lượt Đặt/Giao/Mạng |
|---|---|---|
| EX-01 | Hồ sơ A, đủ cổng, phản hồi hợp lệ và trước hạn. | V2 hiện trước. Hai câu bổ sung có đúng căn cứ, P1 38% giữ nguyên. 1/1/0. |
| EX-02 | Q15 K35, Q11 K39, KB trả MATCH ở mỗi phiên thử. | Mỗi ca hiện đúng thẻ và nguồn đối chiếu. 0/0/0. |
| EX-03 | HINT, MISS thiếu căn cứ, ERROR, QUARANTINE, REVOKED và kho chưa xác định. | V2 có giới hạn đúng. HINT có thể gợi ý câu ở giai đoạn còn được hỏi. Trên phiên đã chốt không mở thêm câu. 0/0/0 ở từng ca. |
| EX-04 | PAUSE, INSUFFICIENT, NO_MATCH, MFI-01, SKIP, dừng hỏi, còn câu hoặc đề xuất chờ, hoặc căn cứ mâu thuẫn. | Từng ca giữ quyết định V2 và không vào EXPLAIN. PAUSE xuất hiện ngay. 0/0/0 ở từng ca. |
| EX-05 | Chốt lần đầu không chọn giải thích, tắt công tắc hoặc hết hạn mức trước lúc xét. Bấm lại sau đó. | V2. Lần chốt sau và thao tác đọc không cấp lại cơ hội. 0/0/0. |
| EX-06 | Hai tab chốt đồng thời. Lặp lệnh cũ, tải lại và đổi thiết bị. | Chỉ lần chốt đầu thắng. Cùng snapshot còn quyền trả lại kết quả đã có. Tối đa 1/1/0. |
| EX-07 | Bộ sinh trả tại/sau giới hạn hoặc kết quả hợp lệ đến sau timeout. | Giữ V2 tại hạn. Bỏ phản hồi muộn, không gửi lại. 1/1/0. |
| EX-08 | Tiến trình chết sau khi đặt chỗ, trước khi chuyển giao. Ca khác chết sau khi có quyền chuyển giao và không biết đã gửi chưa. | Đóng lượt. Ca trước giao 1/0/0, ca không chắc đã giao báo trạng thái riêng và tối đa 1/1/0. |
| EX-09 | Cùng mã nguồn nhưng thêm nhận định về danh tính, biến lời nhờ thành việc đã xảy ra hoặc bỏ mệnh đề thiết yếu. | Loại toàn bộ phần bổ sung. 1/1/0. |
| EX-10 | Sai schema, bí danh ngoài hồ sơ, thêm URL, đổi hành động, lặp ý hoặc thêm lời khuyên. | Loại toàn bộ phần bổ sung. 1/1/0. |
| EX-11 | Thu hồi nguồn sau đặt trước giao, sau giao trước nhận, hoặc sau khi từng hiển thị. | Ẩn phần bổ sung phụ thuộc, giữ V2 hiện hành với người còn quyền. Tương ứng 1/0/0, 1/1/0 và 1/1/0. Đọc lại và replay không dùng câu cũ. |
| EX-12 | Rút Q10, mở sửa hoặc một căn cứ mới đổi revision trong lúc đang chờ. | Bỏ phản hồi đến muộn. Hiện V2 theo revision hiện hành và không cấp lượt lần hai. Tối đa 1/1/0. |
| EX-13 | Khác chủ/tổ chức từ đầu. Mất quyền, hết hạn hoặc xóa giữa lượt và trước lần đọc. | Trả lỗi truy cập của phiên, không kèm dữ liệu riêng. Ca bị chặn từ đầu 0/0/0. Ca đang chạy không phát thêm lượt và không trả nội dung cũ. |
| EX-14 | Chạy ứng dụng giả lập với cả đường mạng và endpoint nhà cung cấp bị chặn. Thử bật nhầm tùy chọn gửi thật. | Ca EX-01 vẫn chạy local. Cấu hình gửi thật vắng mặt hoặc bị khóa. 0 lần ra mạng, 0 chi phí bên ngoài trên bộ ca. |

Đối chiếu toàn bộ [ma trận cổng 001](001-agent-orchestration/samples/eligibility.json) và [ma trận cách trả 006](006-agent-response-templates/samples/routes.json) khi triển khai. Báo kết quả giả lập riêng với số đo nhà cung cấp thật. Mọi lỗi thay P1/hành động, trả sai quyền, gửi ngoài hoặc cấp quá lượt đều chặn bước tiếp theo.

## Quyết định cần duyệt

| Quyết định | Đề xuất mặc định |
|---|---|
| Phạm vi lượt đầu | Chỉ bật bộ sinh giả lập trên localhost với hồ sơ mẫu. Luồng V2 dùng bình thường. |
| Khi người dùng chọn | Tùy chọn giải thích thêm mặc định tắt và đi cùng lần chốt đầu. Giữ V2 nếu bấm sau hoặc điều kiện chưa đủ. |
| Dạng lời giải thích | Chọn mã câu từ thư viện Vetra, tối đa ba câu, hiển thị dưới lời dẫn V2. Dùng khóa một lượt/hồ sơ và mốc 2,5 giây cho bộ sinh, 3 giây cho toàn phần bổ sung. |
| Lượt duyệt riêng sau này | Chỉ xem xét kết nối thật sau khi chốt đơn vị, phiên bản, dữ liệu, lưu trữ, chi phí, vận hành và quyền thu hồi. |

**Thứ tự sau duyệt:** 001 triển khai kiểm cổng và vòng đời lượt mô phỏng → 006 triển khai chọn câu và kiểm căn cứ → chạy bộ nghiệm thu trên fixture cố định → báo kết quả để quyết định bước sau. [Cách chạy bản local và kết quả](../../backend/RUNBOOK.md#agent-001-và-006--thử-explain-local).
