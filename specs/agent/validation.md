# Kiểm tra hồ sơ duyệt

[Hồ sơ](README.md) · [Bộ kiểm tĩnh](validate_review.py)

Dùng Python 3.10+ với jsonschema 4, từ gốc repository. Chạy không kèm `-O` để các phép kiểm có hiệu lực.

```powershell
python -B specs/agent/validate_review.py
git diff --check
```

## Risk Policy v1.0

Lệnh trên tự chạy [bộ kiểm Shadow ngoại tuyến](check_risk_policy.py) với [schema](001-agent-orchestration/contracts/risk_policy.schema.json) và [36 ca](001-agent-orchestration/samples/risk_policy.json). Kiểm luật thắng qua 003, phép tính 70/30, mọi mã Q11, điểm nền, hai cận, ca thiếu loại, mâu thuẫn và NA. So khớp từng dòng RP với bảng trong [Risk Score](001-agent-orchestration/risk-score.md#ca-đối-chiếu-cho-or-a26). Kiểm ngưỡng 0, 34, 35, 69, 70, 100, dải điểm B0–B3 khi đủ loại, cùng 11 đối chứng âm về thao tác, tiến độ, xung đột và trường ngoại lai.

Bản hiện hành gồm 46 cặp schema, 1.471 dòng và 73 mã chỉ số. Phần tăng gồm 36 ca RP và tám hàng scorecard RISK_V1. Kết quả kiểm tĩnh độc lập với trạng thái NOT_RUN của scorecard. H01–H12, HTTP và độ trễ đã có [bằng chứng cục bộ riêng](../../reports/vee-risk-p95.md). Nhãn chuyên gia và thử tải thực còn mở. Biên bản bên dưới giữ số liệu lịch sử.

## Biên bản 21/12/2026 · ENG03_44

[Ma trận và cách đọc các ca nền](acceptance44.md) · [Bộ kiểm riêng cho ENG03_44](check_eng03.py) · [Danh mục câu nền](004-agent-question-bank/catalog44.md)

| Phép kiểm | Kết quả trên bản tài liệu | Giới hạn |
|---|---|---|
| Hình dạng và liên kết | 45 cặp JSON Schema Draft 2020-12 và mẫu, 1.427 dòng. Kiểm khóa JSON trùng, trùng định danh, tham chiếu, trường bắt buộc và liên kết tệp. | Dòng là đơn vị của từng tập, không phải số người, video hoặc ca độc lập. |
| ML0 | 20 bản ghi nguồn liên kết với 11 trong 33 ca. So D, N, Y, F, trích dẫn và trạng thái hiệu lực. | Nhãn do tác giả gắn. Chưa chạy bộ trích. |
| Bộ câu nền | 18 câu, 88 lựa chọn. Mỗi câu có đầu vào tối thiểu để mở và đối chứng loại bỏ. Kiểm 664 tập con gồm cả rỗng, 114 được chấp nhận và 550 bị từ chối. SKIP kiểm riêng. | Mỗi tập con xét một lần, không tính thứ tự. Q08 có 33 tập hợp lệ trong 127 tập không rỗng. |
| Hành vi nền | 33/33 ca trùng kỳ vọng về câu, luật, hành động, thẻ chính và lời dẫn. Kiểm ba câu thay thế, giới hạn ba lần, thẻ sai việc và nguồn bị phủ định. | Một bước đã gắn nhãn cho mỗi ca. Không mô phỏng HTTP hay xác thực quyền. |
| Luật và phiên bản | 257 đầu vào kiểm bốn hành động, 14 hàng có thể thắng. 10 ca protocol44 kiểm phép chiếu sau trả lời. | Thứ tự luật đúng trên mẫu chưa chứng minh tỷ lệ cảnh báo sai thực tế. |
| Hồi quy lịch sử | 60 ca và 49 đường đi QB-C.2 chạy riêng. EE1 giữ 110 ví dụ phát triển và 52 tình huống duyệt. | Không nhập nhãn của các câu đã đổi nghĩa vào tập nền. |
| Nguồn và diễn giải | 89 ca thẻ, 30 cấu hình cổng, 21 nhánh phản hồi, 18 bước ngân sách và 3 lần phát lại tri thức. | Quyền đang giả lập. Không có cuộc gọi nhà cung cấp. |
| Báo cáo | 65 mã chỉ số duy nhất, đủ hàng trong bảng và phiếu, mọi giá trị null với NOT_RUN. | Chưa có số đo sản phẩm. |

### Thử khả năng phát hiện lỗi

Đã thay lần lượt từng giá trị trên bản sao độc lập trong bộ nhớ và chạy lại hàm `check_profile`. Tám biến thể đều bị từ chối. Có thể tái kiểm bằng cách thay đúng một biến thể trên bản sao tạm và chạy lệnh trên. Kỳ vọng mã thoát khác 0, đối chiếu lại nguyên bản sau mỗi lượt.

| Mẫu | Biến thể sai |
|---|---|
| SPLIT | Gán R02 và PAUSE khi hai yêu cầu khác nhau |
| SCREEN | Gán K07 khi chỉ xác nhận chia sẻ màn hình |
| NAME | Gán MISMATCH_NOW khi thiếu bằng chứng về sai bên nhận |
| EV_02 | Đổi action_ref từ ACT_B thành ACT_A |
| EV_01 | Đặt start_ms = 1001 sau end_ms = 900 |
| Q15 của questions44 | Bỏ mọi điều kiện all ngoài PERSONAL |
| NAME_LIMIT | Phát Q04 và trả lời YES sau khi đã hết lượt |
| MIXED_AI | Gửi AI_IMAGE cùng NONE |

Các kiểm này không bao phủ đồng thời, phân quyền thật, phát lại sau xóa, trích ASR/OCR, chất lượng tiếng Việt, hiệu năng hoặc tích hợp backend. Xem [007](007-agent-evaluation/spec.md). Duyệt tài liệu không thay thế nghiệm thu hệ thống.

## Lịch sử kiểm trước khi bổ sung bộ nền

## Kiểm bổ sung

257 đầu vào bảng quyết định, 14 hàng có thể thắng, 127 tập lựa chọn Q08, liên kết hai loại nguồn trên 22 thẻ, 65 ca kiểm K01–K16 và 24 ca kiểm K17–K22. Bộ kiểm chỉ xác nhận siêu dữ liệu. Vòng kiểm bài báo thực hiện riêng tại [sổ đối chiếu](005-agent-knowledge-base/verification.md). Không dùng lại đầu ra kiểm tĩnh để báo cáo chất lượng vận hành.

Kết quả kiểm tĩnh ngày 20/12/2026 đạt 25 cặp schema/mẫu, 257 đầu vào (7 sự kiện rủi ro và 1 cờ xung đột, cộng ca thiếu dữ kiện), 14 hàng có thể được chọn, 33/127 tập Q08 được chấp nhận đúng dự kiến và 24 ca truy hồi mới. Vẫn cần thử với dữ liệu thật sau duyệt.

Phạm vi bổ sung ngày 21/12/2026 gồm [bằng chứng biên soạn K01–K16](005-agent-knowledge-base/verification.md) và [65 ca kiểm điều kiện](007-agent-evaluation/samples/card_review.json). Kiểm tĩnh không chứng nhận nhà xuất bản, không xác nhận quyền thương mại và không đo hiệu năng trên video.

Kết quả ngày 21/12/2026 · 26 cặp schema/mẫu, 22 hồ sơ căn cứ, 89 ca điều kiện thẻ và 60 ca hội thoại qua kiểm tĩnh. Không gọi mô hình bên ngoài. Các nguồn không tải lại được được ghi riêng trong sổ đối chiếu.

## QB-C.2

Bổ sung 49 đường đi, trong đó 19 ca im lặng ngay và 35 lượt trả lời hoặc bỏ qua trên 30 ca còn lại. Kiểm cả 94 lựa chọn, đường SKIP, điều kiện thiếu, dữ kiện đã biết, chặn hỏi lại, giới hạn ba câu, ưu tiên thẻ và năm gợi ý cục bộ. Các cờ được gắn trước, quyền dùng thẻ và gợi ý là giả lập. Không dùng kết quả này để suy ra độ chính xác khi phân tích video thật.

## EE1 · Trích xuất sự kiện

[Danh mục](002-agent-data-foundation/catalog.md) có 12 mã, 52 nhóm từ với 174 biến thể, 22 mẫu cấu trúc, 110 ví dụ phát triển và 52 tình huống duyệt. Kiểm schema 5 kho, nguồn khai báo, điều kiện SELF_ONLY, phép đo SYNC, trùng câu sau chuẩn hóa, 22 cặp khớp và phản ví dụ cùng các luật mẫu. Đây là kiểm tĩnh trên nhãn dựng sẵn. Chưa kiểm chất lượng ASR, OCR, mô hình ngữ nghĩa hoặc phép đo SYNC trên dữ liệu thật.

## Kiểm bổ sung theo ENG03 v4.4

Bộ kiểm đảo kết quả ở cả 30 cấu hình, liên kết 21 nhánh phản hồi với 001, kiểm 18 bước ngân sách trên 4 hồ sơ, 3 câu có phiên bản ENG03_44 và 12 lệnh mới kiểm đáp án theo phiên bản, 10 ca chuyển từ câu trả lời sang luật và 3 ca trước, sau phát hành và thu hồi giả lập. Từ chối mẫu sinh khi MATCH, PAUSE hoặc gắn thẻ vào đầu ra MISS. Không gọi mạng. Phần QB-C.2 và EE1 được kiểm riêng để bảo toàn tài liệu thử nghiệm.

## R8 · Nghiệm thu tĩnh bốn phần

Lệnh đầu trang chạy cả [check_r8.py](check_r8.py). Bộ kiểm giữ nguyên phép thử R7 và so riêng các bổ sung dưới đây.

| Phần | Điều đã kiểm trên bản soạn | Cần đo sau duyệt |
|---|---|---|
| Thẻ và quyền | 40 liên kết phiên bản, 80 nguồn trong sổ, 162 ca cho K23–K40 và 20 cặp R7/R8. Kiểm yêu cầu, phủ định, thu hồi và quyền mô phỏng. | Chuyên gia xác nhận nghĩa, tính độc lập, thời hạn và quyền dùng nội dung. |
| Ca hợp lệ | 20 họ gồm 80 ca hợp lệ và 20 đối chứng. Đối chiếu luật trên dữ kiện đã gắn. | Bộ trích từ video và việc người xem có cảm thấy bị cảnh báo quá mức. |
| Đánh giá độc lập | 16 đầu vào, 16 phân nhóm, 16 phiếu giả lập. Kiểm hash, giao nhóm, phân xử và cờ cấm báo cáo. | Tuyển mẫu độc lập và chấm thật sau khi duyệt quyền. |
| Kho thiếu tri thức | Phát lại 27 sự kiện, đối chiếu 6 trạng thái, kể cả rút đồng ý và xuống dưới ngưỡng. | Xóa dẫn xuất thực, đo độ trễ và kiểm truy cập. |

Bổ sung 21 phép thử âm tự động gồm 12 thay đổi quan hệ giữa dữ liệu và 9 vi phạm schema. Bộ kiểm phải từ chối từng biến thể. Không cộng chúng vào số ca độc lập. Xem [phiếu duyệt](review-r8.md) và [16 chỉ số mới](metrics.md#r8).
