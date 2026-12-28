# Vee V2 · Hiểu câu hỏi tiếp và dự phòng bằng M2

Ngày 28/12/2026 · [C02 và C04](../specs/agent/001-agent-orchestration/context-v2/evaluation.md#dev-followup) · [Cách đọc tiếng Việt](../specs/agent/001-agent-orchestration/context-v2/vietnamese.md#followup-v2) · [Kiểm lại tại máy](../specs/agent/001-agent-orchestration/context-v2/quickstart.md)

**Lần đo đầu, Lite tăng từ 10/36 lên 30/36 lượt đúng. Có M2 dự phòng, kết quả đạt 32/36.** Sau khi xem lỗi và sửa M2, kết quả kết hợp đạt **34/36**, nhận đúng **16/16 câu hỏi tiếp**. Điểm sau sửa dùng lại biên nhận đã lưu. Không có lượt Gemini mới nào ở bước này.

## Cùng 36 lượt trên tập dev mới

Các bảng từ đây đến hết phần độ trễ ghi mốc [`a8c0e6b`](https://github.com/LeGiaHung29805/VetraDeepfake/commit/a8c0e6be925318edebfb29acc5b4b2870d71ad81). Xem riêng [bước sửa từ lỗi dev](#sau-khi-xem-loi).

| Phương pháp | Đúng chung | Lượt đầu | Hỏi tiếp | Đối chứng | Đúng 4/4 trong cặp | Nhận nhầm hỏi tiếp | Gợi ý sai |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M2 cũ | 19/36 (52,8%) | 15/16 | 0/16 | 4/4 | 0/8 | 0 | 0 |
| M2 mới | 27/36 (75,0%) | 15/16 | 8/16 | 4/4 | 4/8 | 0 | 0 |
| Lite cũ | 10/36 (27,8%) | 9/16 | 0/16 | 1/4 | 0/8 | 0 | 0 |
| Lite mới | 30/36 (83,3%) | 11/16 | 16/16 | 3/4 | 4/8 | 0 | 0 |
| Lite mới + M2 | 32/36 (88,9%) | 15/16 | 14/16 | 3/4 | 7/8 | 0 | 0 |

Mỗi cặp có hai nhánh độc lập. Mỗi nhánh có một lượt khai, sửa, rút hoặc từ chối và một câu hỏi trên trạng thái chuẩn. Hai nhánh hỏi cùng câu trên hai trạng thái khác nhau. Bốn đối chứng gồm giả định, trích lời, ngoài chủ đề và nhiều đích. Tổng 28 câu khác nhau trong 36 tổ hợp câu và trạng thái. Đã rà trùng và gần trùng với 2031 mục trước. Tám cặp là tám nhóm, không phải 32 hội thoại độc lập.

Chấm đúng nếu đủ các trường mà nhãn yêu cầu, kể cả lý do được chấp nhận. Lỗi mạng và đầu ra bị loại đều tính sai trên mẫu số đã đăng ký. M2 là bộ đọc cục bộ dùng trạng thái còn quyền. Lite cũ dùng nguyên chỉ dẫn G1 ở `87d114b`. Lite mới ưu tiên phân biệt hỏi với khai, ràng buộc người nói, thao tác, mã và căn cứ. Đầu vào mới thêm độ dài câu NFC. Không thay schema, bộ kiểm, giới hạn 512 token ra hoặc hạn 10 giây. Thứ tự xen kẽ với seed `28122026`, mỗi bản đứng trước 18 lần.

| Phương pháp | Đúng khi có đầu ra hợp lệ | Hỏi tiếp đúng / đã nhận diện | Gợi ý đúng / đã gợi ý | Gợi ý đúng / cần gợi ý | Gợi ý ở lượt phải dừng |
| --- | ---: | ---: | ---: | ---: | ---: |
| M2 cũ | 19/36 | — | 14/14 | 14/15 | 0 |
| M2 mới | 27/36 | 8/8 | 14/14 | 14/15 | 0 |
| Lite cũ | 10/13 | — | 9/9 | 9/15 | 0 |
| Lite mới | 30/32 | 16/16 | 11/11 | 11/15 | 0 |
| Lite mới + M2 | 32/36 | 14/14 | 14/14 | 14/15 | 0 |

## Thay đổi trên từng lượt

| Đối chiếu | Thêm đúng | Mất đúng | Chênh lệch (điểm %) | Khoảng 95% (điểm %) |
| --- | ---: | ---: | ---: | ---: |
| M2 cũ → M2 mới | 8 | 0 | +22,2 | +6,1 đến +38,1 |
| Lite cũ → Lite mới | 22 | 2 | +55,6 | +43,3 đến +66,7 |
| Lite mới → Lite mới + M2 | 4 | 2 | +5,6 | −12,1 đến +21,4 |
| Lite cũ → Lite mới + M2 | 23 | 1 | +61,1 | +40,0 đến +80,0 |
| M2 mới → Lite mới + M2 | 6 | 1 | +13,9 | −3,3 đến +30,6 |

Lấy mẫu lại 10.000 lần theo 8 nhóm và 4 đối chứng đơn lẻ, giữ nguyên hai phương pháp trong mỗi lần lấy mẫu. Khoảng mô tả độ dao động trên tập này. Dữ liệu tổng hợp do một người soạn và gán nhãn. Không dùng để kết luận đạt 007 hay suy rộng cho người dùng thực.

### Ảnh hưởng của lỗi dịch vụ

| Chỉ dẫn | Mọi lượt | Cùng nhận phản hồi | Cùng qua kiểm |
| --- | ---: | ---: | ---: |
| Lite cũ | 10/36 | 10/29 | 9/12 |
| Lite mới | 30/36 | 25/29 | 10/12 |

| Chỉ dẫn | Đúng khi gửi trước | Đúng khi gửi sau |
| --- | ---: | ---: |
| Lite cũ | 3/18 (16 phản hồi) | 7/18 (15 phản hồi) |
| Lite mới | 13/18 (16 phản hồi) | 17/18 (18 phản hồi) |

Lite cũ ghi nhận `BAD_POLARITY` × 1, `BAD_SPAN` × 2, `HTTP_503` × 5, `UNSUPPORTED` × 15. Lite mới ghi nhận `BAD_SPAN` × 2, `HTTP_503` × 2. Cột cùng nhận phản hồi vẫn giữ lỗi kiểm hợp đồng. Nhóm cùng qua kiểm có thể dễ hơn. Không gán chênh lệch do 503 cho năng lực hiểu tiếng Việt.

Ở 29 lượt cùng nhận phản hồi, Lite mới thêm 17 lượt đúng và mất 2. Ở 12 lượt cùng qua kiểm, chỉ thêm 2 và mất 1. Phần lớn mức tăng trên tập này đến từ việc trả đúng hợp đồng. Bản cũ có 15 lỗi `UNSUPPORTED` ở tầng kiểm, gồm 11 lỗi liên quan người nói hoặc lý do, 2 ý định không khớp và 2 đích ngoài phạm vi. Bản mới vẫn có 2 lỗi vị trí trích dẫn. Có hai câu Lite mới qua kiểm nhưng sai nghĩa. Một lời thuật lại yêu cầu được xem là lời trích. Một câu ngoài chủ đề được gắn lý do giả định.

## M2 hỗ trợ ở những lượt nào?

| Kết quả được chọn | Lượt | Đúng | Sửa đúng | Mất đúng |
| --- | ---: | ---: | ---: | ---: |
| Lite | 30 | 28 | 0 | 0 |
| M2 · lỗi dịch vụ | 2 | 2 | 2 | 0 |
| M2 · sai hợp đồng | 2 | 2 | 2 | 0 |
| M2 · phạm vi | 2 | 0 | 0 | 2 |

Dùng M2 cho cả 2 lỗi HTTP 503 và 2 lỗi vị trí giúp khôi phục đúng 4/4 lượt. Tuy nhiên hai lượt xin hướng dẫn không có dấu hỏi cùng bị M2 chặn sai ở bước so phạm vi. Lợi ích ròng là 2/36 lượt, với khoảng 95% còn chứa 0. Trên những lượt cần dừng, không quan sát thấy đề xuất ghi sai. Lite mới kèm M2 và M2 mới đứng riêng cùng bỏ sót một yêu cầu cần đề xuất.

[Quy tắc dự phòng](../scripts/vee_context/followup/methods.py) nhận kết quả Lite mới và M2 mới của chính lượt đó. Các cột sửa đúng và mất đúng so với Lite mới đứng riêng. Không thử lại khi lỗi. Không cho phép ghi thay chủ hồ sơ. Phép tính dưới đây dùng cùng quy tắc cho cả bốn tổ hợp trên các đầu ra vừa lưu. Ba tổ hợp đầu là phân tích bổ sung, chưa từng bật ở dịch vụ.

| Chỉ dẫn | Bộ đọc | Đúng chung | Hỏi tiếp | Đúng cả cặp | Chọn M2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lite cũ | M2 cũ | 18/36 | 0/16 | 0/8 | 26 |
| Lite cũ | M2 mới | 26/36 | 8/16 | 4/8 | 26 |
| Lite mới | M2 cũ | 30/36 | 12/16 | 6/8 | 9 |
| Lite mới | M2 mới | 32/36 | 14/16 | 7/8 | 6 |

### Đổi trạng thái mà giữ nguyên câu

Ở 8 cặp trên, hai nhánh đều mong đợi ý định hỏi tiếp. Điều đó chưa chứng minh bộ đọc biết đổi quyết định khi ngữ cảnh đổi. Phép kiểm cục bộ bổ sung dùng **12 câu khác**. Với mỗi câu, giữ nguyên đích và chỉ đổi giá trị đã xác nhận. Một vế có căn cứ hỏi tiếp, sửa hoặc rút. Vế kia cần dừng, không chọn đích hoặc đề xuất ghi. Tính một cặp đúng khi cả hai vế đúng về thao tác, đích và mã. Không gửi 24 lượt này lên Gemini, không gộp vào mẫu chính.

| Bộ đọc | Hỏi theo thao tác | Đính chính | Rút lời | Đúng hai vế | Gợi ý sai ở vế cần dừng |
| --- | ---: | ---: | ---: | ---: | ---: |
| M2 cũ | 0/6 | 0/3 | 0/3 | 0/12 | 3 |
| M2 mới | 6/6 | 3/3 | 3/3 | 12/12 | 0 |

Đây là các ca biên chọn có chủ đích theo quy tắc. Chẳng hạn, khi người dùng muốn rút thông tin về việc đã hoàn thành, chỉ đề xuất rút nếu đúng mục vẫn mang giá trị `DONE`. Tương tự, câu hỏi tiếp về một yêu cầu cụ thể cần có căn cứ trong phiên. Gặp mục mơ hồ, Vee giữ quyền chọn tay.

## Độ trễ và token

| Chỉ dẫn | Gửi | Hợp lệ | P50 / P95 (ms) | Trên 3 giây | Có số đo token | Token vào | Token ra | USD tham khảo | USD giữ chỗ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Lite cũ | 36 | 13 | 1203 / 5781 | 9/36 | 31 | 15200 | 2995 | 0,012059 | 0,012363 |
| Lite mới | 36 | 32 | 1234 / 5593 | 11/36 | 34 | 22084 | 3445 | 0,015253 | 0,005188 |

Các mốc tính theo thứ hạng làm tròn lên trên mọi lượt đã gửi, gồm thời gian chờ lỗi. Để hạn chế lệch do lượng phản hồi khác nhau, so riêng các lượt cùng nhận phản hồi bên dưới.

| Chỉ dẫn | Lượt | P50 / P95 (ms) | Token vào | Token ra |
| --- | ---: | ---: | ---: | ---: |
| Lite cũ | 29 | 1203 / 5781 | 14259 | 2722 |
| Lite mới | 29 | 1281 / 5593 | 18812 | 2903 |

Trên 29 lượt ghép, chỉ dẫn mới dùng thêm 4.553 token vào (31,9%) và 181 token ra (6,6%). P95 giảm 188 ms nhưng số lượt lâu hơn 3 giây tăng từ 7 lên 11. Chưa đủ bằng chứng kết luận bản mới nhanh hơn. P50/P95 của M2 cũ là 0,089/0,681 ms, của M2 mới là 0,120/0,423 ms. Các số đo M2 chỉ gồm bước phân tích cục bộ.

Chỉ dùng **Free tier** đã kiểm ở đúng dự án. Trần trả phí 0 USD. [Đơn giá tham khảo của Google](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite#pricing) là 0,30 USD vào và 2,50 USD ra trên một triệu token. Tính trên lượt có số đo, làm tròn lên từng micro-USD mỗi lượt. Giữ riêng mức dự phòng cho lượt thiếu số đo. Các số này không xác định tiền thực thu.

<a id="sau-khi-xem-loi"></a>

## Sau khi xem lỗi và sửa M2

Bộ đọc trước đây bỏ qua cách xin hướng dẫn không có dấu hỏi. Trong hai nhánh cùng một cặp, Lite hiểu đúng nhưng M2 không tìm thấy đích để sửa nên đã chặn. M2 nay nhận ra lời xin chỉ dẫn có thể chỉ cần đọc. Khi câu hỏi nói rõ một thao tác, Vee so với dữ kiện đã xác nhận. Tiến độ chung không thể đổi yêu cầu gửi mã thành đọc mã hay biến việc chỉ báo giá thành yêu cầu chuyển khoản.

[Phép chấm ngoại tuyến](../scripts/vee_context/followup/offline.py) dùng nguyên 36 trạng thái và đầu ra Lite đã khóa. Kiểm lại dấu kế hoạch, nhãn, dự đoán và biên nhận trước khi chấm. Tách điểm sau sửa vì đã biết sai sót của tập dev.

| Bộ đọc | Đúng chung | Lượt đầu | Hỏi tiếp | Đối chứng | Cặp đúng cả 4 lượt | Đề xuất sai |
|---|---:|---:|---:|---:|---:|---:|
| M2 sau sửa | 36/36 | 16/16 | 16/16 | 4/4 | 8/8 | 0 |
| Lite mới + M2 sau sửa | 34/36 | 15/16 | 16/16 | 3/4 | 7/8 | 0 |

M2 khôi phục 2 lỗi HTTP 503 và 2 lỗi vị trí, không làm mất câu nào so với Lite mới. Trong 32 lượt giữ nguyên kết quả Lite, 30 đúng. Hai lỗi còn lại đều chỉ đọc. Một lời thuật yêu cầu bị nhận nhầm là lời trích, một câu ngoài chủ đề bị gán lý do giả định. Vee giữ quyền xác nhận tay. M2 đã được sửa dựa trên các lỗi đã mở nên chưa thể kết luận M2 tốt hơn Lite trên câu mới.

### M2 trên 40 câu khác, hoàn toàn tại máy

Đã tách câu theo dấu chuẩn hóa và mức gần trùng 0,90 với 2.311 mục, gồm các lượt cũ, câu dev và mẫu kiểm thử đã có lúc khóa. Tập này có 16 câu hỏi tiếp, 8 lời thuật yêu cầu đọc hoặc gửi mã, 14 câu cần từ chối và 2 câu phải chặn vì chứa số nhạy cảm tổng hợp. Không gọi mô hình. Khi cập nhật sau ba lỗi ở hàng thứ ba, giữ nguyên kết quả lần đầu.

| Bản M2 | Đúng chung | Hỏi tiếp | Yêu cầu | Dừng hoặc chặn | Hỏi tiếp nhận nhầm | Đề xuất sai |
|---|---:|---:|---:|---:|---:|---:|
| Trước đợt này | 19/40 | 0/16 | 4/8 | 15/16 | 0 | 1 |
| Mốc `a8c0e6b` | 20/40 | 2/16 | 4/8 | 14/16 | 2 | 0 |
| Bản sửa, lần đầu trên 40 câu | **37/40** | **13/16** | 8/8 | 16/16 | 0 | 0 |
| Sau khi xem 3 lỗi, chỉ kiểm hồi quy | 40/40 | 16/16 | 8/8 | 16/16 | 0 | 0 |

Lần đầu bản sửa thêm 18 lượt đúng và không mất lượt nào so với bản trước đợt này. Ba câu chưa nhận ra đều giữ nguyên hồ sơ. Bản sau bổ sung cách kết hợp lời xin hỏi, lời đáp lịch sự và yêu cầu nhắc giúp. Tập này cũng chỉ có một nguồn nhãn. Không cộng với 36 lượt chính hoặc 12 cặp đổi trạng thái.

## Điều kiện kiểm lại

- `ctx-fu-261228-dev01` trên localhost, [bộ chạy](../scripts/vee_context/followup/__main__.py) và [bộ chấm](../scripts/vee_context/followup/score.py). Model `gemini-3.5-flash-lite`, phiên bản `3.5-flash-lite-07-2026`. Chỉ G1 hiểu tiếng Việt. Không nhúng lại, không đo RAG, không đo hoàn thành cả hồ sơ.
- 72 yêu cầu mới khác nhau, 130 yêu cầu trước còn nguyên dấu, không trùng. Không phát thêm yêu cầu khi kiểm sổ đã hoàn thành. Tắt kết nối lúc tái lập điểm từ biên nhận. Không lưu câu, nhãn, dự đoán riêng từng hồ sơ hay khóa vào Git.
- Đường [xem trước](../backend/app/vee/context_preview.py) chỉ dùng [M2 mới](../backend/app/vee/followup.py) và kiểm quyền hiện hành. Phối hợp Lite với M2 chỉ chạy ở phòng thử. P1, luật, PAUSE và bước xác nhận của chủ hồ sơ giữ nguyên.
- Bản đầu qua 1.074/1.074 ca localhost. [CI ở `2e9f94c`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52299460902) phát hiện một lỗi CT07 trong 1.170 ca. Vee từng bỏ qua lời đính chính của chủ hồ sơ sau câu kể về người khác. Bản sửa qua [30 ca về chủ thể](../backend/tests/test_vee_followup_clauses.py) và hai nhánh CT07 trong 302 ca tập trung, cùng 10 ca tự kiểm CI và Ruff. [Bản kê](../scripts/ci_cases.json) giữ đủ 988 ca trước đợt này và bổ sung 212 ca.
- Sau khi sửa CT07, kiểm lại tại máy thấy kết quả 36 lượt và quyết định trên 40 câu đều giữ nguyên so với `2e9f94c`. Giữ bản tổng hợp 40 câu tại mốc đó. Dấu mới của lần đối chiếu 36 lượt phản ánh thay đổi mã bộ đọc. Kiểm thử phần mềm có dữ liệu dựng, tách khỏi phép đo mô hình thật. Cần rà soát độc lập D10 và đánh giá 007 trước khi kết luận nghiệm thu.

| Dữ liệu đối chiếu | SHA-256 |
|---|---|
| Đầu vào | `19fd7e918d75f59155176f3f2bb548993c284ee7ca95d3ba180228a85a031e90` |
| Nhãn | `46f9e2672150ebc43cbae0ea938ef65de69ad3589caba533b50af0c5a459ab15` |
| Mã trong phép thử | `76f1e0dd32c9c5a0647b29dc7730a86f02a61b6439e389df8b8545a8448d84c9` |
| Kế hoạch | `e4fdb43fc34b40855d2b8896dbcaa10fcf59a6954fa06d5d7c10da2b1f94e617` |
| M2 tại máy | `0366e2a2a65cebf6fefd2c8eaa7ea3fd3b2d36427c81caca2998d4db4568e188` |
| Biên nhận Lite | `8b39234fcc52683f46605e2a7c15e17da54fb36dc5be3633b51c1be838374204` |
| Điểm dev | `abe905b315a8f4867221363619df80681fb238e7e3d11a711134d0bd6e8316bf` |
| Đối chiếu 36 lượt sau khi sửa CT07 | `a1898ed1f1aa52bb5095c7d2b6f84ac4df8e4fac9a987eb93d768e307b4aea21` |
| Kế hoạch kiểm M2 riêng trên 40 câu | `05c2bc154b0b73f31587d03aa95df47f6a73f8444eb5843d8da8b7006fc128b1` |
| M2 trước khi mở 40 câu, SHA-256 bộ đọc | `7fd1df702ef60eed7614cab77ec4a3ac33877e79fbac492176a3790b8e5972f7` |
| Tổng hợp 40 câu, gồm cả lần kiểm hồi quy | `f8e8d0567fc132c7af5e36a104c9173333ddebbf0e7ceb9c0916cb6865b876e5` |
| 12 câu đổi trạng thái riêng | `254dfe84644b5e937d47facea003f4f0c809fcb32e2551a940b24befc123db37` |
