# Vee 007 · Hai lỗi chia sẻ màn hình và đường nối vào hồ sơ

**29/12/2026 · DEV_ONLY.** Q đạt các ngưỡng đã khóa trên nhóm chia sẻ màn hình ở localhost. Trên Q, Precision từ chối đạt **44/46 (95,65%)**, Recall từ chối **44/45 (97,78%)**, Recall trả lời **70/72 (97,22%)** và P95 HTTP **1,562 s**.

**Hồ sơ V2 chưa gọi bộ chọn nguồn Gemini 007.** Khi đưa cùng 117 câu Q đến API xem trước trên ba hồ sơ mới, 116 câu được giữ ở chế độ chỉ đọc, một câu cần làm rõ. Không có lượt gọi mô hình từ hồ sơ. Phép đo sau đây thuộc bộ thử RAG riêng.

## Đọc kết quả

M chỉ lấy 39 câu chia sẻ màn hình từ [sổ đã lưu](vee-007-evidence.md). N, O, P và Q mỗi tập có 135 ca mới trên chín giao diện thực hành, 54 thẻ mới và ba giai đoạn. Mỗi tập có 72 câu đủ nguồn, 45 câu thiếu căn cứ và 18 ca dừng trước API. Chỉ tính 117 câu được phép tra cứu, bao gồm lỗi kỹ thuật và quá hạn.

| Tập | Precision từ chối | Recall từ chối | Precision trả lời | Recall trả lời | P95 HTTP | Đạt khi bỏ từng cụm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M, chỉ chia sẻ màn hình | 15/17 (88,24%) | 15/15 (100,00%) | 22/22 (100,00%) | 22/24 (91,67%) | 1,426 s | — |
| N | 42/44 (95,45%) | 42/45 (93,33%) | 70/73 (95,89%) | 70/72 (97,22%) | 1,384 s | 4/9 |
| O | 44/47 (93,62%) | 44/45 (97,78%) | 69/70 (98,57%) | 69/72 (95,83%) | 1,404 s | 3/9 |
| P | 44/48 (91,67%) | 44/45 (97,78%) | 68/69 (98,55%) | 68/72 (94,44%) | 1,560 s | 0/9 |
| Q | 44/46 (95,65%) | 44/45 (97,78%) | 70/71 (98,59%) | 70/72 (97,22%) | 1,562 s | 9/9 |

Từ chối đúng khi thiếu nguồn cho ít nhất một ý và hệ thống chủ động không trả thẻ. Precision từ chối chia số đó cho toàn bộ lượt tra không trả thẻ. Recall từ chối chia cho số câu thiếu căn cứ. Lỗi kỹ thuật không được ghi công. Câu trả lời phải đúng toàn bộ tập nguồn. Thừa hoặc thiếu một thẻ đều sai. Mốc khóa trước gồm Precision ≥ 95%, Recall ≥ 90% ở cả hai nhóm và P95 < 3 giây. Bộ trả lời còn kiểm Precision thẻ ≥ 95% và Recall đúng hạn ≥ 90%. Cột cuối kiểm độ nhạy khi lần lượt bỏ từng cụm nguồn rồi tính lại toàn bộ ngưỡng.

### Hai lỗi gốc

- **M010** cần cả người xem và mốc kết thúc. Hai thẻ đã đứng đầu Dense, nhưng Flash-Lite chỉ chọn giờ. [Bộ nhận diện](../scripts/vee_context/evidence007/screen.py) giữ hai ý theo đúng giai đoạn khi gợi ý và khi kiểm kết quả. Nếu chỉ nhận một mã, Vee không tự điền mã thứ hai.
- **M089** hỏi lại vị trí xem tên của chính người mời. Flash-Lite đã chọn đúng, bộ lọc đếm phần hỏi nơi đọc là một ý mới. Chỉ gộp phần đuôi khi câu có một chủ thể và không có yêu cầu khác. Xác minh danh tính, gửi danh sách hoặc hỏi một người khác vẫn cần căn cứ riêng.

So cặp dùng **cùng đề xuất Flash-Lite và đúng năm ứng viên** cho cả hai bộ lọc trên mỗi câu. Bảng ghi số ca đúng trước và sau. Các tập khác nhau có nguồn và cách gợi ý khác nhau. Không cộng điểm các phiên bản để xét ngưỡng.

| Bộ lọc | Kiểu M010 | Kiểu M089 | Thiếu căn cứ một ý | Đúng thêm | Sai thêm | Không đổi đúng/sai |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| M → N | 7 → 9 trên 9 | 4 → 9 trên 9 | 16 → 18 trên 18 | 12 | 0 | 105 |
| N → O | 9 → 9 trên 9 | 9 → 9 trên 9 | 17 → 17 trên 18 | 9 | 1 | 107 |
| O → P | 9 → 9 trên 9 | 7 → 7 trên 8 | 15 → 17 trên 18 | 9 | 0 | 108 |
| P → Q | 9 → 9 trên 9 | 7 → 8 trên 9 | 18 → 18 trên 18 | 2 | 0 | 115 |

### Thay đổi sau khi đối chiếu trace

- N trả quá phạm vi ở N006, N084, N098 và từ chối nhầm N056, N092. [Bản O](../scripts/vee_context/evidence007/read_only.py) tách xem vị trí khỏi xác minh, xuất danh sách và thay đổi cài đặt.
- O từ chối nhầm O030, O124, O130, trả quá phạm vi ở O085. Bản P tách “thấy” và “thay” trước khi bỏ dấu, nhận diện khung đã chọn, phân biệt người gửi tài liệu với người mời.
- P032 nhập nhầm hai tiếng qua ranh giới danh từ và cụm chỉ kết thúc thành “cam kết”. P120 hiểu phần tên bài giới thiệu là yêu cầu hướng dẫn thao tác. [Bản sửa](../scripts/vee_context/evidence007/screen_context.py) chỉ xét lại khi tiêu đề của thẻ có bằng chứng phù hợp, giữ nguyên các kiểm tra quyền, hành động, giai đoạn và đủ nguồn.
- P091 dùng giờ đọc thư cho giờ mở cửa địa điểm. Bản mới đối chiếu sự kiện trong câu và tiêu đề. P090 có đủ hai thẻ trong năm ứng viên nhưng gợi ý chỉ có âm thanh. Cách nhận diện cửa sổ đã chọn được dùng nhất quán khi chuẩn bị gợi ý và khi kiểm câu trả lời.
- P081 gặp HTTP 429 khi nhúng. Đã giữ nguyên 81 kết quả và 191 biên nhận ban đầu. Sau xác nhận hạn mức, chỉ 54 ca chưa chạy được xử lý, với 48 lượt nhúng, 48 lượt chọn và sáu ca dừng trước API. P081 không gọi Flash-Lite, không có số đo token, không được gửi lại.

**Kiểm tra ngoại tuyến trên P sau khi đã thấy lỗi** sửa đúng P032, P091 và P120. Vẫn giữ P081 và P090 trong mẫu số. Precision từ chối 45/47 (95,74%), Recall từ chối 45/45 và Recall trả lời 70/72. Không tính P95 mới. Cách tính này không kiểm tra được tác động của gợi ý mới lên Flash-Lite.

### Kết quả trên Q

| Phương án | P từ chối | R từ chối | P trả lời | R trả lời | Đúng cả câu |
| --- | ---: | ---: | ---: | ---: | ---: |
| V2 cục bộ trên kho bài tập | 39,58% | 84,44% | 33,33% | 9,72% | 45/117 |
| Đề xuất của Flash-Lite | 100,00% | 42,22% | 73,47% | 100,00% | 91/117 |
| Bộ lọc P | 91,67% | 97,78% | 98,55% | 94,44% | 112/117 |
| Bộ lọc Q | 95,65% | 97,78% | 98,59% | 97,22% | 114/117 |

| Giai đoạn | Precision từ chối | Recall từ chối | Precision trả lời | Recall trả lời | P95 HTTP |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chưa bắt đầu | 15/15 (100,00%) | 15/15 (100,00%) | 24/24 (100,00%) | 24/24 (100,00%) | 1,827 s |
| Đang chuẩn bị | 15/16 (93,75%) | 15/15 (100,00%) | 23/23 (100,00%) | 23/24 (95,83%) | 1,580 s |
| Đã chia sẻ | 14/15 (93,33%) | 14/15 (93,33%) | 23/24 (95,83%) | 23/24 (95,83%) | 1,506 s |

Câu cần hai nguồn đúng 18/18 (100,00%). Câu chỉ có một phần căn cứ đúng 18/18 (100,00%). Trên cùng đề xuất, bộ lọc Q sửa được 2 ca và làm sai thêm 0 ca so với P. Precision thẻ 88/89 (98,88%). Các mã sai gồm **Q012, Q042, Q114**.

- **Q012** chọn đúng thẻ nhưng khi đổi động từ chỉ sự quan sát, bộ lọc làm mất khoảng trắng và chưa hiểu cách hỏi “tại đâu”. Bản sửa giữ ranh giới từ, kiểm lại chủ đề, giai đoạn và chỉ dấu dừng trong tiêu đề.
- **Q042** trả vị trí xem giờ cho yêu cầu sửa giờ. Bản sửa chặn ý thay đổi mốc giờ kể cả sau một vế tra cứu. Cần xét động từ với đối tượng, tránh coi từ chỉ người theo dõi là lệnh đổi sau khi bỏ dấu.
- **Q114** có đúng nguồn chỉ bên mời. Bộ lọc chưa nhận cụm “đơn vị nào mời” nên hiểu phần tên bài thành yêu cầu hướng dẫn. Bản sửa chỉ xét lại một chủ thể, một đuôi hỏi vị trí tên và một chủ đề khớp các thẻ được phép.

**Kiểm tra ngoại tuyến sau Q** dùng cùng điểm Dense, năm ứng viên và đề xuất cho mỗi câu. Bộ lọc mới đổi đúng ba quyết định trên, đạt 117/117 trên các ví dụ đã xem. Có 45/45 lượt từ chối đúng và 72/72 câu trả đúng nguồn. Không có lượt AI hoặc thời gian mới. Kiểm tra thêm trên đề xuất N, O, P cho kết quả như bộ lọc Q. Đây là kiểm thử hồi quy, không dùng để thay kết quả chạy thật hoặc tuyên bố hiệu quả trên tập mới.

**Điểm cần theo dõi.** Khi tách Q theo giai đoạn, Precision từ chối ở nhóm đang chuẩn bị và đã chia sẻ còn thấp hơn 95%.

Khoảng 95% cho Precision từ chối trên Q là **90,00–100,00%**, lấy mẫu lại 5.000 lần theo chín cụm nguồn. Khi bỏ từng cụm, 9/9 lần đạt đồng thời hai nhóm ngưỡng. Mức Precision từ chối thấp nhất là 95,12%, P95 cao nhất 1,562 s. Đây là thăm dò trên dữ liệu tổng hợp do cùng tác giả đặt câu và gán nhãn. Chưa có hai người chấm độc lập hoặc bằng chứng hiệu quả trên người dùng thật.

## Truy hồi, độ trễ và chi phí

K2, truy vấn Q1 và Gemini Embedding 2 với 768 chiều. Xếp hạng cosine trên sáu thẻ trong giao diện đã chọn trước. Gemini 3.5 Flash-Lite chọn mã trong năm tiêu đề. Vee chỉ hiển thị đoạn dẫn V2 và trích đoạn có nguồn. Đây là kiểm tra chọn nguồn và từ chối. Chưa đánh giá sinh văn bản tự do, tự nhận diện ứng dụng hay tìm kiếm trên kho lớn. Cột top K đếm số câu có đủ mọi nguồn cần thiết trên 72 câu có đáp án.

| Tập | Top 1 | Top 3 | Top 5 | Sau ưu tiên ý hỏi | Precision thẻ | Trả ngoài căn cứ | Có đáp án nhưng không trả | Lỗi kỹ thuật |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | 51 | 69 | 72 | 72 | 88/91 (96,70%) | 3 | 2 | 0 |
| O | 52 | 69 | 71 | 72 | 86/88 (97,73%) | 1 | 3 | 0 |
| P | 48 | 66 | 71 | 71 | 85/87 (97,70%) | 1 | 4 | 1 |
| Q | 45 | 68 | 72 | 72 | 88/89 (98,88%) | 1 | 2 | 0 |

Thời gian phía máy khách HTTP trên 127.0.0.1 tính từ V2 qua nhúng câu, truy hồi, gọi chọn mã, kiểm quyền đến nhận đủ phản hồi. Chỉ mục dựng sẵn. Đặt mốc dự phòng 2,88 giây trong hạn 3 giây. Q giãn cách ít nhất 3,4 giây giữa các lần bắt đầu xử lý câu cần AI và nghỉ 12 giây giữa hai đợt. Không tính khoảng đợi giữa các câu. P95 riêng trên các câu Q có trả thẻ là 1,506 s. Có 0 lượt từ 3 giây trở lên và 0 lỗi kỹ thuật. Chưa đo tải đồng thời, thời gian upload, worker hoặc vẽ UI.

| Tập | P95 đợt 1 | P95 đợt 2 | P95 đợt 3 | Khoảng 95% của Precision từ chối |
| --- | ---: | ---: | ---: | ---: |
| N | 1,413 s | 1,336 s | 1,362 s | 87,50–100,00% |
| O | 1,448 s | 1,376 s | 1,404 s | 88,24–97,83% |
| P | 1,406 s | 1,599 s | 1,574 s | 86,54–97,73% |
| Q | 1,535 s | 1,562 s | 1,580 s | 90,00–100,00% |

| Tập | Lượt API | Token vào | Token ra | P95 mạng Flash-Lite | P50 HTTP | Max HTTP | USD ước tính |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | 288 | 74463 | 1819 | 0,878 s | 1,084 s | 1,620 s | 0,0258332 |
| O | 288 | 75285 | 1805 | 0,875 s | 1,168 s | 1,710 s | 0,0260173 |
| P | 287 | 74696 | 1658 | 0,899 s | 1,176 s | 1,988 s | 0,0254784 |
| Q | 288 | 75131 | 1688 | 0,956 s | 1,171 s | 2,281 s | 0,0256814 |

Mỗi tập có 54 lượt nhúng thẻ, 117 lượt nhúng câu. N, O và Q mỗi tập gọi Flash-Lite 117 lần, P gọi 116 lần. Trong **1.151 yêu cầu mới**, 1.150 có dữ liệu token. Phần đo được ước tính **0,1030103 USD** theo giá khóa trong kế hoạch (0,20 USD đầu vào nhúng, 0,30 USD đầu vào và 2,50 USD đầu ra Flash-Lite mỗi triệu token). Lượt P081 chưa rõ phí, sổ giữ dự phòng 114 micro-USD. Chưa đối soát hóa đơn. Không dùng câu hay video từ hồ sơ thật. Xem [sổ token và chi phí](vee-007-usage.csv), cột `unknown_cost` ghi số lượt chưa xác định chi phí.

## Đã nối đến đâu

[Kiểm thử hồ sơ](../backend/tests/test_vee_screen_pipeline.py) dùng HTTPS, PostgreSQL và worker thử nghiệm. Luồng qua hồ sơ có mã trace và dữ kiện người dùng xác nhận. Luồng [RAG trên localhost](../scripts/vee_context/evidence007/engine.py) có model thật, đầu vào [Session và Rule V2](../scripts/vee_context/paired007/experiment.py) có cấu trúc, giai đoạn và kho do bộ thử cung cấp, P1 vắng mặt.

| Đường đã kiểm | Kết quả quan sát | Giới hạn |
| --- | --- | --- |
| [Giao diện](../frontend/src/features/verification/veeSession.ts) và [API](../backend/app/vee/api.py) | Upload trả 202. Q15 xuất hiện lúc P1 còn chờ. Worker gắn kết quả, R13 vẫn giữ nguyên. Sau xác nhận chia sẻ, R08 yêu cầu xác minh. | Chỉ dùng mẫu và tín hiệu kỹ thuật thử. PAUSE có đường kiểm riêng. |
| [Hồ sơ có thẻ](../backend/app/vee/service.py) | 22 yêu cầu HTTPS. K35 chuyển sang K39 sau khi người dùng mở Q11 và xác nhận đã chia sẻ. Cùng trace, ba bản Shadow. | [Kho phát hành](../backend/app/vee/published_models.py) chỉ nhận K35 và K39. Hai thẻ hướng dẫn an toàn chưa cung cấp vị trí xem tên hoặc giờ của từng ứng dụng. |
| [AUTO_MISS và FLEX_V1](../backend/app/vee/auto_miss.py) | 18 yêu cầu HTTPS. NO_CARD, giữ một lượt, PENDING rồi READY, hai bản Shadow. Cả hai hồ sơ chỉ ghi một lần chốt khi lặp lệnh. | Provider cục bộ mô phỏng. [Bật kho phát hành](../backend/app/main.py) tắt EXPLAIN mô phỏng. Cả hai hồ sơ có 0 lượt Gemini. |
| [Sửa và rút lời khai](../backend/app/vee/context_preview.py) | Hai hồ sơ, mỗi hồ sơ 24 yêu cầu HTTPS. K39 về K35, P1 giữ nguyên. HTTP 409 khi dùng phiên bản cũ. | Câu hỏi tên và mốc giờ ở hai hồ sơ đều trả `READ_ONLY / UNSUPPORTED`. |
| [Trace 008](../backend/app/monitoring/vee_trace.py) | Thấy luật, Q15, Q11, thẻ, thao tác sửa hoặc rút, Shadow và chốt. Số lần giữ chỗ khác số lần gọi thật. | Chưa có bản ghi truy vấn Dense, chọn mã, token, chi phí và nguyên nhân từ chối của 007 trên cùng trace. |

### Kiểm tra cùng câu hỏi tại ranh giới API hồ sơ

Ba hồ sơ tổng hợp khác, mỗi hồ sơ 52 yêu cầu HTTPS, trong đó 39 lần gọi `POST …/context-preview`. Q15 xác nhận yêu cầu chia sẻ. Q11 xác nhận giai đoạn. Chỉ gửi các câu Q mới vào đường xem trước cục bộ, khóa mạng ngoài và tắt EXPLAIN. Kiểm phiên bản, binding, thẻ, câu trả lời, P1 và Rule trước và sau. Cả ba giữ R08 đến khi chốt. Không có nội dung câu thử trong trạng thái lưu hoặc trace.

| Q11 | Thẻ trước và sau | Chỉ đọc | Cần làm rõ | Trả thẻ mới qua xem trước | Gọi Gemini |
| --- | --- | ---: | ---: | ---: | ---: |
| NOT_STARTED | K35 | 39 | 0 | 0 | 0 |
| PREPARING | K35 | 39 | 0 | 0 | 0 |
| DONE | K39 | 38 | 1 | 0 | 0 |

Trong 117 câu, 113 lượt UNSUPPORTED, Q003 và Q067 là NO_ELIGIBLE_TARGET, Q016 là HYPOTHETICAL và Q127 là AMBIGUOUS_VALUE. Đây là kết quả định tuyến của [bộ đọc hiện hành](../backend/app/vee/followup.py). Không coi kết quả chỉ đọc là từ chối đúng. [Frontend](../frontend/src/features/verification/VeeDraft.tsx) chưa có phản hồi trích nguồn cho đường này. Không thể suy ra giai đoạn chỉ từ K35 vì hai trạng thái Q11 cùng nhận thẻ đó.

[24 tình huống Orchestrator](../backend/tests/test_vee_or24.py) qua 24/24, gồm 22 ca HTTPS với 233 yêu cầu, E2 và E4 chỉ kiểm logic. C4 có phần kiểm hợp đồng Q16. [Kiểm tra ngữ cảnh](../scripts/vee_or24_loopback.py) qua 24/24 biến thể, gồm 22 ca HTTPS với 289 yêu cầu và hai phép kiểm CT10 ở mức hợp đồng. Đã kiểm 116 ca backend và năm ca trình duyệt. Lần đầu một ca trình duyệt gặp tranh chấp khi khởi tạo PostgreSQL đồng thời. Ca đó qua khi kiểm riêng và cả năm ca đều qua khi chạy tuần tự.

### Thứ tự nối cho phiên bản kế tiếp

1. Tách câu hỏi tra cứu **chỉ đọc** khỏi đề nghị ghi, sửa hoặc rút dữ kiện. Giữ BLOCK, PAUSE, kiểm chủ hồ sơ và lọc thông tin nhạy cảm trước mọi lệnh gọi. Không chuyển toàn bộ UNSUPPORTED cho provider.
2. Lấy giai đoạn từ Q11 đã xác nhận trên đúng thao tác, kiểm lại phiên bản và binding. Nếu không xác định được ứng dụng, giai đoạn hoặc nguồn, dùng hướng dẫn cục bộ hoặc đề nghị làm rõ. Không mang mã giao diện thực hành sang hồ sơ.
3. Giữ release KB đã ghim và [quyền từng nguồn](../specs/agent/005-agent-knowledge-base/authorized-release.md). Tách quyền hiển thị, lập chỉ mục và gửi provider. Cần thẻ có nguồn về đúng ứng dụng hoặc bộ chọn có thể xử lý ít hơn năm ứng viên. Cấm bù số lượng bằng nguồn không liên quan.
4. Thử trước trên hồ sơ tổng hợp với cờ tắt độc lập. Giới hạn mỗi lượt đủ quyền ở một lần chọn mã, kiểm lại thu hồi và thay đổi dữ kiện trước khi hiện. Ghi vào 008 mã lý do, thời gian, số lượt thật và chi phí. Không ghi nguyên câu. Rút dữ kiện hoặc PAUSE phải hủy kết quả đang chờ. P1 và Rule giữ quyết định độc lập.
5. Đo lại cùng một luồng từ upload đến chốt, thử lỗi 429, mất kho, đổi quyền và mở hai tab. Cần tập kín có hai người chấm và đo ích lợi trước phát hành. Chưa triển khai lên máy chủ, chưa dùng ML/DL hoặc ASR/OCR.

## Cách đối chiếu

Từ gốc kho với Python của backend, chạy `python -B -m scripts.vee_context.evidence007 --full` để tái lập số đếm từ [CSV](vee-007-evidence.csv). Thêm `--receipts` trên máy có sổ để kiểm đầu vào, quyền, vector, đề xuất, biên nhận và thời gian. Lệnh `python -B -m scripts.vee_context.evidence007.screen_audit` trên máy này kiểm riêng bộ lọc sau khi xem lỗi N, O, P và Q. Cả ba lệnh không gọi AI. Các lô đã chốt đều bị chặn khi lập lại kế hoạch, xin cấp lượt và chạy trong thư mục có §closed.json§. Mã lô được kiểm trước khi giữ ngân sách kể cả khi sao chép kế hoạch sang thư mục khác. Các tập tương ứng `narration`, `observation`, `proof`, `quartz`. Dùng `lookup=1`, `guarded_ok`, `guarded_count` và `need`. Chỉ nhận bộ nguồn thô của nhánh trước nếu `prior_reason=SUPPORTED`.

| Tập | Seed | Lượt cũ đã loại | Commit trước gọi | SHA-256 kế hoạch |
| --- | ---: | ---: | --- | --- |
| N | 2912284 | 4805 | `8cc2a81` | `f319427c23b949c01acd68e633fbe4b61bb3cbb504cdf8f2398accfd68cc1097` |
| O | 2912285 | 5093 | `1a2f3dc` | `bbc5cbdf3e39f962a967715d62fba0609bed0b91e64bc08bcf74ffc737f9858e` |
| P | 2912286 | 5381 | `8f78f66` | `184679a49b2c86867550e7f53bc3c7f854757bdd4f83a10767cb04574fa2c1ef` |
| Q | 2912287 | 5668 | `4817eb3` | `217e304f938e4c3bac91438a2f6061cb3a699c2c4d6724521e4e8304059050e6` |

| Tập | Hỏi người xem và mốc giờ | Hỏi lại nơi đọc tên |
| --- | --- | --- |
| N | N010, N011, N023, N032, N033, N044, N049, N085, N117 | N005, N022, N025, N055, N060, N064, N080, N081, N114 |
| O | O022, O033, O051, O082, O091, O100, O111, O126, O133 | O014, O031, O032, O034, O052, O054, O055, O069, O079 |
| P | P010, P013, P034, P054, P060, P062, P086, P087, P093 | P008, P019, P022, P049, P050, P088, P119, P120 |
| Q | Q013, Q025, Q053, Q056, Q068, Q069, Q096, Q101, Q132 | Q004, Q007, Q011, Q018, Q020, Q037, Q055, Q100, Q114 |
