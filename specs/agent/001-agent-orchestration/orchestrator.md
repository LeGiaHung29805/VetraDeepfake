# Agent 001 · Orchestrator của Single Agent Vee

**Bản đề xuất chờ chủ dự án duyệt · Mốc hoàn thiện luồng local**

[Hợp đồng trạng thái và dữ liệu](contracts/orchestrator-local.md) · [Nghiệm thu EXPLAIN đã có](../../../reports/vee-explain-acceptance.md) · [API phiên Vee v2](contracts/session-api.md)

## Kết quả cần đạt

Người dùng có một luồng Vee liền mạch từ gửi video mẫu tới xem hướng dẫn, trả lời hoặc bỏ qua câu hỏi, chốt và xem lại. Orchestrator là phần backend của Agent 001, điều phối các mô-đun đã có. Nó quyết định bước nào được chạy, dùng bản dữ liệu nào và phần nào được hiển thị. Quyết định an toàn vẫn do Agent 003 tính từ căn cứ có cấu trúc. Mục tiêu của mốc là hoàn thiện luồng điều phối local và kiểm hồi quy trước khi bổ sung nguồn thật.

### Bắt đầu từ mã đang có

| Có thể tái sử dụng | Phần đề xuất hoàn thiện |
|---|---|
| Phiên Vee v2 có lưu PostgreSQL, khóa hồ sơ, khóa chống lặp, Q07/Q11 và khôi phục sau tải lại. | Một ảnh chụp điều phối dùng chung cho đường đọc, đường lệnh và công việc đến muộn. Tách phiên bản lệnh, revision hướng dẫn và trạng thái kỹ thuật. |
| Policy xác định hành động riêng theo từng việc. P1 lấy từ kết quả đã lưu. | Ghi rõ ưu tiên PAUSE khi P1 còn chờ. Một lỗi đọc thành phần bổ trợ không được trì hoãn cảnh báo. |
| TEST_R8 và nhóm phát hành riêng đều đã có đường chiếu thẻ. Pilot thanh toán có kết quả MISS cố định. | Một hợp đồng kết quả tra cứu có mã nguyên nhân, thay vì suy từ trường knowledge rỗng. Dẫn Q07/Q11, thẻ và câu giải thích theo cùng phạm vi việc. |
| EXPLAIN giả lập chạy localhost và đã kiểm lượt giữ, giao, hết hạn, rút quyền. | Ghép cổng EXPLAIN vào ảnh chụp lần chốt đầu. Kiểm vòng đời giữa các mô-đun ở cùng một luồng nghiệm thu. |

## Trách nhiệm các mô-đun

| Phần | Đầu vào và đầu ra mà Orchestrator sử dụng |
|---|---|
| 001 · Điều phối | Nhận hồ sơ đã kiểm quyền, sự kiện kỹ thuật/căn cứ và lệnh của chủ hồ sơ. Trả trạng thái phiên, hành động, câu đang mở, thẻ và lời dẫn phù hợp. |
| 002 · Dữ kiện | Cung cấp mệnh đề chuẩn hóa theo từng việc, nguồn, cực tính và hiệu lực. Dùng adapter fixture đang có trong lượt này. |
| 003 · Chính sách | Nhận mệnh đề còn hiệu lực theo từng việc. Trả hành động, luật và căn cứ quyết định. |
| 004 · Câu hỏi | Xét phạm vi còn thiếu và ngân sách. Trả một câu đủ điều kiện hoặc lý do giữ im lặng. |
| 005 · Tri thức | Đọc đúng bản đã ghim và quyền nguồn hiện tại. Trả kết quả tra cứu kèm trạng thái, lý do và tham chiếu nếu có. |
| 006 · Lời hướng dẫn | Dựng hướng dẫn V2 từ hành động và căn cứ. Kiểm phần giải thích giả lập trước hiển thị. |
| 007 · Đánh giá | Dùng báo cáo kỹ thuật và fixture có phiên bản để tái lập ca kiểm sau này. Đánh giá độc lập vẫn là mốc riêng. |

## Yêu cầu chức năng đề xuất

| ID | Yêu cầu có thể kiểm được |
|---|---|
| OR-01 | Xác thực chủ hồ sơ, tổ chức, hạn và trạng thái xóa trước khi đọc, ghi, trả biên nhận hoặc nhận kết quả muộn. Kiểm lại khi đổi quyền giữa lượt. Hồ sơ ngoài quyền không trả quyết định, nguồn, P1 hay bản dự phòng của hồ sơ. |
| OR-02 | Gắn đúng kết quả kỹ thuật từ backend phân tích. QUEUED/RUNNING hiện đang chờ, lỗi hiện không có kết quả, và ABSTAIN giữ đúng trạng thái kỹ thuật và P1 rỗng theo bản lưu. Ghi P1 qua đường kỹ thuật hiện có. Hội thoại, thẻ và EXPLAIN không ghi điểm hay kích hoạt chạy lại mô hình. |
| OR-03 | Mỗi dữ kiện thuộc một việc cụ thể với mã phạm vi ổn định. Phân biệt điều quan sát, người dùng xác nhận, phủ định, trích dẫn, không chắc và xung đột. Tính luật riêng từng việc, ưu tiên PAUSE → VERIFY → INSUFFICIENT → NO_MATCH. Khi có PAUSE, dựng và trả lời dẫn khẩn cục bộ ngay, kể cả P1 đang chờ hoặc KB gián đoạn. |
| OR-04 | Chỉ phát tối đa một câu chủ động đang mở và tối đa ba lần phát trong phiên. Tái đọc, retry, sửa và rút không cấp thêm lượt cho câu cũ. PAUSE và dừng hỏi khóa câu chủ động. Q07/Q11 do người xem chủ động mở, theo điều kiện hiện có, ghi đúng phạm vi và không cộng lượt chủ động. |
| OR-05 | Tra KB bằng cùng phạm vi, hành động và bản ghim. Kết quả phải có mã rõ ràng. MATCH dùng thẻ còn quyền. HINT chỉ đề nghị câu hợp lệ nếu còn được hỏi. Chỉ MISS thật với đủ dữ kiện mới có thể chuyển tới cổng EXPLAIN. Hết hạn, thu hồi, cách ly, kho lỗi hoặc chưa xác định đều dùng lời dẫn V2 còn hiệu lực. |
| OR-06 | Dựng hướng dẫn cục bộ từ hành động và phiên hiện hành. Khi chốt lần đầu, lựa chọn giải thích chỉ xét với VERIFY + MISS thật, nguồn và xác nhận cùng phạm vi, bảng mẫu còn quyền và một lượt chưa dùng. Trả hướng dẫn V2 trước. Chỉ bộ sinh giả lập localhost được xét. Giữ giới hạn hiện hành 2,5 giây cho adapter, 3 giây phía backend và tối đa một lượt cho cả hồ sơ. |
| OR-07 | Phân biệt phiên bản lệnh, revision hướng dẫn và tham chiếu kết quả kỹ thuật. Lưu lệnh và phiên bản nguyên tử. Hai tab không cùng ghi một phiên bản. Replay cùng ý định trả biên nhận đã nhận và bản chiếu hiện hành sau khi kiểm quyền. Lệnh cũ có nội dung khác báo xung đột và cho đồng bộ lại. |
| OR-08 | Mở sửa giữ lịch sử lượt hỏi, ngân sách và P1. Rút dữ kiện chỉ giữ các suy dẫn còn căn cứ, tối thiểu áp dụng quy tắc hiện hành vô hiệu nội dung phụ thuộc trong cùng việc. Bản được ghim không tự đổi trong phiên. Dữ kiện hoặc quyền đổi làm vô hiệu câu giải thích phụ thuộc, kể cả phản hồi đến muộn, replay và lịch sử. |
| OR-09 | Hỗ trợ tắt tính năng và quay lui mà phiên cũ vẫn đọc đúng bản tương thích. Chế độ EXPLAIN mặc định tắt. Trong mốc này chỉ mở trên loopback, bằng fixture, schema test riêng. Log chỉ lưu mã sự kiện, trạng thái và thời gian. |
| OR-10 | Ghi bằng chứng kỹ thuật theo phiên bản fixture và điểm bắt đầu/kết thúc đo. Ghi riêng khoảng trống của phần chưa có đường chạy, số đo backend và số đo giao diện. Chỉ gọi tính năng hoàn tất khi ca bắt buộc, nguyên tắc P1, quyền, ngân sách và khả năng tương thích đều đạt. |

## Thứ tự điều phối

```mermaid
flowchart TD
    A["Video mẫu hoặc lệnh của chủ hồ sơ"] --> B["Kiểm quyền và bản ghim"]
    B --> C["Gắn trạng thái kỹ thuật và chiếu căn cứ theo từng việc"]
    C --> D["003 chọn hành động"]
    D --> E{"Có PAUSE?"}
    E -->|Có| F["Hiện cảnh báo cục bộ ngay"]
    E -->|Không| G["004 kiểm câu có ích và còn lượt"]
    G --> H["005 tra thẻ, 006 dựng lời dẫn V2"]
    F --> I["Chốt hoặc cập nhật ngữ cảnh được phép"]
    H --> I
    I --> J{"Lần chốt đầu, VERIFY + MISS đủ căn cứ và có yêu cầu?"}
    J -->|Không| K["Dùng V2 hoặc thẻ còn quyền"]
    J -->|Có| L["Trả V2 trước và giao một lượt giả lập"]
    L --> M{"Output và snapshot còn hợp lệ?"}
    M -->|Có| N["Hiện phần giải thích"]
    M -->|Không| K
```

Vee không đợi P1 khi căn cứ nội dung đã đủ để tạm dừng. Các thao tác của người dùng vẫn đi qua cùng quy trình quyền và tính lại dựa trên snapshot. Khi mất quyền xem, luồng kết thúc bằng từ chối trước khi hiển thị dữ liệu.

## Ví dụ để duyệt

1. **Video mẫu yêu cầu OTP, P1 đang chờ.** Căn cứ OTP đúng đoạn và phạm vi kích hoạt R01 PAUSE. Vee hiện “Tạm dừng” ở lần phản hồi đầu, không phát câu chủ động và không đặt lượt EXPLAIN. Khi điểm gắn vào đúng hồ sơ, vùng kỹ thuật cập nhật riêng. Nếu kho thẻ lỗi, cảnh báo vẫn hiện.
2. **Q15 Có rồi Q11 Đã thực hiện xong.** Q15 xác nhận yêu cầu chia sẻ màn hình. R08 VERIFY và K35 thuộc cùng việc. Người dùng tự mở Q11 và báo đã chia sẻ thì Vee chuyển K39. Số câu chủ động giữ nguyên, P1 giữ nguyên. Nếu mở lại phiên đã chốt rồi rút Q15, dẫn xuất Q11 cùng việc mất hiệu lực. Ngữ cảnh Q07 độc lập vẫn còn nếu hợp lệ.
3. **Yêu cầu thanh toán và lời thúc ép ở hai việc.** Vee giữ hai phạm vi riêng. Lời thúc ép không được ghép vào việc thanh toán để tạo PAUSE cho việc đó. Giao diện giữ lý do và hành động riêng của từng việc, có một hành động chính theo ưu tiên.
4. **Thanh toán, Q10 xác nhận và có yêu cầu giải thích.** Kho fixture đã tra được và chưa có thẻ, nên một lần chốt đầu đủ cổng có thể giữ một lượt. V2 xuất hiện ngay. Một tab khác gửi lại chỉ thấy trạng thái đã có. Nếu người dùng thu hồi hoặc căn cứ thay đổi trước khi kết quả về, Vee bỏ kết quả cũ và giữ hướng dẫn V2 còn quyền.
5. **Clip chưa đủ căn cứ.** Vee hiện “Chưa đủ dữ kiện” theo chính sách, chỉ hỏi nếu có câu phù hợp và còn lượt. Người dùng bỏ qua vẫn chốt được. Trạng thái này không chuyển thành MISS thật để gọi EXPLAIN.

## Lộ trình sau khi duyệt

| Việc | Kết quả bàn giao | Yêu cầu |
|---|---|---|
| OR-T1 · Hợp đồng và tương thích | DTO nội bộ, bản ghim, phiên bản, trạng thái và kiểm quyền. Đối chiếu m15–m17, đường đọc và lệnh cũ. | OR-01, OR-02, OR-07, OR-09 |
| OR-T2 · Đường điều phối | Chiếu căn cứ, policy, cảnh báo sớm và ngân sách câu hỏi theo một snapshot. | OR-02, OR-03, OR-04, OR-07 |
| OR-T3 · KB và EXPLAIN | Chuẩn hóa kết quả tra cứu và render, xử lý lượt chốt đầu, thu hồi, kết quả muộn và fallback. | OR-05, OR-06, OR-08 |
| OR-T4 · Nghiệm thu và bàn giao | Chạy ma trận Orchestrator, hồi quy EXPLAIN, kiểm hai tab/tải lại, sơ đồ và hướng dẫn bật tắt. | OR-01 đến OR-10 |

## Điều kiện nghiệm thu đề xuất

- **Hành động và điểm.** Tất cả ca PAUSE bắt buộc hiện kịp thời, 0 lỗi ghép việc, 0 lần P1 bị đổi do hội thoại. Báo riêng mẫu số theo hành động và kết quả kỹ thuật.
- **Câu hỏi và ghi nhận.** 0 câu chủ động thứ tư, 0 cấp lượt khi đọc hoặc replay, 0 lần trả lời câu hết hiệu lực. Một lệnh ghi thành công trên hai lệnh cùng phiên bản. Cả hai đường cùng nguồn và bearer giữ quyền tương đương.
- **Tri thức và quyền.** 0 thẻ/lời giải thích phụ thuộc lọt sau thu hồi, 0 dữ liệu của hồ sơ khác hiện ở lỗi, kết quả muộn hoặc cache. Mất xác thực trả lỗi truy cập. Bản ghim cũ còn tương thích đọc đúng.
- **Hiệu năng và mức gọi.** Đo P50/P95 tới hành động đầu và nhóm PAUSE riêng, cùng fixture và chế độ so sánh với V2. Ngưỡng đề xuất P95 không tăng quá 10%. Báo backend EXPLAIN từ lúc giữ lượt, P95 ≤ 3 giây và báo thời gian giao diện riêng. 0 gửi mạng và 0 lượt vượt ngân sách.
- **Phạm vi cuối.** Nghiệm thu local dùng dữ kiện mẫu. ASR/OCR thật, nhà cung cấp thật, ML/DL và đánh giá độc lập đi theo mốc riêng.

## Điểm cần bạn duyệt

1. Phạm vi đợt này hoàn thiện điều phối trong **một Vee**, chạy local với fixture và hợp đồng hiện hành.
2. Trả cảnh báo PAUSE ưu tiên ngay. Phần bổ trợ có thể đến sau trên cùng hồ sơ đã kiểm quyền.
3. Áp một hợp đồng nội bộ có mã trạng thái cho KB và snapshot. Giữ đường dẫn và hợp đồng ENG03 v4.4, rà tương thích V2 trước khi đề xuất trường hiển thị mới.
4. Hoàn tất bốn nhóm việc OR-T1 đến OR-T4 và dùng các ngưỡng nghiệm thu ở trên. [Ma trận và ví dụ JSON chi tiết](contracts/orchestrator-local.md).
