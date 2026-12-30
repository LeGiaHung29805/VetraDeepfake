# Agent 007 · V2 và Gemini 3.5 Flash-Lite trên 108 tình huống mới

**29/12/2026 · DEV_ONLY · giữ V2 cho hồ sơ.** Thử ở hai vị trí khác nhau. Khi chỉ diễn đạt từ nguồn đã chọn, Flash-Lite thay đổi câu chữ ở 11 lượt nhưng không tăng độ phủ. Khi được đề xuất nguồn trong phòng thử, Flash-Lite xử lý tốt hơn câu gián tiếp nhưng trả cả 5 câu cần từ chối. Không bật chọn thẻ tự động.

[Bảng từng câu](vee-007-paired.csv) · [Mã đối chiếu](../scripts/vee_context/paired007/) · [Hợp đồng 007](../specs/agent/007-agent-evaluation/independent.md)

## Mẫu và phạm vi

Hai bộ mới tự soạn riêng bằng tiếng Việt, 24 thẻ hư cấu mỗi bộ. Các câu hỏi xoay quanh thanh toán, chia sẻ màn hình và cài ứng dụng trong giao diện diễn tập. Dữ kiện đã cấu trúc, trạng thái chặn và tiến độ được cấp trước. Mỗi bộ có 6 cụm việc × thời điểm, mỗi truy vấn hợp lệ có 4 ứng viên cùng điều kiện. Tách bản nhập, nguồn và kỳ vọng tác giả, ghim SHA-256 trước khi gọi. Kiểm câu theo chuẩn hóa và độ giống ký tự ≥ 0,90 trên phạm vi kiểm của dự án với 2.365 mục cũ và 68 câu LT2, đối chiếu chéo hai bộ. Cùng tác giả, cùng miền và cùng luật. Chưa có người giữ tập, hai phiếu kín, người dùng tự nhiên, đo hiểu bước tiếp hoặc phán quyết độc lập. Không suy ra hiệu năng thực địa hay hoàn tất M007-01–03, M007-05–08.

Mỗi nhánh chạy Session và Rule V2 thật tới chốt, dùng bộ chọn phòng thử trên kho tổng hợp thay 005. Ghép theo mã, so chữ ký dữ kiện, quyền, bản luật, mẫu, hành động và thẻ gốc. Hai nhánh đều để P1 vắng mặt. Cặp khớp hành động và kỳ vọng cấu trúc 72/72 và 36/36. Chưa đo P1 thật, hội thoại nhiều lượt tự nhiên, HTTP hồ sơ, UI hay EXPLAIN chính thức khi VERIFY + MISS. Không gửi dữ liệu người dùng hoặc kho TEST_R8.

Mỗi câu chạy một lần cho mỗi nhánh, luân phiên thứ tự, ba đợt ngắn gồm các câu khác nhau. Đo từ lúc bắt đầu xử lý đến khi client HTTP trên 127.0.0.1 nhận trọn câu, gồm công việc đo và ghi sổ, trừ xây chỉ mục. P50 là trung vị, P95 lấy hạng ⌈0,95n⌉. Chỉ số chính là khớp đủ tập nguồn, thừa hoặc thiếu một ý đều trượt. Câu không cần thẻ đúng khi không trả thẻ. Đếm cả từ chối và dự phòng. Khoảng 95% lấy lại mẫu ghép cặp theo cụm 5.000 lần với seed 7291226. Chỉ có 6 cụm mỗi bộ, không dùng để quyết định phát hành.

## R · 72 cặp kiểm RAG và diễn đạt có nguồn

V2 ghim nguồn bằng điều kiện và từ điển ý. Nhánh thử thêm Gemini Embedding 2 trực tiếp 768 chiều trên truy vấn Q1, K2 thêm ngữ cảnh cho mỗi mục, hợp nhất BM25 và cosine bằng RRF với k = 60. Cả hai cùng chạy bộ lọc ý V2. Chỉ khi top 3 chứa đủ nguồn đã ghim mới gọi Flash-Lite G4a để trả câu nguyên văn từ các phương án được phép. Kiểm trích dẫn, quyền, thời điểm và đủ ý. Trình sinh không thể bổ sung ý bị V2 bỏ qua.

| Chỉ báo | V2 | V2 + truy hồi + Flash-Lite |
|---|---:|---:|
| Đúng cả quyết định từ chối | 55/72 | 55/72 |
| Đủ nguồn trên câu có đáp án | 31/48 (64,58%) | 31/48 (64,58%) |
| Đủ nguồn trên số đã trả thẻ | 31/31 | 31/31 |
| Không trả thẻ khi cần dừng | 24/24 | 24/24 |
| P50 / P95 cả 72 cặp, ms | 12,152 / 22,553 | 573,653 / 1.346,692 |
| P50 / P95 trên 31 cặp có sinh, ms | 12,081 / 28,110 | 1.197,112 / 1.447,304 |

Trong 60 câu tra kho, 29 câu không qua điều kiện chọn thẻ, gồm 12 câu âm và 17 câu bị bỏ sót. 12 ca khác dừng trước cả truy hồi và sinh, gồm 6 PAUSE, 2 thu hồi, 1 lỗi tra, 1 không có thẻ, 1 mơ hồ, 1 thiếu dữ kiện. 31/31 lần sinh qua kiểm 42 câu trích, P95 mạng sinh 946,912 ms, P95 mạng nhúng truy vấn 607,677 ms. Tất cả tới localhost dưới 3 giây, tối đa 1.966,168 ms. 20/31 lời đáp giống hệt V2, 11 khác cách diễn đạt. Không có cặp tăng hay giảm số lần đúng nguồn vì dùng chung điều kiện. Chưa đo sở thích người xem.

| Xếp hạng trên 48 câu có nguồn | Hạng 1 trúng một ý | Đủ ở top 2 | Đủ ở top 3 | MRR |
|---|---:|---:|---:|---:|
| R1 · Search cục bộ K0 | 40 | 43 | 48 | 0,9097 |
| R2 · BM25 K2 | 45 | 45 | 48 | 0,9618 |
| R3 · Dense K2 | 47 | 47 | 48 | 0,9861 |
| R4 · RRF K2 | 45 | 47 | 47 | 0,9635 |
| R5 · Search K0 kết hợp Dense K2 | 44 | 46 | 48 | 0,9549 |

Dense thêm 2 và mất 0 ở top 2 so với BM25, khoảng chênh 95% từ 0 đến +12,5 điểm %. RRF mất R55 ở top 3, dù từng nhánh riêng đều giữ thẻ ở hạng 3. R1 và R5 dùng cấu trúc mục khác, không tách riêng được hiệu ứng cách chia đoạn. Không chọn thuật toán theo bộ này.

**17 lần thiếu câu trả lời.** Trực tiếp 20/24, hai ý 11/12, gián tiếp 0/12. 12 câu gián tiếp thiếu từ kích hoạt ý, dù Dense tìm đủ cả 12 trong top 3. Bốn câu chứa “dùng” hoặc “ứng dụng” bị đồng nhất với “đừng” sau khi bỏ dấu (R09, R17, R20, R56). R18 có “chứ?” ở cuối. Giữ nguyên mọi lần trượt. Không thử lại các câu này.

## S · 36 cặp mới để chẩn đoán chọn nguồn

Chốt sau khi thấy lỗi R, dùng câu và thẻ khác. Cố ý làm khó bằng 12 câu gián tiếp, 6 câu trực tiếp có yếu tố dễ nhầm dấu, 6 câu hai ý và 12 câu âm. Ba nhánh cùng xem bốn thẻ hợp lệ. V2 gốc, bản cục bộ giữ dấu ở “dùng”, “ứng dụng”, “chứ?” và Gemini G3 chọn 0–3 mã trên cả bốn ứng viên do BM25 K2 sắp thứ tự. Dựng nguyên văn tại máy, chỉ trong phòng thử. Không gọi embedding hay G4a ở S. G3 không được ghi phiên. Không gộp với R, không coi đây là một phép đo trước và sau trên cùng phân bố.

| Chỉ báo | V2 | Giữ dấu | Flash-Lite chọn nguồn |
|---|---:|---:|---:|
| Khớp tập nguồn hoặc từ chối đúng | 17/36 | 23/36 | 30/36 |
| Đủ nguồn trên câu có đáp án | 5/24 | 11/24 | 23/24 |
| Đủ nguồn trên số đã trả thẻ | 5/5 | 11/11 | 23/29 (79,31%) |
| Câu gián tiếp đúng | 0/12 | 0/12 | 11/12 |
| Câu hai ý đúng | 5/6 | 5/6 | 6/6 |
| Từ chối đúng | 12/12 | 12/12 | 7/12 |
| P50 / P95, ms | 2,247 / 20,549 | 2,149 / 18,412 | 761,405 / 938,018 |

So V2 gốc, giữ dấu thêm 6, mất 0. G3 thêm 18, mất 5, 13 hòa, chênh +36,11 điểm %, khoảng 95% +19,44 đến +47,22. 36/36 lần chọn hợp lệ về định dạng và quyền. Sáu lần sai nghĩa gồm S07 hỏi giờ vào cổng trả tiền nhưng chọn người nhận, S02 và S26 chỉ trả một phần yêu cầu, S08, S11, S33 chọn thẻ gần nghĩa cho yêu cầu ngoài kho. Kém nhất ở cụm chuẩn bị trả tiền thuê sân, 3/6. Nếu áp mốc số học M005-01, G3 thiếu precision 95%, V2 và bản giữ dấu thiếu recall 90%. Ưu tiên giữ dấu, kiểm đủ từng vế và chặn yêu cầu ngoài kho trước khi dùng gợi ý của model. Thử trên nhóm mới trước khi cấp quyền hiển thị.

## Biến động và chi phí

| Đợt | R đúng / 24 | R lượt sinh | R P95, ms | S V2 đúng / 12 | S G3 đúng / 12 | S G3 P95, ms |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 20 | 13 | 1.275,300 | 5 | 8 | 963,360 |
| 2 | 16 | 8 | 1.373,171 | 5 | 12 | 938,018 |
| 3 | 19 | 10 | 1.346,692 | 7 | 10 | 936,938 |

| Mục | Lượt có usage | Token vào | Token ra | USD niêm yết |
|---|---:|---:|---:|---:|
| Chỉ mục K0 dừng | 24 | 1.713 | — | 0,0003426 |
| Chỉ mục K2 đã dùng | 24 | 2.161 | — | 0,0004322 |
| Truy vấn | 60 | 2.395 | — | 0,0004790 |
| Diễn đạt G4a | 31 | 3.795 | 1.930 | 0,0059635 |
| Chọn nguồn G3 | 36 | 10.055 | 514 | 0,0043015 |
| Tổng | 175 | 20.119 | 2.444 | 0,0115188 |

Ước theo giá chuẩn USD trên một triệu token, [Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite#pricing) 0,30 vào và 2,50 ra, [Embedding 2](https://ai.google.dev/gemini-api/docs/models/gemini-embedding-2#pricing) 0,20 trên văn bản. Không có hóa đơn trong phép đo. Sổ làm tròn lên từng yêu cầu ghi 11.587 micro-USD. Tính cả K0, R tốn 0,0001002 USD mỗi câu đăng ký và 0,0002328 USD mỗi câu có đủ nguồn được trả. S tốn 0,0001195 USD mỗi câu đăng ký.

K0 đã nhúng 24 thẻ rồi dừng vì truy cập SQLite từ luồng khác, chưa gửi truy vấn. Vector K0 chỉ ở RAM. Chuyển ghi sổ về luồng sở hữu, lưu vector theo hash ở máy, khóa K2 có ngữ cảnh khác trước khi tiếp tục. Không gửi lại K0. Đối chiếu 310 yêu cầu cũ, sau K0 là 334, trước S là 449. Hai đợt có 175 yêu cầu mới khác nhau, không bù lượt. Không tính GET tra model vào số lượt suy luận. Trần đặt cho cả hai là 0,15 USD, đã đóng mọi lối chạy trực tiếp của đợt.

## Kiểm lại ngoại tuyến

Từ gốc repo, Python 3.12 và môi trường backend, không cần khóa.

```powershell
python -m scripts.vee_context.paired007
python -m pytest -q scripts/vee_context/test_paired007.py
```

Lệnh đầu kiểm SHA-256 CSV theo UTF-8 LF, tính lại tỷ lệ, độ trễ và chênh lệch ghép cặp. Mỗi dòng là một cặp. `need` là số nguồn cần, `correct` kiểm đủ bộ, `count` là số thẻ đã trả. `last_required_rank` là hạng thấp nhất trong toàn bộ ý cần. Ô trống là không áp dụng. Chỉ tại máy giữ sổ, thêm `--receipts` để đọc SQLite ở chế độ chỉ đọc, đối chiếu ghim gói, từng lượt và từng đầu ra, rồi tính lại chi phí. [Bản thử](../scripts/vee_context/paired007/experiment.py) · [Kiểm toàn vẹn](../scripts/vee_context/paired007/final.py).

| SHA-256 | R | S |
|---|---|---|
| Kế hoạch | `4459e34d807210548e1b227934392a0e169bcf921f025bc5eb200d0ccc4bed5d` | `fce89c4de42177f33a97a0f9422cc8a5a778173edb673c50b6be3e6327a35038` |
| Đầu ra ghép cặp | `0b8113e34732c9b3c98cdf176a30aa78c6a8d60383bd324dee24e3238e1b67aa` | `305263ca9a8e36e435f16bf9d62311f283de93e126267192d86ce0c94e4e6d8a` |
| Sổ trực tiếp | `49b0abaad6a2ff46f49fd9ae579bd8c7cdf14c1752ff5b7bac84c6808a7de7c0` | `56fffd9332b3a58c78cec7c943d05ffa846fd54438a1ac3357c558f3e3e7bf97` |

`gemini-3.5-flash-lite` ghim `3.5-flash-lite-07-2026`, `gemini-embedding-2` ghim `2`. Mã kiểm đầu vào, nguồn và nhãn nằm trong [kế hoạch R](../scripts/vee_context/paired007/plan.py) và [kế hoạch S](../scripts/vee_context/paired007/focus.py). Bộ câu sau đo chỉ dùng hồi quy. Hành vi dịch vụ và quyền phát hành giữ nguyên.
