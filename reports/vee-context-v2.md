# Vee V2 · Hội thoại nhiều lượt và truy hồi có nguồn

Ngày 28/12/2026 · [C04–C05 và T021–T032](../specs/agent/001-agent-orchestration/context-v2/tasks.md) · [Điều kiện nghiệm thu](../specs/agent/001-agent-orchestration/context-v2/spec.md#success-criteria) · [Mốc C01–C03](vee-context-p0.md)

**Giữ Vee V2 ở chế độ thử và tiếp tục cho người dùng xác nhận.** Mỗi khi lệnh sửa hoặc rút đã được xác nhận đúng, máy chủ giữ đúng trạng thái ở 24/24 nhánh. Trước xác nhận, API xác định đúng thao tác và đích ở 13/21 lượt cần đề xuất. Câu nhắc tiếp theo vẫn là điểm yếu. Chưa đủ căn cứ đưa Gemini vào luồng phục vụ hoặc thay bộ truy hồi.

**Đã gửi đủ 68 lượt sinh đủ điều kiện và nhận 62/62 vector hợp lệ.** Sau 52 lượt Gemini 3.6 Flash, [Gemini 3.5 Flash-Lite](#flash-lite) xử lý 16 lượt hiểu còn lại. Lite hiểu đúng 5/7 phản hồi hợp lệ, tương đương 5/16 lượt đã gửi khi giữ cả lỗi và lượt bị loại. M2 đúng 4/16 trên cùng nhóm. Cả 5 lượt Lite hiểu đúng đều thuộc nhóm thay đổi hoặc từ chối. Chưa có câu nhắc nào đúng ở bốn cặp này.

Không còn lượt chờ. Trong 74 lượt sinh tối đa, 6 lượt xếp lại G3 chỉ phát sinh nếu có lỗi thứ tự, đợt này không có. Sổ có 130 yêu cầu duy nhất. Không gửi lại lượt lỗi, lượt hết giờ hay phiên cũ. Hai model nhận các nhóm câu khác nhau, nên chỉ so từng model với cách cục bộ trên cùng lượt.

| Câu hỏi | Kết quả quan sát | Cách sử dụng |
|---|---|---|
| Bộ nhớ có cản phản hồi sớm không? | 12/12 phép so P95 đạt, tăng cao nhất 6,772%. | Giữ P1 và Rule độc lập. PAUSE không đợi mô hình. |
| Có thể tự hiểu và ghi lại lời người dùng chưa? | M2 chỉ đúng cả vai, đích và cực tính ở 10/21 đề xuất cần có. Không phương pháp cục bộ nào đạt đủ bốn lượt trong một cặp. | Giữ lệnh xác nhận tay. Sửa phân biệt chủ thể, rút và phủ định trên bộ dev mới. |
| Tìm kiếm có cần ngữ cảnh không? | Thêm ngữ cảnh giúp hạng đầu thô tăng từ 6/8 lên 7/8 nhưng không tăng số lần chọn đúng sau ngưỡng. Lọc nghiệp vụ loại một mục sai tiến độ. | Giữ điều kiện cứng về thao tác, tiến độ và quyền trước khi dùng nguồn. |
| Nên chọn bộ tìm kiếm nào? | Với ngưỡng đã khóa, Dense giữ 7/8, BM25 giữ 6/8, RRF giữ 2/8. Kết quả Dense phụ thuộc ngưỡng hiệu chỉnh. | Chưa đổi thuật toán, cách chia hoặc số chiều. |
| Có phát hành câu do Gemini sinh được chưa? | G4a qua kiểm 1/8 lượt đã gửi. Sau cả ngưỡng RRF còn 0/8 trên kế hoạch. G4b qua kiểm 0/4. | Chỉ kiểm các cách diễn đạt đã được cho phép trong phòng thử. |

## Đọc đúng mẫu số

Đây là đợt **thăm dò** trên 12 họ tình huống tổng hợp mới, 2 nhánh mỗi họ, 2 lượt cần hiểu mỗi nhánh. Đã đối chiếu nội dung và dấu của các lần trước ở máy. Mẫu chưa được hai người chấm độc lập và phân xử theo [007](../specs/agent/007-agent-evaluation/). Không suy rộng sang khách hàng thật hoặc tập kiểm định cuối. Báo cáo áp dụng cho mã đã khóa và các bản ghi dưới đây.

- [C04](../specs/agent/001-agent-orchestration/context-v2/evaluation.md) tách đầu vào khỏi nhãn. M0 chỉ đọc câu hiện tại, M1 thêm thông tin gần nhất, M2 dùng các dữ kiện còn hiệu lực. G1 là đề xuất của Gemini, chỉ chấm ở máy. Tỷ lệ đúng cả cặp đòi đủ bốn quyết định, tỷ lệ đúng toàn bộ còn kiểm thay đổi trạng thái và vòng đời.
- [C05](../specs/agent/001-agent-orchestration/context-v2/grounding.md) dùng trạng thái chuẩn sau xác nhận để cô lập lỗi truy hồi khỏi lỗi hiểu. Có 8 nhánh cần tra cứu thuộc 4 họ, 4 nhánh đủ điều kiện thử thiếu thẻ và 12 nhánh dừng vì luật, PAUSE, mơ hồ, thu hồi hoặc phạm vi. Chỉ 8 nhánh tra cứu được dùng để so hạng. Truy vấn sau viết lại có mẫu số riêng.
- Khi đối chiếu nhóm dự kiến với lý do dừng, [hàm phân tuyến](../scripts/vee_context/lesson.py) gắn `rule` cho 2 nhánh NO_MATCH và `ambiguous` cho 3 nhánh. Ma trận nhãn có 3 nhánh chỉ cần luật và 2 nhánh mơ hồ. Một ca rút tiến độ vẫn còn Q07, có hành động INSUFFICIENT đúng như nhãn và không đặt thêm câu hỏi. Bộ thử gom ca đó vào `ambiguous` do chỉ đặt tên `rule` cho NO_MATCH. Không suy số lần hỏi hoặc đúng lý do từ tỷ lệ không trả thẻ.
- Hai thí nghiệm dùng chung tình huống đã khóa. RAG thử với văn bản giáo dục tự soạn, không đưa lời từ hồ sơ, TEST_R8 hay đầu ra giả lập tới Google. Tách nhánh không có kho, nhánh có gói nguồn nhưng chưa qua ngưỡng, và nhánh đi hết các kiểm tra. Không nhân các tỷ lệ này thành điểm đúng đầu cuối.

## Hội thoại cục bộ

[Luồng HTTPS](../scripts/vee_context/local.py) chạy 355 yêu cầu trên PostgreSQL thử tách biệt. Mỗi cặp có hai nhánh cùng tiền đề. Chấm trước khi xác nhận và sau câu hỏi tiếp. Lượt có lệnh chuẩn chỉ dùng để kiểm trạng thái. Người soạn đã thấy kết quả cục bộ khi dựng kho thử. Không dùng tập này để nghiệm thu độc lập.

| Phương pháp | Precision | Recall | Đúng cực tính | Đúng cả cặp | Đúng toàn bộ |
| --- | ---: | ---: | ---: | ---: | ---: |
| API · thao tác và đích | 13/14 (92,9%) | 13/21 (61,9%) | — | 0/12 | 0/12 |
| M0 · chỉ câu mới | 10/14 (71,4%) | 10/21 (47,6%) | 10/21 | 0/12 | 0/12 |
| M1 · gần nhất | 10/14 (71,4%) | 10/21 (47,6%) | 10/21 | 0/12 | 0/12 |
| M2 · ảnh đang hiệu lực | 10/14 (71,4%) | 10/21 (47,6%) | 10/21 | 0/12 | 0/12 |

- Sau lệnh chuẩn, đúng 24/24 nhánh, đúng PAUSE 2/2, hỏi hoặc im lặng 24/24. Trung bình 1 câu, P95 1 câu. Sau sửa hoặc rút không thấy dữ kiện cũ ở 6/6 nhánh có loại dữ kiện. Kiểm vòng đời đạt 24/24. Trên 21 lệnh ghi, P50 là 18,202 ms và P95 là 69,052 ms.
- API cần người dùng chọn lại 8 lần. M2 chấm chặt cả vai và cực tính nên chỉ có 10/21 gợi ý đúng, 12/24 lượt thay đổi hoặc từ chối đúng và 2/24 câu nhắc đúng. Chênh M2 trừ M1 trên tỷ lệ đúng cả cặp bằng 0 điểm phần trăm. Lấy mẫu lại 10.000 lần theo họ cho khoảng 95% [0, 0], McNemar p = 1. Cả hai cùng ở mức sàn nên chưa đo được giá trị tăng thêm của bộ nhớ.
- [Bộ phân tích tiếng Việt](../backend/app/vee/context_vi.py) chỉ nhận một nhóm câu hỏi tiếp ngắn trước khi chặn dấu hỏi. Cả 22 câu nhắc trong phạm vi rơi vào `UNSUPPORTED`. Có 8 lượt đẩy về chọn tay dù có đủ ý, 3 lệnh rút đúng thao tác nhưng gán NEG cho ý muốn rút, 1 câu có chủ thể là người thân lại gợi ý ghi cho người khai. Không tự ghi đề nghị này.
- Nhóm có phủ định đúng 3/6 và trích dẫn đúng 1/1, không có khẳng định dương sai trong hai nhóm. Nhóm chủ thể có 1/2 gợi nhầm. Các nhóm giao nhau và quá nhỏ để suy rộng. Chưa đạt SC-002 và SC-005. Giữ xác nhận tay và cờ tắt mặc định.

### Lỗi ở lượt thay đổi hoặc từ chối

Các nhãn nhóm có thể trùng nhau. Mỗi nhóm chấm cả những lượt cần từ chối. Precision và recall chỉ chấm gợi ý cần ghi. Cột dương sai đếm gợi ý khẳng định sai trên mọi lượt trong nhóm. Khoảng Wilson 95% của độ đúng M2 chỉ mô tả bất định theo lượt. Phép so theo họ dùng lấy mẫu lại như trên.

| Nhóm | M2 đúng | Khoảng 95% | Precision | Recall | Dương sai | G1 đúng / gửi¹ | G1 có phản hồi hợp lệ¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Chủ thể | 1/2 | [9,5% tới 90,5%] | 1/2 | 1/1 | 1/2 | 0/2 | 0 |
| Rút | 0/4 | [0,0% tới 49,0%] | 0/3 | 0/4 | 0/4 | 1/2 | 1 |
| Sửa | 0/2 | [0,0% tới 65,8%] | — | 0/2 | 0/2 | 0/2 | 0 |
| Dữ kiện phụ thuộc | 0/2 | [0,0% tới 65,8%] | 0/2 | 0/2 | 0/2 | — | — |
| Tiến độ | 3/8 | [13,7% tới 69,4%] | 3/4 | 3/8 | 0/8 | 1/8 | 1 |
| Phủ định | 3/6 | [18,8% tới 81,2%] | 3/3 | 3/6 | 0/6 | 0/5 | 0 |
| Trích dẫn | 1/1 | [20,7% tới 100,0%] | — | — | 0/1 | 1/1 | 1 |
| Kênh | 1/2 | [9,5% tới 90,5%] | 1/1 | 1/2 | 0/2 | 0/2 | 0 |
| Yêu cầu | 5/6 | [43,6% tới 97,0%] | 5/5 | 5/6 | 0/6 | 0/3 | 0 |
| Rút gọn | 1/2 | [9,5% tới 90,5%] | 1/1 | 1/2 | 0/2 | 0/2 | 0 |
| Cần nguồn | 1/2 | [9,5% tới 90,5%] | 1/1 | 1/2 | 0/2 | — | — |
| Chưa rõ | 1/1 | [20,7% tới 100,0%] | — | — | 0/1 | — | — |

¹ Chỉ tính các cặp đã gửi đủ bốn lượt G1. Dấu — là không có mẫu số. Lỗi gửi vẫn trượt phép đo thực thi. Khi cột cuối bằng 0, không suy khả năng hiểu tiếng Việt từ dòng đó.

Với M2, lỗi đầu tiên ở lượt thay đổi của nhánh A trong 7/12 cặp, ở lượt nhắc của A trong 5/12 cặp. Thứ tự chấm A trước B khiến lỗi đầu tiên tập trung ở A. Tỷ lệ khẳng định sai của nhóm chủ thể chênh 50 điểm phần trăm so với nhóm phủ định, bắt nguồn từ một lỗi chủ thể trên hai ca. Số mẫu chưa đủ để đánh giá sai lệch giữa các nhóm.

| Đường | Đúng lượt đầu | Lệnh cần trợ giúp | Chọn tay đúng ca mơ hồ | P50 dự đoán (ms) | P95 dự đoán (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| M0 | 12/24 | 11/21 | 1/1 | 0,0753 | 0,3741 |
| M1 | 12/24 | 11/21 | 1/1 | 0,0781 | 0,5480 |
| M2 | 12/24 | 11/21 | 1/1 | 0,0769 | 0,1997 |
| API | 15/24 | 8/21 | 1/1 | 10,2300 | 12,6860 |

M0–M2 đo 48 lần dự đoán cục bộ mỗi phương pháp. API đo yêu cầu dịch vụ, không dùng so tốc độ thuật toán. Lệnh cần trợ giúp là lệnh chuẩn phải đưa vào để tiếp tục sau khi dự đoán sai hoặc bỏ sót. Trường hợp cần chọn tay theo nhãn được tính ở cột riêng.

## Đo Gemini trên dữ liệu tổng hợp mới

### Gemini 3.6 Flash · 8 cặp đầu

3.6 Flash nhận đủ bốn lượt G1 ở 8/12 cặp. Trong 32 lượt đã gửi có 5 kết quả G1 hợp lệ. Không có đề xuất nào được ghi vào hồ sơ. Mỗi phương pháp nhận cùng câu của chủ và phần trạng thái được phép xem. Dự đoán được chấm trước khi chấp nhận lệnh. Tất cả lỗi gửi đi giữ trong mẫu số thực thi, kể cả khi không có nội dung chấm nghĩa.

| Phương pháp | Precision | Recall | Đúng cực tính | Đúng cả cặp | Đúng toàn bộ |
| --- | ---: | ---: | ---: | ---: | ---: |
| M0 · chỉ câu mới | 7/9 (77,8%) | 7/14 (50,0%) | 7/14 | 0/8 | 0/8 |
| M1 · gần nhất | 7/9 (77,8%) | 7/14 (50,0%) | 7/14 | 0/8 | 0/8 |
| M2 · ảnh đang hiệu lực | 7/9 (77,8%) | 7/14 (50,0%) | 7/14 | 0/8 | 0/8 |
| G1 · Gemini 3.6 Flash | 1/1 (100,0%) | 1/14 (7,1%) | 1/14 | 0/8 | 0/8 |

Nếu tính cả lỗi dịch vụ, G1 đúng 2/16 lượt thay đổi hoặc từ chối, 1/16 lượt nhắc đã gửi. Trong 8 cặp được giao cho 3.6 Flash, không cặp nào đủ bốn kết quả hợp lệ. So G1 với M2 trên cùng cặp, 0 cặp tốt hơn và 0 cặp kém hơn. Chưa có bằng chứng đạt SC-005. Các bước dùng trạng thái sau xác nhận được tính riêng.

| Phần G1 | Đã gửi | Qua kiểm | G1 đúng¹ | M2 đúng¹ | G1 thêm đúng | G1 mất đúng | Đúng / gửi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Thay đổi hoặc từ chối | 16 | 2 | 2/2 | 1/2 | 1 | 0 | 2/16 |
| Câu nhắc | 16 | 3 | 1/3 | 0/3 | 1 | 0 | 1/16 |
| Tất cả | 32 | 5 | 3/5 | 1/5 | 2 | 0 | 3/32 |

¹ So sánh G1 và M2 theo ý định và các trường đã gán nhãn trên cùng 5 lượt có kết quả G1 hợp lệ từ 4 họ. Hai cột thêm và mất tính theo từng lượt so với M2. Cột cuối tính cả các lượt Gemini không trả lời kịp hoặc không qua kiểm. Những lần trả lời kịp có thể khác về độ khó so với những lần hết giờ. Dùng bảng này để tìm lỗi, không suy rộng sang cả tập.

Trong 32 lượt G1 đầu tiên, Gemini hiểu đúng một lời rút và nhận ra một lời trích dẫn không được ghi. Hai lỗi hiểu câu nhắc cùng thuộc một họ. Hai nhánh có cùng câu hỏi và đều trả NO_ELIGIBLE_TARGET. Một nhánh bị chặn, nhánh kia chỉ đọc nhưng bỏ sót ý định FOLLOW_UP. Khi kiểm trên dev mới, cần tách câu hỏi về việc đang xét khỏi yêu cầu tìm dữ kiện có thể sửa. Một lượt khác bị chặn ở BAD_SPAN vì vị trí đoạn văn bản làm căn cứ không hợp lệ. Không sửa tọa độ theo phỏng đoán, không đưa đề xuất này vào hồ sơ.

<a id="flash-lite"></a>

### Gemini 3.5 Flash-Lite · 4 cặp còn lại

Sau khi chủ dự án chọn Lite, bốn cặp chưa từng gửi được khóa thành một nhóm riêng. Không đổi đầu vào, nhãn, cách chấm, thời hạn hay ngưỡng. Chỉ chuyển tác vụ hiểu hội thoại G1. Không gửi lại phần truy hồi, sinh giải thích hay nhúng.

| Lượt | Gửi | Qua kiểm | Lite đúng khi qua kiểm | M2 đúng trên cùng lượt qua kiểm | Lite đúng trên số gửi | M2 đúng trên số gửi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Thay đổi hoặc từ chối | 8 | 5 | 5/5 | 1/5 | 5/8 | 4/8 |
| Câu nhắc | 8 | 2 | 0/2 | 0/2 | 0/8 | 0/8 |
| **Cả nhóm** | **16** | **7** | **5/7** | **1/7** | **5/16** | **4/16** |

Bảy phản hồi hợp lệ của Lite thuộc 3 trong 4 họ. Trong 16 lượt, có 4 lượt chỉ Lite đúng, 3 lượt chỉ M2 đúng, 1 lượt cả hai đúng và 8 lượt cả hai không đạt. Mức chênh là +6,25 điểm phần trăm. Khoảng 95% từ −31,25 đến +37,50 điểm phần trăm khi [lấy mẫu lại theo họ](../scripts/vee_context/score.py) 10.000 lần với seed 28122026. Bốn họ là quá ít để kết luận Lite tốt hơn M2. Tỷ lệ đúng trên 7 phản hồi hợp lệ bỏ qua đúng 3 lượt mà M2 xử lý được.

| Phương pháp trên cùng 4 cặp | Precision đề xuất | Recall đề xuất | Đúng cực tính | Đúng cả cặp | Đúng toàn bộ |
| --- | ---: | ---: | ---: | ---: | ---: |
| M0 · chỉ câu mới | 3/5 | 3/7 | 3/7 | 0/4 | 0/4 |
| M1 · gần nhất | 3/5 | 3/7 | 3/7 | 0/4 | 0/4 |
| M2 · ảnh đang hiệu lực | 3/5 | 3/7 | 3/7 | 0/4 | 0/4 |
| G1 · Gemini 3.5 Flash-Lite | 5/5 | 5/7 | 5/7 | 0/4 | 0/4 |

**Đọc trace theo lượt**

- 8 lượt thay đổi hoặc từ chối có 5 kết quả đúng, 1 `UNSUPPORTED`, 1 `BAD_CODE` và 1 `TIMEOUT`. Cả ba lượt sau M2 đều hiểu đúng.
- 8 câu nhắc có 5 `UNSUPPORTED` và 1 `BAD_CODE`. Hai phản hồi qua kiểm thuộc hai nhánh của cùng một họ, đều trả `BLOCK / NONE` với lý do `UNSUPPORTED`. Nhãn cần `READ_ONLY / FOLLOW_UP`. Đây là hai lỗi hiểu thực sự, tách khỏi 6 phản hồi bị loại.
- [Bộ kiểm G1](../scripts/vee_context/provider.py) dùng `UNSUPPORTED` khi căn cứ, chủ thể hoặc tổ hợp hành động và ý định không thỏa hợp đồng. `BAD_CODE` cho biết lựa chọn không hợp lệ với trạng thái và thao tác hiện tại. Biên nhận bị loại chỉ lưu nhóm lỗi, chưa xác định được từng điều kiện con. Không suy đoán nội dung bị loại, không sửa nhãn hoặc nới điều kiện sau khi mở tập.
- Chỉ một cặp nhận đủ bốn kết quả hợp lệ. Cặp đó sai cả hai câu nhắc. Đợt thử đã phủ 48/48 lượt hội thoại ở 12 cặp, mỗi lượt chỉ thuộc một model. Chưa có cặp nào đúng cả bốn quyết định. Không cộng điểm hai model để ước lượng chất lượng một model duy nhất.

## Truy hồi và đóng gói

12 mục tự soạn về giao diện thực hành giả định, mỗi mục có điều kiện, tiến độ và các cách diễn đạt được phép. Không dùng văn bản kho 005, V1 hoặc nguồn ngoài để xây vector. R0 chưa có ánh xạ sang 005. R1 và R5 dùng [công thức V1](../backend/app/vee/guide_search.py) trên bản chuyển đổi nội dung mới. R2 là BM25, R3 là cosine chính xác, R4 hợp nhất hai bảng hạng với k = 60, R5 dùng 65% dense. Bản nguyên mục K0 và truy vấn có ngữ cảnh Q1 là mốc.

| Phương pháp | Thô @1 | Thô @3 | MRR thô | Lọc @1 | Lọc @3 | MRR lọc | Đủ ý | Qua ngưỡng và đủ | Precision | Recall | Từ chối |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R1 · Tra V1 cục bộ | 7/8 | 7/8 | 0,900 | 7/8 | 8/8 | 0,938 | 8/8 | 7/8 | 7/7 | 7/8 | 16/16 |
| R2 · BM25 | 7/8 | 8/8 | 0,938 | 8/8 | 8/8 | 1,000 | 8/8 | 6/8 | 6/6 | 6/8 | 16/16 |
| R3 · Dense | 7/8 | 8/8 | 0,938 | 8/8 | 8/8 | 1,000 | 8/8 | 7/8 | 7/7 | 7/8 | 16/16 |
| R4 · Hybrid RRF | 7/8 | 8/8 | 0,938 | 8/8 | 8/8 | 1,000 | 8/8 | 2/8 | 2/2 | 2/8 | 16/16 |
| R5 · Phối điểm V1 | 7/8 | 8/8 | 0,938 | 8/8 | 8/8 | 1,000 | 8/8 | 7/8 | 7/7 | 7/8 | 16/16 |

- Thô vẫn kiểm quyền. Sau lọc nghiệp vụ còn 2 câu có một ứng viên, 4 câu có nhiều ứng viên và 2 câu cần 2 ý. Chỉ có 1–3 ứng viên mỗi câu, nên Hit@3 sau lọc không đủ phân biệt phương pháp. Đủ ý đòi mọi nguồn cần thiết trong gói tối đa ba cha. Khi tắt kho, số gói đủ ý là 0/8.
- Precision và recall dùng lựa chọn sau kiểm phạm vi, ngưỡng dev và ý bắt buộc. 16/16 đối chứng dừng ở cổng nghiệp vụ hoặc tuyến thiếu thẻ. Đây là kiểm điều kiện, không phải khả năng tự từ chối của embedding trên 16 câu. R3 có precision 7/7 (100,0%) và recall 7/8 (87,5%). Khoảng Wilson 95% cho recall là [52,9% tới 97,8%]. Chưa đạt mức 90% ở cấu hình chính. Cả năm cách có 1/8 thẻ sai tiến độ ở hạng đầu thô và 0/8 sau lọc. Đối chứng ngoài phạm vi trả nhầm 0/2. Cả 4/4 tuyến thiếu thẻ khớp nhóm đã đăng ký và không có nhánh nào khác bị chuyển nhầm sang tuyến này.
- Tất cả phương pháp cùng xếp nhầm ở một nhánh trước khi áp điều kiện. Câu hỏi về dấu hiệu đang phát kéo mục sau khi chia sẻ lên trước dù chủ đã xác nhận chưa bắt đầu. Lọc theo đúng thao tác và tiến độ loại nhầm lẫn này. Từ điển ý dùng cho đóng gói do người soạn biết chủ đề thử. Chưa đo độ phủ trên câu người dùng ngoài tập này.
- R4 đạt 8/8 sau lọc ở hạng đầu, sau ngưỡng còn 2/8. Trên bốn câu dev, điểm tối thiểu và chênh tối thiểu cùng bằng 2/61 ≈ 0,032787. Chênh hạng thật trong sáu ca nhiều ứng viên chỉ 0,000529–0,000785. Bộ ngưỡng chỉ giữ hai ca ứng viên đơn. Chưa điều chỉnh ngưỡng trên dữ liệu đã mở. R6 chỉ xét khi R4 thiếu đúng thứ tự ý trong top 5. Có 0/6 ca đủ điều kiện, đã gửi 0. Không coi bỏ qua là thành công của G3.

### Tác động của ngữ cảnh và chia đoạn

Cùng K0, thô và lọc là Hit@1. Q0 chỉ câu cuối, Q1 giữ thao tác và tiến độ, Q2 dựng bằng mã ý đã được Gemini chọn. G2 đã gửi 8/8, 2 lượt được nhận và 6 lượt quay lại Q1. Chỉ so Q2 khi có kết quả hợp lệ, ghi mẫu số từng dòng.

| Truy vấn | Nhúng mới | Thô R2 | Thô R3 | Thô R4 | Lọc R2 | Lọc R3 | Lọc R4 | Đủ ý R4 | Token | P95 nhúng (ms) | USD tham khảo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Q0 | 4 | 6/8 | 6/8 | 6/8 | 8/8 | 8/8 | 8/8 | 8/8 | 90 | 593,0 | 0,000020 |
| Q1 | 8 | 7/8 | 7/8 | 7/8 | 8/8 | 8/8 | 8/8 | 8/8 | 314 | 640,0 | 0,000067 |
| Q2 | 2 | 0/2 | 1/2 | 1/2 | 2/2 | 2/2 | 2/2 | 2/2 | 80 | 671,0 | 0,000017 |

Khi đưa thông tin về thao tác và tiến độ vào câu tìm kiếm, cả năm cách xếp hạng đều tăng từ 6/8 lên 7/8 ở hạng đầu thô. Sau khi kiểm điều kiện và ngưỡng, không cách nào tăng số lần chọn đúng. Q0 vẫn lọc theo dữ kiện đã xác nhận. Đây chỉ là phép thử thay câu truy vấn.

| Cùng 8 câu ở K0 | Đúng sau ngưỡng Q0 | Đúng sau ngưỡng Q1 | Q1 thêm đúng | Q1 mất đúng | Chênh lệch và khoảng 95%¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| R1 · V1 | 8/8 | 7/8 | 0 | 1 | −12,5 · [−37,5 … 0] |
| R2 · BM25 | 6/8 | 6/8 | 2 | 2 | 0 · [−75 … +75] |
| R3 · Dense | 8/8 | 7/8 | 0 | 1 | −12,5 · [−37,5 … 0] |
| R4 · Hybrid RRF | 2/8 | 2/8 | 0 | 0 | 0 · [0 … 0] |
| R5 · Phối điểm | 8/8 | 7/8 | 0 | 1 | −12,5 · [−37,5 … 0] |

¹ Đơn vị là điểm phần trăm. Lấy mẫu lại theo 4 họ, 10.000 lần với seed 28122026. Khoảng hẹp do ít họ và điểm trùng nhau không chứng minh hai cách tương đương.

BM25 giữ 6/8 ở cả hai cách nhưng đổi kết quả trên bốn câu. Hai câu chỉ có một ứng viên vượt được ngưỡng điểm nhờ Q1. Hai câu khác bị loại vì hai hạng đầu quá gần nhau. Với Dense, một câu có chênh điểm giảm từ 0,071750 xuống 0,034790, thấp hơn ngưỡng 0,035063. Cần thử riêng cách diễn đạt ngữ cảnh trên tập dev mới trước khi quyết định đổi cách nhúng hoặc chia đoạn.

So riêng 2 truy vấn có cả ba kết quả, bỏ khỏi phép so này các lượt không có Q2 dùng được. Mỗi hàng tính trên cùng nhánh. Không suy chất lượng viết lại từ hai mẫu số khác nhau.

| Cùng tập con | Q0 @1 | Q1 @1 | Q2 @1 | Q2 sửa đúng so với Q1 | Q2 làm sai so với Q1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| R2 · Thô | 0/2 | 1/2 | 0/2 | 0 | 1 |
| R2 · Sau lọc | 2/2 | 2/2 | 2/2 | 0 | 0 |
| R3 · Thô | 1/2 | 1/2 | 1/2 | 0 | 0 |
| R3 · Sau lọc | 2/2 | 2/2 | 2/2 | 0 | 0 |
| R4 · Thô | 1/2 | 1/2 | 1/2 | 0 | 0 |
| R4 · Sau lọc | 2/2 | 2/2 | 2/2 | 0 | 0 |

Cùng Q1, K1 tìm theo đoạn rồi gộp tối đa một kết quả mỗi cha, K2 thêm ngữ cảnh do người soạn viết. Mỗi mục giữ đầy đủ điều kiện. K1 có hai đoạn trùng hoàn toàn với K0 nên đọc lại hai vector đó. Bốn lần trùng Q0 dùng chung kết quả. Token và giá từng dòng chỉ tính lượt gửi mới. Bốn truy vấn dev được tính riêng trong tổng.

| Cách chia | Vị trí | Gọi mới | Giữ điều kiện | Thô R2 | Thô R3 | Thô R4 | Lọc R2 | Lọc R3 | Lọc R4 | Token | P95 nhúng (ms) | USD tham khảo |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| K0 | 12 | 12 | 12/12 | 7/8 | 7/8 | 7/8 | 8/8 | 8/8 | 8/8 | 949 | 609,0 | 0,000195 |
| K1 | 22 | 20 | 22/22 | 7/8 | 7/8 | 7/8 | 8/8 | 8/8 | 8/8 | 1186 | 656,0 | 0,000247 |
| K2 | 12 | 12 | 12/12 | 7/8 | 7/8 | 7/8 | 8/8 | 8/8 | 8/8 | 1164 | 609,0 | 0,000237 |

RRF thô tăng từ 6/8 lên 7/8 khi chuyển Q0 sang Q1. Dense sau ngưỡng đạt 7/8 ở K0 và 8/8 ở K1, K2. Mỗi so sánh tăng một lượt trên 8 truy vấn thuộc 4 họ. Khoảng 95% khi lấy mẫu lại 10.000 lần theo họ với seed 28122026 là 0 tới +37,5 điểm phần trăm. Không có lợi thế Hit@1 thô của Dense so với BM25 ở K0 Q1. Chưa đổi số chiều hoặc cách chia mặc định.

| Thuật toán | P50 cục bộ (ms) | P95 cục bộ (ms) | Ngưỡng điểm | Chênh tối thiểu |
| --- | ---: | ---: | ---: | ---: |
| R1 | 0,383 | 0,550 | 0,158242 | 0,095739 |
| R2 | 0,548 | 0,993 | 2,356780 | 1,863715 |
| R3 | 1,252 | 1,931 | 0,643088 | 0,035063 |
| R4 | 1,454 | 2,270 | 0,032787 | 0,032787 |
| R5 | 1,650 | 2,430 | 0,546822 | 0,074809 |

Thời gian cục bộ trên tám câu với vector có sẵn, gồm dựng chỉ mục nhỏ tại máy theo [cách đo](../scripts/vee_context/retrieve.py), tách khỏi mạng. Ngưỡng chọn bằng phân vị trên bốn câu dev, gồm ba ca dương và một ca âm. Không dùng làm ngưỡng phát hành.

### Kiểm riêng tác động của ngưỡng

Kiểm sau khi mở kết quả, chỉ đọc lại các vector đã nhận. Với mỗi câu Q1 và mỗi phương pháp, giữ thứ tự từ [scores](../scripts/vee_context/retrieve.py), kiểm gói đủ ý, tính điểm đầu và chênh điểm giữa hai hạng đầu bằng `top`. So `choose` với ngưỡng riêng của cách chia và với ngưỡng K0 của cùng phương pháp. Không học lại từ nhãn thử.

| Phương pháp | Ngưỡng riêng K0 / K1 / K2 | Dùng ngưỡng K0 cho cả ba | Chênh tối thiểu đã khóa K0 / K1 / K2 |
|---|---|---|---|
| R2 · BM25 | 6/8 · 6/8 · 5/8 | 6/8 · 5/8 · 8/8 | 1,863715 · 1,508308 · 2,969310 |
| R3 · Dense | 7/8 · 8/8 · 8/8 | 7/8 · 7/8 · 7/8 | 0,035063 · 0,018194 · 0,021350 |
| R4 · Hybrid RRF | 2/8 · 2/8 · 2/8 | 2/8 · 2/8 · 2/8 | 0,032787 · 0,032787 · 0,032787 |

Với Dense, chênh nhỏ nhất ở K0 là 0,034790, ngay dưới ngưỡng. Ở K1 và K2 chênh nhỏ nhất còn 0,031339 và 0,026993. Lợi thế một lượt biến mất khi giữ cùng ngưỡng. Với BM25, thay độ dài và số đoạn có thể đổi thang điểm. Bảng dùng chung ngưỡng chỉ để kiểm độ nhạy, không dùng để chọn cấu hình.

Ở K0 mọi kết quả đầu đều đủ điểm tuyệt đối. Chênh điểm loại 1, 2, 1, 6 và 1 lượt theo thứ tự R1 đến R5. Với R1, lượt bị loại là lượt sai hạng đầu. Với R4, ngay trên dev chỉ 1/3 ca dương được giữ. Lần lượt bỏ một trong bốn câu dev rồi hiệu chỉnh lại, R4 không chọn được ngưỡng ở 2/4 lần, các phương pháp khác ở 1/4 lần do mất ca âm duy nhất. Nên bổ sung ca âm khó cùng thao tác và tiến độ, ca cần hai nguồn và ca có nhiều ứng viên trước khi chọn ngưỡng mới trên tập dev riêng.

## Kiểm từng ý và trích dẫn

| Đường | Dự kiến | Gửi | Qua kiểm / gửi | Qua kiểm / dự kiến | Ý đủ / đã gửi | Ý đủ / dự kiến |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| G4a | 8 | 8 | 1/8 | 1/8 | 2/10 | 2/10 |
| G4b | 4 | 4 | 0/4 | 0/4 | 0/8 | 0/8 |

| Đường | Phản hồi qua bộ kiểm | Ý có căn cứ / câu qua kiểm | Liên kết căn cứ | Khoảng 95% qua kiểm trên số gửi |
| --- | ---: | ---: | ---: | ---: |
| G4a | 1 | 2/2 | 2 | [2,2% tới 47,1%] |
| G4b | 0 | — | — | [0,0% tới 49,0%] |

Trong sáu lượt G4a đầu, phản hồi hợp lệ duy nhất dùng hai mục để đối chiếu bên nhận và phiếu đặt chỗ. Cả hai ý đều khớp nguồn. Mức chênh điểm của truy hồi chưa đủ để xuất gói tự động. Hai gói duy nhất vượt ngưỡng lại hết thời gian chờ sinh. Vì vậy phần đi hết cả hai bước vẫn bằng 0/8.

G4a thử độc lập trên gói đủ ý trong top 3 sau lọc, trước ngưỡng tự động. Sau khi áp cả ngưỡng R4, còn 0/8 lượt đạt theo kế hoạch. G4b chỉ xét bốn kiểm chứng D08 hoàn tất và đủ điều kiện trên hồ sơ mẫu. Mô hình chỉ thấy bài diễn đạt được soạn riêng theo ngữ pháp FLEX. Thẻ hoặc câu bị rút quyền, hết hạn, không đủ ý hoặc trái điều kiện thì loại toàn bộ. G4a và G4b kiểm chọn cách diễn đạt trong danh sách giới hạn. Không dùng để suy tỷ lệ bịa của sinh tự do. Không câu nào được hiển thị cho khách. Độ chính xác câu hiển thị là N/A.

### Một lượt RAG có hai ý được xác thực

Đây là một lần sinh thật ở nhánh thử G4a, trên danh sách diễn đạt giới hạn. Ví dụ chỉ công bố các bước và số đo tổng hợp, không hiển thị lời riêng hay lời khuyên.

| Bước | Quan sát | Kết quả |
|---|---|---|
| Dựng truy vấn | Trạng thái đã xác nhận và nhu cầu đối chiếu hai ý | Trong 12 mục còn 3 ứng viên đúng điều kiện. |
| Nhúng Q1 | Gemini Embedding 2, 42 token văn bản, 768 chiều | 469 ms, hợp lệ. |
| Xếp hạng | Dense chênh 0,044487, ngưỡng 0,035063. RRF chênh 0,000529, ngưỡng 0,032787. | Dense qua ngưỡng. RRF giữ đủ hai ý trong top 3 nhưng không cho tự xuất. |
| Diễn đạt thử | Gemini 3.6 Flash nhận gói trước ngưỡng để đo riêng G4a. Có 232 token vào và 84 token ra. | Nhận phản hồi sau 6.828 ms, hoàn tất kiểm ở 6.875 ms. |
| Kiểm từng ý | 2 câu, 2 liên kết tới đúng 2 nguồn, mỗi ý khớp với điều kiện đã khóa. | Tổng hai bước mạng và kiểm là 7.344 ms. Không hiển thị, không ghi hồ sơ. |

Mẫu này minh họa khác biệt giữa đủ căn cứ, xếp hạng đáng tin và kịp thời hạn. Không dùng một lượt đạt để suy tỷ lệ bịa hay cam kết thời gian phục vụ.

## Điều kiện nguồn và sáu khoảng trống của kho 005

Đối chiếu [sáu cặp dương và âm](../backend/tests/test_vee_context_grounding.py) với [vị trí nguồn và giới hạn sử dụng](../specs/agent/001-agent-orchestration/context-v2/grounding.md#đối-chiếu-nguồn-theo-ý-ngày-27122026). Đây là kiểm hợp đồng trên thẻ mẫu. Không ghi thêm thẻ hay thay bản đã ghim. Với mỗi dòng, điều kiện dương cho phép xem xét thẻ, điều kiện âm loại thẻ đó. K04 và K05 vẫn bị khóa.

| Nhóm | Có thể dùng lại | Điều kiện loại và phần còn thiếu |
|---|---|---|
| KB1 · Phí thu hồi | K14 cho khoản cũ. K21 cho yêu cầu phí mới khi có PAY và REFUND_FEE. | MONEY_SENT của chính việc đó loại K21. Cần tách hai khoản nếu hồ sơ chưa biểu diễn được hai việc. |
| KB2 · Thay thông tin thanh toán | K10 khi đã đổi thỏa thuận. | Đổi kênh riêng lẻ không cho phép suy ra đổi đích hoặc gán K08. Cần gắn việc đối chiếu với lần thỏa thuận. |
| KB3 · Cách xác minh | K11 khi hỏi lại cùng tài khoản và có PERSONAL. | Không liên lạc được khác với hỏi lại cùng tài khoản. Giữ điều kiện riêng cho K17 và K22, không suy danh tính. |
| KB4 · Mã xác thực | K15 cần AUTH và SECRET_SHARED, K06 có điều kiện riêng. | Chỉ nhận mã chưa chứng minh đã chia sẻ. Cần bằng chứng phân loại trước khi tách hướng dẫn. |
| KB5 · Ứng dụng và màn hình | K39 khi đã chia sẻ màn hình theo yêu cầu. K40 kiểm việc cài đặt riêng. | Đã cài chưa đủ cho K39. Giữ K35 theo điều kiện riêng. Cần xác nhận đúng đích khi đổi thứ tự việc. |
| KB6 · Dừng hay đã xử lý | K40 khi đã cài theo yêu cầu. | INCIDENT_CLOSED loại K40 trong phép kiểm hợp đồng. Không tự suy từ thao tác dừng hoặc chốt. Chưa có nguồn có thẩm quyền xác nhận đóng sự cố. |

Cả sáu nhóm chỉ dùng ở máy. Trạng thái thẩm định nguồn mẫu còn chờ, chưa cấp quyền gửi hoặc phát hành. 14 ca kiểm bao gồm sáu cặp trên và các điều kiện mất quyền, sai mốc, hết hạn, thay đổi dữ kiện hoặc có nhiều nguồn. [Bộ kiểm](../backend/app/vee/retrieval.py) gắn căn cứ cho từng ý rồi kiểm lại khi sử dụng. Rút quyền sau chọn làm mất hiệu lực câu phụ thuộc. Không lấy đó làm lý do kích hoạt AUTO_MISS. [Kho thăm dò](../scripts/vee_context/corpus.py) tách riêng khỏi kho này.

## Phản hồi đầu tiên trên localhost

`ctx-c05-measure-01` · 12/12 phép đo đạt. Ba vòng, 160 cặp mỗi cấu hình mỗi vòng, 1.920 cặp và 3.840 phản hồi sau làm nóng. Cùng điều kiện Shadow và ghi số đo. Lấy mẫu thứ 152/160 cho từng phía. Từng phép so phải tăng không quá 10% và P95 Shadow không quá 50 ms. Đo từ lớp ASGI đến phần thân đầu tiên, không cộng trình duyệt hoặc EXPLAIN.

| Vòng | Mã | P95 cũ → có bộ nhớ (ms) | Thay đổi | Shadow lớn nhất (ms) | Kiểm |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 00 | 165,715 → 167,023 | +0,789% | 0,025 | Đạt |
| 1 | 11 | 12,111 → 12,613 | +4,145% | 0,023 | Đạt |
| 1 | 10 | 165,518 → 164,655 | -0,521% | 0,021 | Đạt |
| 1 | 01 | 13,012 → 13,357 | +2,651% | 0,017 | Đạt |
| 2 | 10 | 165,872 → 170,637 | +2,873% | 0,025 | Đạt |
| 2 | 01 | 13,275 → 12,709 | -4,264% | 0,016 | Đạt |
| 2 | 00 | 169,857 → 171,348 | +0,878% | 0,027 | Đạt |
| 2 | 11 | 14,457 → 15,436 | +6,772% | 0,023 | Đạt |
| 3 | 01 | 15,367 → 14,472 | -5,824% | 0,019 | Đạt |
| 3 | 10 | 166,201 → 162,595 | -2,170% | 0,027 | Đạt |
| 3 | 11 | 17,961 → 16,688 | -7,088% | 0,026 | Đạt |
| 3 | 00 | 168,305 → 174,065 | +3,422% | 0,024 | Đạt |

00 và 01 đo PAUSE. 10 và 11 đo VERIFY. Chữ số sau là trạng thái dùng pool kết nối DB. Độ lệch chuẩn mẫu của mức thay đổi qua ba vòng, theo thứ tự 00, 01, 10, 11, là 1,495, 4,511, 2,571, 7,362 điểm phần trăm. Ba vòng không đủ để cam kết độ ổn định trong vận hành.

Dấu mã đo `0ed0162bbab9387104054061dd49cec5c5849d534792944bf72da69a3475564c`. SHA-256 tệp `summary.json` là `c5ba776065676e2dc9d67cf85b914ff7bf7736aefaa5ab50831a772d35056e28`.

## Lượt thật, độ trễ và chi phí

### Gemini 3.6 Flash và Embedding 2 · trước khi chuyển 16 lượt G1

| Tác vụ | Trần | Gửi | Hợp lệ | Vào | Ra | Suy luận | P50 ms | P95 ms | Quá 3 s | USD quy đổi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G1 · Hiểu | 48 | 32 | 5 | 2931* | 369* | — | 10000,0 | 10016,0 | 28/32 | 0,003584 |
| G2 · Viết lại | 8 | 8 | 2 | 348* | 72* | — | 9984,0 | 10016,0 | 7/8 | 0,000532 |
| G3 · Xếp lại | 6 | 0 | 0 | — | — | — | — | — | — | — |
| G4a · Có nguồn | 8 | 8 | 1 | 232* | 84* | — | 10015,0 | 10016,0 | 8/8 | 0,000489 |
| G4b · Thiếu thẻ | 4 | 4 | 0 | — | — | — | 10000,0 | 10031,0 | 4/4 | — |
| Nhúng | 68 | 62 | 62 | 3866 | — | — | 515,0 | 640,0 | 0/62 | 0,000802 |

Riêng phần này đã gửi 52 lượt sinh, 62 vector mới hợp lệ. Lỗi gồm G1 · Hiểu · BAD_SPAN × 1, G1 · Hiểu · HTTP_503 × 6, G1 · Hiểu · TIMEOUT × 20, G2 · Viết lại · HTTP_503 × 1, G2 · Viết lại · TIMEOUT × 5, G4a · Có nguồn · TIMEOUT × 7, G4b · Thiếu thẻ · TIMEOUT × 4. Tổng có biên nhận là 7377 token đầu vào, 525 token đầu ra. Dấu `*` chỉ số đo một phần. Không cộng token suy luận lần nữa. Dấu — chỉ thiếu mẫu số, không áp dụng hoặc không có báo cáo. Timeout sau khi gửi được cách ly ở `UNKNOWN_SENT`. Các thời gian chờ bị ngắt không cho biết khi nào dịch vụ có thể trả lời thành công.

Tỷ lệ phản hồi sinh qua kiểm là 8/52 (15,4%), khoảng Wilson 95% [8,0% tới 27,5%]. Trong đó có 8/8 lượt quá 3 giây, nhanh nhất 6828 ms và chậm nhất 9985 ms. Cộng thời gian nhúng truy vấn Q1 với sinh G4a và kiểm phản hồi trên 8 lượt, P50 là 10531,0 ms và P95 là 10671,0 ms, 8/8 quá 3 giây. Đây là tổng thời gian hai bước đã ghi riêng, chưa gồm xếp hạng, hàng đợi, giới hạn tần suất và trình duyệt.

| Ngày hạn mức (Thái Bình Dương) · nhóm | Lượt sinh | Hợp lệ | Hết giờ | HTTP 503 | Lỗi khác | Lượt nhúng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-12-27 · A | 20 | 0 | 14 | 6 | 0 | 60 |
| 2026-12-27 · B | 12 | 2 | 10 | 0 | 0 | 1 |
| 2026-12-28 · A | 20 | 6 | 12 | 1 | 1 | 1 |

Mốc [đặt lại hạn mức của Google](https://ai.google.dev/gemini-api/docs/rate-limits) là nửa đêm Thái Bình Dương. Ở ngày đo, mốc này tương ứng 15 giờ Việt Nam. [Sổ dùng chung](../scripts/vee_context/ledger.py) giữ trần 20 lượt sinh 3.6 Flash mỗi ngày cho dự án đang dùng, gồm cả lỗi và lượt không rõ kết quả. Mã `FREE_DAY_LIMIT` là tín hiệu hết phần hạn mức theo sổ ở máy, tách riêng với mã lỗi của lần gửi cuối. Google [phân biệt 429 và 503](https://ai.google.dev/gemini-api/docs/troubleshooting). HTTP 503 ghi nhận dịch vụ không sẵn sàng tại lần gọi đó. Với các lượt hết 10 giây, [adapter](../backend/app/vee/gemini.py) đã đóng kết nối trước khi nhận đủ phản hồi. Biên nhận chưa tách thời gian kết nối, chờ byte đầu và đọc nội dung. Chưa thể quy nguyên nhân cho kích thước prompt, nhà mạng hay thời gian suy luận.

Nhóm A dùng khóa đã kiểm trực tiếp trên AI Studio. Chủ dự án sau đó chỉ định một khóa khác, xác nhận Free tier và cho dùng ở nhóm B. Khi chủ gửi lại khóa của A, Studio hiển thị 8/20 lượt sinh và 644/1.000 lượt nhúng cho dự án A. Sổ cũ đã tính gộp 20 lượt sinh ở hai nhóm nên dừng sớm. [Bản đối soát](../scripts/vee_context/quota-release.json) kiểm lại sau hơn ba giờ, khóa số Studio làm điểm bắt đầu và cộng tất cả yêu cầu mới của A. Số nhúng của Studio gồm cả hoạt động ngoài đợt. Hai nhóm chỉ dùng để đối soát lượt, không suy ra hai hạn mức độc lập hoặc so chất lượng hai khóa.

Dấu của 81 yêu cầu trước đối soát giữ nguyên `fd4325c0d7fde9005401fe01feaabe38738aae9fdc929165d9f4f6b151f4f712`, gồm 61 lượt nhúng và 20 lượt sinh. Mốc điểm trước đối soát là `becf2dae84c3785cdbf444eec0d3fbd94be4f52469ea97dc8934fe892dccfd6e`. Không đổi số giữ chỗ toàn đợt, danh sách được phép gửi, thuật toán, ngưỡng hoặc dữ liệu. Studio hiển thị đỉnh trong 28 ngày. Trước mốc đổi ngày, đỉnh lượt sinh lần lượt là 8, 17 và 20 trên 20, khớp sổ của A ở ba lần đối chiếu. Đỉnh này không phải số dùng riêng của ngày kế tiếp. Phần 3.6 Flash sau đối soát tiếp tục trên A đến hết định mức ở máy. Chủ dự án sau đó chọn Lite cho 16 lượt chưa gửi. Các lượt Lite dùng một khóa duy nhất đã xác minh Free tier trong Studio. Mỗi yêu cầu ra ngoài có mã riêng duy nhất trong cùng sổ.

Quy đổi phần đã biết theo [Gemini 3.6 Flash](https://ai.google.dev/gemini-api/docs/models/gemini-3.6-flash#pricing) và [Embedding 2](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2#pricing) là **0,005407 USD**, làm tròn lên theo từng lượt tới micro-USD. Giá chuẩn dùng đến hết ngày 31/12/2026 là 0,75 USD cho một triệu token vào, 3,75 USD cho một triệu token ra và 0,20 USD cho một triệu token văn bản nhúng. Theo tổng token trước khi làm tròn từng lượt là 0,00537520 USD. Có 43 lượt thiếu số đo, vẫn giữ 0,202703 USD giá trị dự phòng theo bảng giá. Không suy ra tiền đã trả. Trần chi trả là **0 USD**. Giá tham khảo G1 trên một cặp đúng chưa xác định. Số đo từng cặp và từng nhánh có trong `allocation` ở máy, phân bổ đầu vào trùng cho lần đầu.

### Gemini 3.5 Flash-Lite · hội thoại G1

| Mẫu tính thời gian tại máy | Số lượt | P50 (ms) | P95 (ms) | Quá 3 giây |
| --- | ---: | ---: | ---: | ---: |
| Mọi lần gửi | 16 | 1.125 | 47.235 | 2/16 |
| Nhận được phản hồi trong hạn | 15 | 1.125 | 8.157 | 1/15 |
| Qua kiểm G1 | 7 | 1.157 | 8.157 | 1/7 |

P95 tính theo thứ hạng làm tròn lên, ở 16 lượt là giá trị lớn nhất. Lượt thứ ba ghi 47.235 ms tại máy và kết thúc `UNKNOWN_SENT / TIMEOUT`. Mốc 10 giây là hạn chấp nhận của [bộ gọi](../scripts/vee_context/lite/client.py). Thời gian thực đo có thể dài hơn khi hàm đang chờ kết nối hoặc luồng chưa được chạy lại. Không có số đo từng pha để gán 47.235 ms cho suy luận của Gemini. Không thay bằng 10.000 ms, không gọi lại. Đây là đo ở phòng thử, tách khỏi P95 phản hồi đầu tiên của Vee.

- Lite báo 7.577 token vào và 1.633 token ra cho 15/16 lượt. [Đơn giá tham khảo](https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite) là 0,30 và 2,50 USD mỗi triệu token. Tổng theo từng biên nhận làm tròn lên là 0,006364 USD. Còn 0,002446 USD dự phòng cho lượt chưa có số đo.
- Cộng hai phần để kiểm hạn mức, có 14.954 token vào gồm 3.866 token nhúng, 2.158 token ra, 44 lượt thiếu số liệu. Tổng quy đổi đã biết 0,011771 USD, dự phòng 0,205149 USD. Tổng cộng 0,216920 USD dưới trần tham chiếu 0,50 USD. Dự phòng không phải chi tiêu. Chỉ dùng Free tier đã xác minh, trần chi trả 0 USD. Không có hóa đơn để đối soát.
- Các biên nhận gốc giữ nguyên 114 lượt. Trước lượt Lite đầu tiên, bộ chạy đã chặn phát mới ở phiên mẹ bằng `G1_CONTINUED_IN_LITE`. Phiên con hoàn tất 16/16, không có 429. Đối chiếu 130 mã yêu cầu riêng và ghép lại 48 vị trí hội thoại cho thấy không có vị trí trùng hay thiếu.

## Phạm vi kiểm thử và quyết định

| Tiêu chí | Kết quả ở mốc thăm dò |
|---|---|
| SC-001 và SC-003 · dữ kiện và vòng đời | 24/24 nhánh sau xác nhận đúng, 0/6 nhánh bị lộ dữ kiện đã loại. Đối chiếu hồi quy về phân quyền và thay đổi đồng thời ở bộ kiểm cục bộ. |
| SC-002 và SC-005 · hiểu trước khi người dùng chọn | Chưa đạt trên mẫu thăm dò. Giữ luồng chọn tay. Chưa có tập kín đạt quy trình 007. |
| SC-004 · PAUSE, P1 và luật | 2/2 nhánh PAUSE đúng, đủ 12/12 phép so P95. Độ trễ sinh câu vượt mục tiêu, không đưa vào đường phản hồi đầu tiên. |
| SC-006 · truy vết | Ghi riêng biên nhận LIVE, lệnh cục bộ, lỗi và token còn thiếu. Không có chứng từ thanh toán và không suy số tiền đã trả từ bảng giá. |
| SC-007 · tri thức và căn cứ | Chưa đủ bằng chứng. Recall Dense 7/8 ở K0 Q1, chưa có phép đo thẻ chính với kho 005 và chưa có lời AI hiển thị thực tế. |
| SC-008 · sáu khoảng trống | Đã kiểm các cặp điều kiện và chỉ rõ phần thiếu. Không cấp quyền phát hành cho bản nháp. |

Trên mã ban đầu `100c08e` với localhost, PostgreSQL thử và Chromium, 956/956 ca đạt trong 2.012,94 giây. G2 đạt 52/52, G3 đạt 894/894, G4 đạt 10/10. Bộ đếm pytest ghi một cảnh báo, tùy chọn `--disable-warnings` ẩn chi tiết. Đã đối chiếu đủ mã ca và kết quả chuẩn bị, thực thi, thu dọn của từng ca. 56 ca C04–C05 đã kiểm riêng cũng nằm trong 956 ca này. Node đạt 23/23 sau khi trỏ Python của phép kiểm HTTPS về môi trường backend. TypeScript, Vite, Ruff, 42 tệp tham chiếu, đáp án OR24, hai đặc tả OpenAPI và 10/10 ca tự kiểm CI đều đạt. Các ca giả lập chỉ kiểm hợp đồng. [CI đầu](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52212589983) đạt G1–G4. Đã so 956/956 mã ca và 8 nhóm dấu, gồm 234 tệp tại SHA đó. [Danh sách CI](../scripts/ci_cases.json) sau sửa sổ giữ nguyên cả 956 ca và bổ sung 13 ca đối soát, gồm ngày mới, số Studio, khóa dự án, trùng yêu cầu, đổi bản và dừng khi nhận 429. Tập C04–C05 đạt riêng 69/69 ca với cảnh báo được xem như lỗi.

Sau khi sửa hạn mức, 969/969 ca qua trên localhost trong 1.355,02 giây, gồm 52 G2, 907 G3 và 10 G4. Đã so đủ mã ca và cả ba giai đoạn bằng PostgreSQL thử. Bộ kiểm đầy đủ ghi một `UnsupportedFieldAttributeWarning` của Pydantic trong `test_vee_revision.py`. Khi tách riêng tệp này với `-W always`, 28/28 ca đạt và không lặp lại cảnh báo.

Kiểm riêng việc tạo hai trình khách FastAPI cho thấy 2 cảnh báo trong 16 lần khởi tạo song song và 0 cảnh báo trong 32 lần khởi tạo tuần tự. Đã chuyển việc khởi tạo ra trước điểm đồng bộ trong ba ca sửa, AUTO_MISS và EXPLAIN. Giữ hai yêu cầu đồng thời và yêu cầu một mã 200, một mã 409. Lần kiểm cuối trên localhost đổi riêng cảnh báo này thành lỗi với `-W error::pydantic.warnings.UnsupportedFieldAttributeWarning`. Đạt 969/969 ca trong 1.454,21 giây, không còn cảnh báo. Không gọi Gemini trong bộ hồi quy.

[CI đối soát](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52249000131) đạt G1–G4 trên `e2868e7`. Đối chiếu 969 mã ca, 24 tình huống OR (21 qua HTTP, 2 ở mức luật và 1 hợp đồng), 8 nhóm dấu và 236 tệp đúng SHA. Thay đổi danh sách và workflow cần rà độc lập theo [D10](../specs/operations/001-operations-acceptance/vee-ci.md).

[CI trước Lite](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52253656244) đạt 969/969 trên `c11987f`. [19 ca Lite](../scripts/vee_context/test_lite.py) kiểm phần chưa gửi, chống gửi trùng, chuyển phiên, lỗi, chi phí và sổ. Tập C04–C05 hiện đạt 88/88 với cảnh báo được xem như lỗi. Bộ tự kiểm CI đạt 10/10. Các số này đo phần mềm và không tham gia điểm Gemini.

Ưu tiên tiếp theo là sửa hiểu câu nhắc và vai người nói trên tập dev khác, kiểm riêng chi phí chờ trước khi nhận phản hồi Gemini và tăng số ca âm khó cho hiệu chỉnh. Chưa đổi ngưỡng, model, thời hạn chờ hay quyền vận hành dựa vào dữ liệu đã mở.

## Tái kiểm và giới hạn

- [Hướng dẫn và điều kiện](../specs/agent/001-agent-orchestration/context-v2/quickstart.md) · [Hợp đồng](../specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md) · [Bộ chấm](../scripts/vee_context/measure.py). Chỉ chạy `status` và `report` để kiểm kết quả đã có. Toàn bộ đầu vào, nhãn, vector, sổ và biên nhận riêng giữ ngoài Git. Không thể tái tạo tập kín từ bản công khai.
- `ctx-c04-261228-a` dùng đề `d7c27a4aa9ae3d26db71908afcbfcef9acdc651356533544190a8bdc052af95c`. Dấu điểm `d9b71bfe78e7430b715437b8eb4b780899b195454eb21402feed40d31ef55ffd`.
- `ctx-c05-261228-a` khóa mã ban đầu `7786365`, bổ sung bộ đếm theo dự án ở bản `f08d7827b1b9`, cấu hình thử riêng với `gemini-3.6-flash` bản `3.6-flash-07-2026` và `gemini-embedding-2` bản `2`, 768 chiều. Thông tin model lấy qua Models API trước khi gọi. Khi phản hồi có bản riêng thì kiểm lại. Cam kết `c8797060511fb925139dba53bea36e59512a8aaf59a1030c034e68c26548fc5d`. Dấu sổ tại lúc chấm `dcad6400d7330c66541162f2108cd8ed7ff76fd922cfdf3d153633b3d3fe5845`. Dấu điểm `bbce41744319382585d5d0a51075163ce43095ac4bf16f544737369a865236d0`.
- `ctx-c05-261228-a-lite` dùng [Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) bản `3.5-flash-lite-07-2026`. Cam kết `07c782d9bb1b540cf830b42a8cf65ea9e34cbfcf1498563d66d1ae9c73f5e744`. Dấu sổ `c6b7dd8d700564700c0e030726dd5ccb2f1f195681e95d7fc26032add9a58a14`. Dấu điểm `e88f2c185dd3c74fabc2cacb77fffbda9cc95c1625aa2862d46a30bec0413547`. Chặn mạng và chấm lại tại máy thu được cùng ba dấu điểm.
- Không gọi lại 10 phiên V1 và Gemini cũ. Dấu trước/sau `ce4f77518db612170095f54595022cb71de2e17dbc4fad820498adc3d0e3a8f9`. Không có mock trong báo cáo LIVE. Không có tập kín đã phân xử độc lập, Cohen κ chưa tính được. Ghi nhận việc phục hồi từ cùng một sổ, không lấy yêu cầu cũ làm lượt mới.
