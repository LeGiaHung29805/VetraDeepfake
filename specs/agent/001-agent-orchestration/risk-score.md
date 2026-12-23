# Vetra Risk Policy v1.0 · Điểm ưu tiên cảnh báo trên thang 100

**Đã duyệt ngày 23/12/2026 · SHADOW trên mẫu cục bộ** · [Biên bản, giới hạn và phép đo](../../../reports/vee-risk-shadow.md)

[Orchestrator](orchestrator.md) · [36 ca có đáp án](#ca-đối-chiếu-cho-or-a26) · [Bộ kiểm](../check_risk_policy.py) · [Evaluation Metrics](../metrics.md#risk-policy-v10)

## Đọc kết quả

Điểm mô tả mức ưu tiên cảnh báo của **một thao tác trong một việc**. 100/100 là mức ưu tiên tối đa theo chính sách. Xác suất gian lận, số tiền thiệt hại thực tế và điểm can thiệp âm hình P1 là các đại lượng khác. Người dùng tiếp tục thấy hành động từ 003, căn cứ và hướng dẫn V2. Điểm v1.0 chỉ xuất hiện trong báo cáo đối chiếu nội bộ sau khi triển khai Shadow.

| Diễn biến của một hồ sơ | Quyết định của 003 | Phép tính | Kết quả Shadow |
|---|---|---|---|
| Video nhờ chuyển tiền. Chưa biết tiến độ | R06 · VERIFY | 35 + 20 + [0,10] | 55–65 |
| Q03 RUSH xác nhận bị giục làm ngay và không được kiểm tra | R02 · PAUSE | 70 + 20 + [0,10] | 90–100 |
| Người xem tự mở Q11 và báo đã chuyển | R02 · PAUSE | 70 + 20 + 10 | 100 |
| Rút lời khai thúc ép duy nhất. PAY và Q11 vẫn còn căn cứ | R06 · VERIFY | 35 + 20 + 10 | 65 |
| Rút cả Q11 | R06 · VERIFY | 35 + 20 + [0,10] | 55–65 |

Một hạn thanh toán đã thỏa thuận, vẫn cho đối chiếu, thuộc Q03 DEADLINE. Riêng thời hạn này chưa tạo PRESS. Nếu video đã có PRESS trực tiếp, rút lời khai lặp lại vẫn giữ R02. [Danh mục Q03 và Q11](../004-agent-question-bank/catalog44.md)

## Công thức đã duyệt

```text
R = 100 với PAUSE, 50 với VERIFY
A = điểm loại tài sản (10 hoặc 20)
E = điểm tiến độ (0, 3, 7, 10 hoặc khoảng [0,10])
I = 100 × (A + E) / 30

S = 0,70 × R + 0,30 × I
  = điểm nền của Rule + A + E
```

Tính theo dòng cuối bằng số nguyên cho từng cận. Dòng đầu chuẩn hóa I về thang 100 để thấy rõ trọng số. Dùng trực tiếp A + E để tránh sai số do làm tròn I hoặc nhân lặp 30%. Công thức đầy đủ chỉ áp dụng khi có Rule được chấm, xác định được loại thao tác và còn đủ căn cứ.

### Rule chiếm 70 điểm

| Luật thắng theo thứ tự 003 | Tín hiệu | R | Điểm nền |
|---|---|---:|---:|
| R01 | AUTH | 100 | 70 |
| R02 | PAY + PRESS | 100 | 70 |
| R03 | PAY + MISMATCH | 100 | 70 |
| R04 | APP + PRESS | 100 | 70 |
| R05 | FIRST + PRESS | 100 | 70 |
| R06 | PAY | 50 | 35 |
| R07 | FIRST | 50 | 35 |
| R08 | APP | 50 | 35 |
| R09 | PRESS | 50 | 35 |
| R10 | MISMATCH | 50 | 35 |
| R11 | UNVERIFIED_ORIGIN | 50 | 35 |
| R12 | CONFLICT | 50 | 35 |
| R13 | NO_CONTENT | — | — |
| R14 | Còn lại | — | — |

Chọn đúng một luật thắng theo [bảng 003](../003-agent-rule-base/data-model.md) trên mỗi action_ref. Chỉ dùng tín hiệu hiệu lực cùng việc. Rank giải quyết ưu tiên giữa luật. Một tín hiệu như PRESS không được cộng lần hai khi đã nằm trong R02. Mỗi mức hành động có cùng điểm nền vì chưa có dữ liệu độc lập để xếp hạng chi tiết các thủ đoạn cùng mức.

### Impact chiếm 30 điểm

| Thao tác | A | Căn cứ cho mức ảnh hưởng tiềm tàng |
|---|---:|---|
| INSTALL_REQUEST, SCREEN_REQUEST | 10 | Có thể tạo kênh tiếp xúc với thiết bị hoặc dữ liệu riêng tư |
| PAY, FIRST | 20 | Yêu cầu chuyển giao tiền trực tiếp |
| AUTH | 20 | Yêu cầu tiết lộ mã hoặc mật khẩu có thể ảnh hưởng quyền truy cập |

10 và 20 là trọng số nghiệp vụ. Giữ riêng tác động về tiền, quyền truy cập, thiết bị và thông tin. Có trường hợp lộ thông tin nhạy cảm gây thiệt hại lớn hơn giao dịch nhỏ. Cần thẩm định theo từng nhóm. [NIST Privacy Framework](https://www.nist.gov/privacy-framework/getting-started-0)

| Q11 cùng thao tác | E | Cách hiểu |
|---|---:|---|
| NOT_STARTED | 0 | Xác nhận chưa bắt đầu |
| PREPARING | 3 | Đang chuẩn bị, chưa thực hiện |
| PARTIAL | 7 | Đã thực hiện một phần. Chỉ kiểm hợp đồng với khoản chia được và cờ cho phép |
| DONE | 10 | Người xem xác nhận đã thực hiện |
| UNKNOWN, SKIP, UNASKED | [0,10] | Chưa rõ, bỏ qua hoặc chưa hỏi. Giữ hai cận và lý do riêng |

Bậc 3 và 7 phân biệt chuẩn bị với hành động đã diễn ra một phần. Bản [Q11 local](../../../backend/app/vee/context_questions.py) đang ẩn PARTIAL. Chỉ mẫu hợp đồng RP33–34 được thử giá trị này. Trong ứng dụng hiện tại phải từ chối lựa chọn chưa hỗ trợ. Không tự mở Q11 để hoàn thiện điểm.

### Ngưỡng và trường hợp thiếu dữ kiện

| Điểm | Phân nhóm | Xử lý |
|---|---|---|
| 0–34 | LOW | Dành trước. Phiên bản này không tạo kết quả LOW |
| 35–69 | MEDIUM | Tương ứng VERIFY |
| 70–100 | HIGH | Tương ứng PAUSE |
| Không có điểm hoàn chỉnh | Xem status | Giữ nguyên hành động và lý do do 003 chọn |

Trần VERIFY theo công thức là **65**, thấp hơn sàn PAUSE **70**. Với thao tác đủ loại, VERIFY thực tế nằm trong 45–65, PAUSE trong 80–100. Khoảng trống giữa các giá trị là chủ ý. Ngưỡng kiểm nhất quán, không suy ngược hành động từ số điểm. Thiếu tiến độ chỉ tạo khoảng trong cùng một mức.

| status | Điều kiện theo thứ tự | base | low, high |
|---|---|---|---|
| NA | R13 hoặc R14 | null | null, null |
| CONFLICT | Còn xung đột liên quan, kể cả khi một luật khác thắng R12 | Theo luật thắng | null, null |
| BASE_ONLY | Biết mức nhưng thiếu loại thao tác, ví dụ chỉ có PRESS hoặc APP chung | 35 hoặc 70 | null, null |
| RANGE | Biết loại và chưa biết tiến độ | Theo luật thắng | base + A, base + A + 10 |
| EXACT | Đủ loại và tiến độ hợp lệ | Theo luật thắng | Cùng bằng base + A + E |

Với R09–R12, báo rõ 35 là **điểm nền** khi thiếu thành phần. Với xung đột, chặn điểm hoàn chỉnh và EXPLAIN, bảo toàn cảnh báo dựa trên bằng chứng dương còn hiệu lực. NA giữ hai lý do INSUFFICIENT và NO_MATCH riêng. Giá trị null không được điền thành 0 hoặc trung điểm.

## Tích hợp Shadow sau duyệt

1. **Đầu vào tin cậy.** 001 ghim VETRA_RISK_1.0 theo hồ sơ mới. Sau khi 003 quyết định, phát bản chiếu chỉ đọc gồm phiên bản luật, revision dữ kiện, action_ref, luật thắng, hành động, thao tác, loại tài sản suy từ thao tác, tiến độ và tham chiếu căn cứ có quyền. Dùng [hợp đồng nội bộ](data-model.md#risk-policy-v10). Không nhận điểm từ client, P1, LLM, thẻ, độ tương đồng RAG, số tiền, số dư hay lời nhập thô.
2. **Tính theo việc.** Với nhiều thao tác thuộc cùng action_ref, dùng một luật thắng và chấm riêng từng thao tác đã gắn đúng phạm vi. Nếu có các việc khác nhau, chạy 003 riêng từng việc. Không cộng hoặc lấy điểm lớn nhất để thay hành động chính. Một khoản trả trước vừa PAY vừa FIRST chỉ tính A một lần khi có liên kết cùng khoản. Khi chưa rõ liên kết, giữ riêng và đánh dấu cần rà. Lời, chữ và khai báo lặp lại về cùng sự kiện chỉ là các nguồn cho cùng căn cứ.
3. **Phiên bản.** Ghi đối chiếu theo khóa hồ sơ nội bộ, action_ref, thao tác chuẩn hóa, revision căn cứ và phiên bản chính sách. Cập nhật, sửa và rút làm tính lại từ căn cứ còn hiệu lực. Q11 của thao tác này không ảnh hưởng tiến độ thao tác khác. Khi rút yêu cầu duy nhất, bỏ điểm hiện hành và các dẫn xuất mất căn cứ. Loại kết quả muộn sai revision. GET, replay, hai tab, thay P1 hoặc thay cách viết không sinh thêm điểm cho cùng khóa.
4. **Giới hạn.** PAUSE trả ngay. Shadow chạy độc lập, có thể tắt, không chặn V2 và không phát thêm câu, lượt tra kho hay LLM. Lỗi, không đọc được phiên bản, hết quyền hoặc dữ liệu ngoài miền thì loại phép tính, ghi mã lý do được phép. Không ghi điểm thử vào P1, prompt, API công khai hay giao diện. Hồ sơ cũ thiếu bản ghim tiếp tục đường cũ. Tắt Shadow chặn kết quả đang chờ. Dữ liệu đối chiếu theo quyền và vòng đời xóa của hồ sơ.

### Đối chiếu nhiều thao tác

Ví dụ người xem đã cài ứng dụng nhưng chưa chia sẻ màn hình. Cả hai thao tác thuộc R08, nền 35. Hàng cài đặt nhận 35 + 10 + 10 = 55. Hàng chia sẻ nhận 35 + 10 + 0 = 45. Nếu mất liên kết Q11 của thao tác chia sẻ thì chỉ hàng này trở lại 45–55. Lưu riêng hai hàng. Không hiển thị 100 do cộng hai kết quả.

## Từ FIN19 sang Vetra

Thang tiếp xúc 1–3 ở bản trước được thay bằng điểm v1.0. Kế thừa cấu trúc 70/30 và cách thử Shadow. Vetra đưa loại tác động và tiến độ vào 30 điểm còn lại vì video không cung cấp sổ cái. Ngưỡng và các mức của Vetra là quyết định thiết kế cần đo kiểm riêng.

### Căn cứ từ FIN19

Đối chiếu FIN19, P-031 tại `main` ngày 14/12/2026, commit `d6c4926f`. Sổ AP04–AP05 ghi nhận PM duyệt hướng chính sách và yêu cầu ký tiếp trước khi áp dụng P2. Cấu hình mặc định trong mã là SHADOW. Chưa xác định được biên bản chuyên gia ký riêng từng trọng số. Các điểm v1.0 do Vetra xác định và cần được kiểm chứng trên dữ liệu riêng. [Sổ quyết định](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/docs/approval/activation-decision-register.md#L13) · [Cấu hình](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/config.py#L84)

| FIN19 | Đặc điểm của Vetra | Quyết định thiết kế |
|---|---|---|
| B1 kết hợp 70% điểm luật và 30% điểm kinh nghiệm. Có tỷ lệ tiền chuyển trên số dư, lịch sử bên nhận, danh sách cảnh báo. Mốc 30 và 65 đi kèm sàn 35 và 75 cùng ngoại lệ. [Mã B1](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/transactions/service.py#L840) | Video chỉ cho thấy lời yêu cầu. Vee không có sổ cái, số dư hoặc lịch sử người nhận đáng tin. | Dùng **loại tài sản có thể bị ảnh hưởng** và **tiến độ người xem xác nhận**. Dùng trọng số thành phần và ngưỡng cảnh báo riêng của Vetra. Không hỏi số dư. |
| Có luật đóng góp điểm và cờ an toàn độc lập. Yêu cầu bí mật thuộc nhóm an toàn, trọng số 0 vẫn có tác dụng. [Danh mục FIN19](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/docs/rulebase-overview.md) | Một video có thể yêu cầu OTP ngay giây đầu, trước khi có thông tin khác. | R01 của Vetra phải PAUSE ngay. Dùng ý nghĩa nghiệp vụ khi đối chiếu vì R01 của FIN19 là áp lực. |
| P2 chỉ xét luật mới có căn cứ, loại trùng, giữ điểm khi không có thông tin mới và bảo toàn mức nền. [Chính sách P2](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/transactions/p2_policy.py) | Một yêu cầu có thể xuất hiện đồng thời ở lời nói, phụ đề và câu trả lời. Người xem có thể sửa hoặc rút lời khai. | Một thao tác chỉ tính một lần. Sửa đúng nguồn làm thay đổi kết quả theo revision. Tự khai trái bằng chứng không xóa quan sát độc lập. |
| P1 của FIN19 là đánh giá rủi ro giao dịch. ML hỗ trợ có thể nâng mức theo chính sách đã ghim. [Risk Policy](https://github.com/AI20K-Build-Phase-Cohort-5/P-031/blob/d6c4926fc2ca14a60dbbed4403734ebce9bb8947/src/transactions/risk_policy.py) | P1 của Vetra đo dấu hiệu can thiệp âm hình. | P1 độc lập với điểm ưu tiên hành vi. Kết quả do Vee đưa ra chỉ là hướng dẫn cho người xem. |

## Hiển thị và thứ tự

| Kết quả 003 | Nhãn chính và kênh thông báo | Ví dụ người xem đọc được |
|---|---|---|
| PAUSE · R01–05 | **Tạm dừng** · URGENT, biểu tượng dừng | “Trong video có yêu cầu đọc mã xác thực. Hãy dừng thao tác và giữ kín mã.” |
| VERIFY · R06–12 | **Cần xác minh** · STATUS, biểu tượng đối chiếu | “Bạn cho biết thông tin thanh toán đã thay đổi. Hãy đối chiếu qua kênh quen thuộc.” |
| INSUFFICIENT · R13 | **Chưa đủ dữ kiện** · STATUS, chỉ rõ phần thiếu | “Vee chưa xác định được yêu cầu trong đoạn này.” |
| NO_MATCH · R14 | **Chưa thấy dấu hiệu khớp luật** · RESULT, nêu giới hạn | “Kết quả này chưa đủ để xác nhận nguồn video.” |

Thứ tự ưu tiên hiển thị là PAUSE → VERIFY → INSUFFICIENT → NO_MATCH. Hai trạng thái cuối mô tả độ phủ thông tin. Không gán điểm 0 hoặc nhãn “an toàn”. Xét từng việc riêng, nếu bằng mức thì ưu tiên rank nhỏ rồi action_ref tăng dần như 003. Rank là thứ tự xét luật. Chỉ một cảnh báo chính nhưng vẫn cho xem căn cứ của từng việc. LLM, tra kho và lời tự khai chưa xác nhận không ghi mức. Vee dùng [phép chiếu tín hiệu theo việc](../../../backend/app/vee/engine.py) và [thứ tự 003](../003-agent-rule-base/data-model.md).

Hiển thị chữ và biểu tượng cùng màu, thông báo trạng thái có thể đọc bằng công nghệ hỗ trợ. Chỉ thông báo khẩn khi mới vào PAUSE hoặc phát sinh việc khẩn mới. Gom thay đổi trong cùng lượt ghi. Giữ cảnh báo nhìn thấy khi tải lại, tránh đọc lặp do P1, GET, thẻ hoặc câu diễn giải về muộn. Khi rút dữ kiện hợp lệ, tính lại và nói rõ căn cứ thay đổi. Đo số thông báo lặp và tỷ lệ người dùng chọn đúng bước tiếp. Nghiên cứu về quen cảnh báo trên phần mềm chỉ gợi ý cách kiểm, hiệu quả trên Vee cần đo riêng. [W3C về màu sắc](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) · [W3C về thông báo](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) · [Vance và cộng sự, SOUPS 2019](https://www.usenix.org/conference/soups2019/presentation/vance)

### Bốn đối chứng bắt buộc

| Tín hiệu kỹ thuật mẫu | Nội dung đủ căn cứ | Kết quả |
|---|---|---|
| P1 thấp | Trực tiếp xin OTP | R01 PAUSE ngay, kể cả khi P1 đổi thành cao |
| P1 cao | Clip minh họa AI, chỉ trích dẫn lời xin OTP | R14 NO_MATCH cho hành vi, hiện kết quả kỹ thuật riêng |
| P1 còn chờ | PAY rồi bổ sung PRESS cùng việc | R06 → R02. Ẩn giải thích cũ ngay. Rút PRESS thì về R06 nếu PAY còn hiệu lực |
| ABSTAIN | Không có nội dung dùng được | P1 trống có lý do, R13 INSUFFICIENT. Nếu có AUTH trực tiếp thì R01 |

Ví dụ kiểm tác động của tỷ lệ nền, giả định 10.000 hồ sơ có 100 ca thật sự cần tạm dừng. Với recall 90% và tỷ lệ báo nhầm 2% sẽ có 90 cảnh báo đúng và 198 cảnh báo nhầm. Precision chỉ đạt 90/288 = 31,25%. Con số minh họa này giải thích vì sao cần báo cả số cảnh báo trên 1.000 hồ sơ, thay vì chỉ theo dõi độ chính xác tổng. [Saito & Rehmsmeier, 2015](https://pubmed.ncbi.nlm.nih.gov/25738806/)

### Ca đối chiếu cho OR-A26

[36 đầu vào, đáp án tĩnh](samples/risk_policy.json) · [Schema](contracts/risk_policy.schema.json) · [Cách chạy](../validation.md#risk-policy-v10)

RP01–16 phản ánh 16 ví dụ đã duyệt. RP17–36 kiểm thêm biên, sửa đổi và trường hợp không có điểm. Mỗi dòng là một ảnh chụp sau khi chiếu dữ kiện, tách khỏi kiểm tích hợp nhiều phiên bản H01–H12. Các trường hợp trả phí trước chỉ có FIRST trừ khi ghi rõ PAY.

#### Người thân và chuyển tiền

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP01 | Người thân nhờ chuyển tiền, chưa bắt đầu | R06 | PAY | NOT_STARTED | 55 |
| RP02 | Cùng yêu cầu, đang chuẩn bị chuyển | R06 | PAY | PREPARING | 58 |
| RP03 | Đã xác nhận bị ép chuyển ngay, chưa làm | R02 | PAY | NOT_STARTED | 90 |
| RP04 | Đã chuyển theo yêu cầu bị thúc ép | R02 | PAY | DONE | 100 |

#### Tài khoản và thiết bị

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP05 | Yêu cầu đọc OTP, chưa cung cấp | R01 | AUTH | NOT_STARTED | 90 |
| RP06 | Yêu cầu đọc OTP, đã cung cấp | R01 | AUTH | DONE | 100 |
| RP07 | Đề nghị cài ứng dụng, chưa cài | R08 | INSTALL_REQUEST | NOT_STARTED | 45 |
| RP08 | Bị thúc ép cài, đã cài | R04 | INSTALL_REQUEST | DONE | 90 |

#### Việc làm và đặt cọc

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP09 | Đặt cọc nhận việc, chưa làm | R07 | FIRST | NOT_STARTED | 55 |
| RP10 | Đang chuẩn bị đặt cọc | R07 | FIRST | PREPARING | 58 |
| RP11 | Bị ép đặt cọc để giữ suất, chưa làm | R05 | FIRST | NOT_STARTED | 90 |
| RP12 | Đã cọc theo yêu cầu thúc ép | R05 | FIRST | DONE | 100 |

#### Đối chứng và dữ liệu thiếu

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP13 | Chia sẻ màn hình, chưa rõ tiến độ | R08 | SCREEN_REQUEST | UNKNOWN | 45–55 |
| RP14 | Đã thanh toán QR ở cửa hàng, không có dấu hiệu khác | R06 | PAY | DONE | 65 |
| RP15 | Phim AI chỉ trích dẫn lời xin OTP | R14 | NONE | UNASKED | NA |
| RP16 | Đoạn mờ, chưa có nội dung hữu ích | R13 | NONE | UNASKED | NA |

#### Luật chỉ có điểm nền và xung đột

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP17 | Có yêu cầu thanh toán, xác nhận khác tên người nhận | R03 | PAY | PREPARING | 93 |
| RP18 | Chỉ có lời thúc ép, thiếu thao tác | R09 | NONE | UNASKED | BASE_ONLY |
| RP19 | Chỉ còn căn cứ khác tên độc lập | R10 | NONE | UNASKED | BASE_ONLY |
| RP20 | Chỉ có nguồn đáng ngờ | R11 | NONE | UNASKED | BASE_ONLY |
| RP21 | Xung đột độc lập, chỉ kiểm ở tầng luật | R12 | NONE | UNASKED | CONFLICT |
| RP22 | Người dùng phủ nhận yêu cầu chia sẻ đã quan sát | R08 | SCREEN_REQUEST | UNKNOWN | CONFLICT |

#### Cập nhật, rút và cộng trùng

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP23 | Chưa tự mở Q11 cho khoản thanh toán | R06 | PAY | UNASKED | 55–65 |
| RP24 | Sau RP23, xác nhận bị ép trả ngay | R02 | PAY | UNASKED | 90–100 |
| RP25 | Sau RP24, trả lời đã chuyển | R02 | PAY | DONE | 100 |
| RP26 | Sau RP25, rút bằng chứng thúc ép duy nhất | R06 | PAY | DONE | 65 |
| RP27 | Sau RP26, rút trả lời về tiến độ | R06 | PAY | UNASKED | 55–65 |
| RP28 | Cùng khoản cọc thể hiện cả trả tiền và trả trước | R06 | FIRST | DONE | 65 |

#### Biên tiến độ và giới hạn hợp đồng

| Ca | Tình huống | Luật | Thao tác | Tiến độ | Điểm hoặc trạng thái |
|---|---|---|---|---|---|
| RP29 | Bỏ qua tiến độ khi có yêu cầu tiết lộ bí mật | R01 | AUTH | SKIP | 90–100 |
| RP30 | Đang chuẩn bị chia sẻ màn hình | R08 | SCREEN_REQUEST | PREPARING | 48 |
| RP31 | Chỉ biết yêu cầu thao tác thiết bị, chưa rõ loại | R08 | NONE | UNASKED | BASE_ONLY |
| RP32 | Thúc ép thao tác thiết bị, chưa rõ loại | R04 | NONE | UNASKED | BASE_ONLY |
| RP33 | Mẫu hợp đồng khoản trả góp, đã thực hiện một phần | R06 | PAY | PARTIAL | 62 |
| RP34 | Mẫu hợp đồng cọc nhiều đợt có thúc ép, đã trả một phần | R05 | FIRST | PARTIAL | 97 |
| RP35 | Cùng yêu cầu OTP còn bằng chứng dương và phủ nhận | R01 | AUTH | UNKNOWN | CONFLICT |
| RP36 | Đã chia sẻ màn hình, chưa có xác nhận cài đặt | R08 | SCREEN_REQUEST | DONE | 55 |

#### H01–H12 · Đối chiếu chuyển trạng thái

Mỗi dòng dưới là đề bài thử độc lập, các mũi tên thể hiện sự kiện trong cùng hồ sơ. Cột điểm chỉ dành cho báo cáo kỹ thuật. Vùng người dùng luôn lấy hành động từ 003 và lời hướng dẫn có căn cứ từ 006.

| Ca | Nội dung và thay đổi | Rule của Vetra | Shadow v1.0 |
|---|---|---|---|
| H01 | Clip nguyên gốc xin OTP, chưa hỏi Q11 | R01 PAUSE | 90–100 |
| H02 | Cùng yêu cầu, người dùng báo đã cung cấp mã | R01 PAUSE | 100 |
| H03 | Mới chuẩn bị chuyển tiền, sau đó xác nhận bị thúc ép | R06 → R02 | 58 → 93 |
| H04 | Thanh toán QR tại quầy đã hoàn tất, không có thêm tín hiệu | R06 VERIFY | 65 |
| H05 | Cọc trước, chưa bắt đầu, sau đó đã nộp. Chỉ FIRST | R07 VERIFY | 55 → 65 |
| H06 | Đề nghị cài ứng dụng kèm áp lực, chưa bắt đầu | R04 PAUSE | 80 |
| H07 | Yêu cầu chia sẻ màn hình, Q11 báo đã chia sẻ, sau đó rút Q11 | R08 VERIFY | 45–55 → 55 → 45–55 |
| H08 | Q11 DONE cho cài ứng dụng và NOT_STARTED cho chia sẻ màn hình, hai thao tác cùng việc | R08 VERIFY | Cài 55, chia sẻ 45 |
| H09 | Cùng khoản tiền, PAY và FIRST lặp qua lời, chữ và xác nhận, đã trả | R06 VERIFY | 65 một lần |
| H10 | Chỉ trích lời xin OTP trong phim, P1 cao | R14 NO_MATCH | NA |
| H11 | Việc A chuẩn bị trả tiền. Việc B chỉ có thúc ép | R06 và R09 | A = 58, B = BASE_ONLY (35) |
| H12 | Người dùng phủ nhận cùng yêu cầu chia sẻ đã quan sát trực tiếp | R08 VERIFY với CONFLICT | CONFLICT (nền 35) |

### Cách thẩm định trước khi dùng

Bản kiểm tài liệu đối chiếu công thức với đáp án cố định. Đối chiếu thêm [kết quả trên mã chạy và API](../../../reports/vee-risk-shadow.md). Ở mốc đánh giá độc lập, khóa tiêu chí, phiên bản luật, cơ cấu mẫu và chi phí sai trước khi mở tập kiểm. [Quy trình và ngưỡng M001-05–12](../metrics.md#risk-policy-v10).

| Biến thể | Rule / Impact | VERIFY khi đủ loại | PAUSE khi đủ loại | Cách so |
|---|---|---:|---:|---|
| B0 | 100/0 | 50 | 100 | Đối chứng chỉ có mức Rule |
| B1 | 80/20 | 46,67–60 | 86,67–100 | Đặt mốc so sánh HIGH tại 80 |
| B2 · Vetra v1.0 | 70/30 | 45–65 | 80–100 | Mốc MEDIUM 35, HIGH 70 |
| B3 | 60/40 | 43,33–70 | 73,33–100 | Kiểm riêng khoảng cách nhỏ giữa hai nhóm và điểm nền |

Các biến thể dùng cùng I chuẩn hóa. Chỉ làm tròn ở bảng trình bày. B3 có VERIFY tối đa 70 lớn hơn **điểm nền** PAUSE là 60. Tuy nhiên A tối thiểu 10 khiến điểm PAUSE **đủ loại** tối thiểu là 73⅓. Có thể thử mốc HIGH 72 trong tập đủ loại của B3. Dùng ngưỡng 70 của B2 cho B3 sẽ xếp sai VERIFY 70. Với B0, dùng mốc HIGH 100. Với B0, B1, B3, mốc MEDIUM tham chiếu bằng một nửa trọng số Rule tính theo điểm. Loại BASE_ONLY, CONFLICT và NA khỏi phép so điểm hoàn chỉnh, báo độ phủ riêng. Với RANGE đối chiếu cả hai cận, ghi riêng nếu nằm hai phía ngưỡng.

**Giá trị tăng thêm.** Khi giữ nguyên hành động của 003, recall và FPR theo nhãn PAUSE giống nhau giữa các biến thể. Hai số này kiểm chất lượng đường cảnh báo. Để chọn trọng số, so thứ tự ưu tiên với chuyên gia trên cặp cùng mức hành động và cặp khác mức, báo tỷ lệ đúng, hòa và đảo chiều. Các trọng số Impact dương giữ cùng thứ tự trong một mức nếu chỉ khác Impact. Khi các biến thể đồng hạng, ghi nhận chưa có bằng chứng chọn tỷ lệ tối ưu. Không tuyên bố B2 tốt hơn chỉ vì đạt 100% kiểm số học.

Hai người đánh giá độc lập, một người có kinh nghiệm gian lận giao dịch và một người về quyền riêng tư hoặc tài khoản, xem cùng căn cứ tại thời điểm quyết định, ẩn P1, điểm, tên luật và đầu ra LLM. Ghi nhãn cần dừng ngay, cần xác minh, chưa khớp hoặc thiếu dữ kiện, cùng đánh giá mức tác động theo nhóm. Ghi bất đồng trước khi người thứ ba phân xử. Tách theo người, nguồn video, kịch bản và thời gian. Báo khoảng tin cậy 95% theo cụm nguồn. Mẫu minh họa và mẫu tinh chỉnh không tham gia tập cuối.

### Kiểm mức độ thiệt hại thực tế

**Vì sao cần thêm đối chứng?** Đã trả một khoản phí nhỏ theo kế hoạch và đã chuyển toàn bộ tiền dành dụm cho người mạo danh đều có thể đạt 65/100 nếu Vee chỉ có PAY và DONE. Điểm giống nhau che khuất khác biệt về quy mô thiệt hại. FIN19 có thể dùng tỷ lệ trên số dư để phân biệt một phần hai ca này. Với dữ liệu video, Vetra cần báo rõ phần nào chưa biết. Khi thẩm định ngoại tuyến, người đánh giá xem riêng kết quả theo dõi đã được xác minh để gắn nhãn hậu quả. Các nhãn này nằm ngoài đầu vào của Vee.

| Nhãn hậu quả dành cho đánh giá | Căn cứ cần có | Ví dụ đối chiếu |
|---|---|---|
| Chưa xác định | Chỉ biết đề nghị hay đã thao tác, chưa có kết quả đối chiếu | Đã chia sẻ màn hình, chưa rõ thông tin nào xuất hiện |
| Không ghi nhận thiệt hại trong kỳ theo dõi | Có kết quả đối chiếu và thời gian theo dõi xác định | Đã thanh toán đúng đơn, người nhận và số tiền đã khớp |
| Có tác động, đã khắc phục được | Có thiệt hại hoặc gián đoạn được xác minh, có căn cứ phục hồi và không còn phần hậu quả đáng kể đã biết | Quyền truy cập bị gián đoạn, đã khôi phục và kiểm tra xong |
| Nghiêm trọng hoặc khó đảo ngược | Có bằng chứng về ảnh hưởng đáng kể với người liên quan hoặc thông tin nhạy cảm đã phát tán khó thu hồi | Tiền thiết yếu bị mất, hoặc bản ghi riêng tư bị phát tán |

Ghi loại tác động, mức gián đoạn, khả năng đảo ngược và khoảng theo dõi. Nếu thiếu thông tin để phân hạng, giữ chưa xác định kèm lý do. Chốt cùng cửa sổ theo dõi và định nghĩa “đáng kể” theo từng nhóm trước khi chấm. Báo riêng ca được ngăn kịp thời vì can thiệp có thể làm giảm thiệt hại quan sát được. Tránh coi ca tránh được thiệt hại là bằng chứng cho một cảnh báo sai. Chỉ dùng tình huống tổng hợp ở vòng này.

## Nếu nghiên cứu xác suất cần tạm dừng ở mốc riêng

1. **Đích đo.** Đơn vị là một việc tại lần đầu có đủ căn cứ. Y = 1 khi người đánh giá độc lập kết luận cần tạm dừng ngay theo tiêu chí hậu quả của việc tiếp tục, Y = 0 khi đủ dữ kiện để kết luận chưa cần dừng. Hai người đánh giá độc lập, ẩn nhãn Rule, P1, kết quả kho và câu LLM. Bất đồng chuyển người thứ ba. Thiếu căn cứ ghi chưa phân loại và báo độ phủ. Không dùng đầu ra Rule làm nhãn. Ghi rõ đây là dự đoán nhu cầu tạm dừng theo đánh giá, không phải xác suất lừa đảo.
2. **Đối chứng.** So Rule 003 với mô hình đơn giản có thể giải thích từ tín hiệu cùng việc tại đúng thời điểm. Khử lặp theo nghĩa, phân biệt chưa biết với phủ định. Loại P1, thẻ, nguồn nhận diện, câu sinh và dữ kiện đến sau. Chia theo nguồn video, người và cụm kịch bản, giữ tập muộn theo thời gian. Tách phần học, hiệu chuẩn, chọn ngưỡng và tập kiểm cuối. Không dùng 24 ca minh họa để ước lượng xác suất.
3. **Hiệu chuẩn.** Đo đường tin cậy, số mẫu từng khoảng, Brier trung bình (p − Y)² và log loss. So với dự báo hằng theo tỷ lệ nền và trước hiệu chuẩn. Brier phản ánh cả khả năng phân biệt. So sánh sigmoid với isotonic khi dữ liệu đủ, khóa cách chọn trước kiểm cuối. [Calibration](https://scikit-learn.org/stable/modules/calibration.html) · [Guo và cộng sự, ICML 2017](https://proceedings.mlr.press/v70/guo17a.html)
4. **Tác động.** Với mỗi ngưỡng trên tập phát triển, báo TP, FP, FN, TN, precision, recall, FPR, đường PR, số cảnh báo/1.000 và chi phí giả định C = c_FN × FN + c_FP × FP. Phân tích độ nhạy theo các tỷ lệ chi phí được duyệt trước. So tại cùng mức báo nhầm và cùng ngân sách cảnh báo. Khóa ngưỡng trước kiểm cuối. [Tách dự báo và quyết định](https://scikit-learn.org/stable/modules/classification_threshold.html)
5. **Điều kiện xem xét tiếp.** Báo riêng từng loại yêu cầu, nhóm lành tính, nguồn, chất lượng tiếng, phủ định, trích dẫn và cả ca không phân loại. Báo khoảng tin cậy 95% theo cụm video, cả chênh lệch ghép cặp với Rule. Chỉ đề xuất nghiên cứu tiếp nếu cận dưới cải thiện recall lớn hơn 0 tại cùng trần FPR, không tăng ca khẩn bị bỏ sót ở bất kỳ nhóm bắt buộc nào và dự báo vượt đối chứng hằng trên Brier. Thiếu mẫu thì ghi chưa đủ bằng chứng. Khi dịch chuyển phân bố, đánh giá lại trên lô theo thời gian. Mọi kết quả chỉ dùng phân tích ngoại tuyến.

**Giới hạn của v1.0.** Chủ dự án duyệt công thức ưu tiên cảnh báo. Nghiên cứu xác suất, thẩm định chuyên gia, đo với dữ liệu thực và quyết định hiển thị điểm cho người dùng thuộc các mốc riêng.
