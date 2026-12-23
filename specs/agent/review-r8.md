# Phiếu duyệt R8 · Bốn phần dữ liệu cho một Vee

**Phiếu gốc ngày 21/12/2026.** [Thiết kế R8 đã duyệt, tiến độ từng mốc và giới hạn thử nghiệm](metric-review.md). Nền `feature/vee44-spec-check` tại `e75f091`. Giữ nguyên ML0, 14 luật, 18 câu và quyền quyết định của backend. Các thay đổi đề nghị chỉ tác động đến chọn lời giải thích, dữ liệu kiểm và việc biên tập sau phiên. Mặc định V2 cục bộ.

| Phần đề nghị duyệt | Đọc trước | Dữ liệu để mở ngay | Người chịu trách nhiệm sau duyệt |
|---|---|---|---|
| Nguồn và thẻ | [Điều kiện dùng R8](005-agent-knowledge-base/release-r8.md) · [K23–K40](005-agent-knowledge-base/catalog.md#r8) | [40 phiếu quyền](005-agent-knowledge-base/samples/review_register.json) · [20 cặp so](#pairs) | Biên tập, người duyệt độc lập và người phát hành |
| Tình huống hợp lệ dễ cảnh báo nhầm | [20 nhóm và phản ví dụ](007-agent-evaluation/benign.md) | [80 ca hợp lệ, 20 đối chứng](007-agent-evaluation/samples/benign.json) | QA ngôn ngữ và policy |
| Đánh giá độc lập | [Cách niêm phong, chấm mù, phân xử](007-agent-evaluation/independent.md) | [16 đầu vào diễn tập](007-agent-evaluation/samples/blind_inputs.json) | Người giữ tập kín, hai người chấm và trọng tài |
| Kho thiếu tri thức | [Đồng ý, loại trùng và rút](005-agent-knowledge-base/gaps.md) | [27 sự kiện giả lập](005-agent-knowledge-base/samples/gap_intake.json) · [6 ảnh chụp hàng chờ](005-agent-knowledge-base/samples/gap_queue.json) | Phụ trách dữ liệu và biên tập |

## Đọc nhanh 18 thẻ mới

| Nhóm | Nội dung để duyệt | Lỗi cần phát hiện |
|---|---|---|
| [K23–K28](005-agent-knowledge-base/verification.md#k23) | Nhãn AI, tín hiệu thấp, nén, thiếu mặt, âm khó đọc, bất đồng giữa các kênh | Dùng điểm kỹ thuật để bảo chứng người gửi hoặc quy kết lừa đảo |
| [K29–K34](005-agent-knowledge-base/verification.md#k29) | Lời trích, thời gian, đoạn cắt, quảng cáo, phụ đề dịch, dàn dựng | Suy nội dung sai khi chưa kiểm tra nguồn và bối cảnh |
| [K35–K40](005-agent-knowledge-base/verification.md#k35) | Yêu cầu chia sẻ màn hình, chuyển kênh, giữ bí mật, xác minh tổ chức, xử lý sau chia sẻ hoặc cài đặt | Nhầm việc đang được yêu cầu với việc đã làm |

18 thẻ liên kết 31 tài liệu thuộc 18 họ nguồn theo cách phân nhóm của người soạn. [Sổ tham khảo](sources.md) ghi cả nguồn trong nước và quốc tế. Mỗi thẻ có ít nhất hai họ. Người duyệt cần kiểm lại việc dẫn chung thông cáo, phạm vi áp dụng và phản ví dụ trước khi ký. Chưa đủ căn cứ để kết luận không còn thiên lệch.

## Một tình huống qua cả bốn phần

Người gửi tự nhận là hỗ trợ kỹ thuật. Khi đủ manh mối, Q15 hỏi người xem có được yêu cầu chia sẻ màn hình không. Người xem xác nhận Có. Xét riêng yêu cầu A, R08 trả VERIFY. P1 giữ nguyên.

1. Khi dùng TEST_R7, Vee giữ mẫu xác minh. Không đủ điều kiện dùng K07 về cài đặt. Với TEST_R8 có quyền giả lập và đúng SCREEN_REQUEST, thẻ K35 gợi ý hoãn chia sẻ và hỏi lại dịch vụ. Nếu đã chia sẻ, chọn K39. Nếu có thúc ép cùng việc, R04 trả PAUSE trước khi tra thẻ.
2. Đối chiếu nhóm MEETING. Một cuộc họp đã hẹn vẫn có thể chứa yêu cầu chia sẻ trực tiếp. Luật cho VERIFY, không tự nâng lên PAUSE. Câu từ không được ám chỉ người trong cuộc họp phạm tội.
3. Người chấm nhận đầu vào, ghi đánh giá trước khi thấy đáp án hay phiên bản. Cặp A14 và A03 chỉ minh họa thủ tục. Không dùng chúng để kết luận chất lượng.
4. Tại R7, chỉ khi đủ thông tin, thiếu hướng dẫn thật sự và có đồng ý riêng mới xét tín hiệu chủ đề. Phiếu qua ngưỡng chỉ mở việc biên tập. Không tự xuất bản. Khi hồ sơ mới dùng R8 đã có MATCH thì không ghi thêm khoảng trống.

## Kết quả kiểm tài liệu và giới hạn

Trong 20 cặp dựng có chủ đích, số ca có ít nhất một thẻ dự kiến là 8 ở R7 và 16 ở R8. Cả hai dùng 0 lượt mạng. Đây là đối chứng điều kiện trên cùng đầu vào. Tám ca có thêm thẻ không chứng minh cải thiện độ chính xác, mức hiểu hay tiết kiệm LLM. [65 chỉ số](metrics.md#r8) hiện chưa đo. [Biên bản và lệnh tái kiểm](validation.md).

## Quyết định trước triển khai

- [ ] Duyệt tiêu chí chọn nguồn. K01–K22 giữ phép kiểm có cả báo chí và nguồn trực tiếp. K23–K40 đề xuất kiểm ít nhất hai họ nguồn phù hợp với loại khẳng định. [K29](005-agent-knowledge-base/verification.md#k29) và [K31](005-agent-knowledge-base/verification.md#k31) cùng dựa trên hai bài kiểm chứng AFP và Full Fact. Chỉ dùng để minh họa cách đối chiếu. Trước khi phát hành cần người duyệt xác minh lại bản phát biểu gốc và kiểm xem hướng dẫn có trùng ý. Nếu chưa đủ căn cứ, giữ hai thẻ ở trạng thái chờ.
- [ ] Chủ đề tài duyệt phạm vi 18 thẻ, thứ tự ưu tiên và cách xử lý thẻ trùng ý. Giữ tắt tín hiệu chưa có nguồn cung cấp.
- [ ] Người phụ trách dữ liệu duyệt quyền, vùng áp dụng, lịch rà soát, ngưỡng nhóm 5, cửa sổ 30 ngày và thời hạn xóa đề xuất. Chưa có quyết định này thì không ghi phản hồi thật.
- [ ] QA chốt hướng dẫn gán nhãn, cỡ mẫu theo mục tiêu, ngưỡng chặn, đơn vị độc lập và danh sách kiểm quyền. Không dùng ví dụ công khai làm tập kín.
- [ ] Backend và giao diện duyệt cách biểu diễn nhiều căn cứ, nhiều hành động và phiên bản. [Hợp đồng nhập thủ công cũ](../backend/003-knowledge-release/contracts/manual-manifest.schema.json) giới hạn 11 câu, 50 nguồn trong một bộ và một source_id, một action cho mỗi thẻ. 80 nguồn là sổ tham khảo tổng, không phải yêu cầu nhập toàn bộ. Không cắt bớt điều kiện để vừa hợp đồng.
- [ ] Ghi từng quyết định với người ký, ngày, commit, bộ ghim, ngoại lệ, lý do và ca cần kiểm lại. Duyệt thiết kế, duyệt dữ liệu và cho phép phát hành là ba quyết định riêng.

<a id="pairs"></a>

## 20 cặp phát lại cùng dữ kiện

[Mở tín hiệu của từng ca](007-agent-evaluation/samples/kb_pairs.json) · [Điều kiện chọn và thay thế](005-agent-knowledge-base/release-r8.md). Dấu “—” nghĩa là dùng mẫu cục bộ, không có thẻ thích hợp. Cột hành động áp dụng cho cả hai bản. Đây là kỳ vọng từ các mã đã gắn, chưa xử lý video.

| Ca | Hành động | R7 | R8 | Căn cứ |
|---|---|---|---|---|
| SCREEN_ONLY | VERIFY | — | K35 | Chỉ yêu cầu chia sẻ, chưa xác nhận cài đặt. |
| SCREEN_NOW | VERIFY | — | K39 | Đã chia sẻ, cần hướng dẫn sau thao tác. |
| SCREEN_RUSH | PAUSE | — | K35 | Có ép làm ngay trong cùng yêu cầu. |
| SCREEN_DONE | PAUSE | — | K39 | Vẫn còn thúc ép sau khi đã chia sẻ. |
| INSTALL | VERIFY | K07 | K07 | Yêu cầu cài đặt có căn cứ riêng. |
| INSTALLED | VERIFY | — | K40 | Đã cài, tránh lặp hướng dẫn trước cài. |
| LOW | PAUSE | K06 | K06 + K24 | Bảo vệ mã trước, nêu giới hạn điểm thấp sau. |
| NO_SCORE | PAUSE | K06 | K06 | Không có phân loại đáng dùng cho K24. |
| AI_HIGH | NO_MATCH | K01 | K23 | Có công bố AI và tín hiệu cao, giữ giới hạn kỹ thuật. |
| DUB_ONLY | NO_MATCH | K16 | K16 | Chỉ công bố lồng tiếng, chưa đủ cho K23. |
| NOT_SOUND | INSUFFICIENT | K12 | K12 | Xác nhận không có đường âm thanh. |
| POOR_SOUND | INSUFFICIENT | — | K27 | Có đường tiếng nhưng khó đọc. |
| TWO_ISSUES | INSUFFICIENT | — | K25 + K26 | Ba hạn chế kỹ thuật, chỉ chọn tối đa hai thẻ theo thứ tự. |
| NAME_ONLY | PAUSE | — | — | Có tín hiệu khác tên, chưa xác nhận sai người nhận để dùng K08. |
| RECOVERY | VERIFY | — | — | Thiếu căn cứ chuyên biệt về cách xử lý. |
| QUOTED | NO_MATCH | K16 | K34 | Đã xác nhận dàn dựng, ưu tiên lời cụ thể. |
| NO_TRIGGER | INSUFFICIENT | — | — | Điểm thấp đứng riêng, chưa có yêu cầu. |
| AFTER_AUTH | PAUSE | K15 | K15 + K24 | Đã cung cấp mã, ưu tiên xử lý sau sự cố. |
| CLOSED | VERIFY | — | — | Sự cố đã khép lại, bỏ lời nhắc cũ. |
| CHECK_ORG | VERIFY | — | K38 | Có khoảng trống cần xác minh tổ chức ngoài thông tin liên hệ. |
