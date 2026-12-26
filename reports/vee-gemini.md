# Vee · Thực nghiệm Gemini trên tiếng Việt

Ngày 27/12/2026, hai lượt gọi thật qua Gemini Developer API. [Bảng 88 dòng theo từng ca và từng lượt](vee-gemini.csv) · [Bộ dữ liệu, nhãn và hàm chấm](../scripts/vee_rag_eval.py) · [Demo](../scripts/vee_rag.py).

**Đề xuất thử tiếp Dense top 3 với cổng điều kiện của Vee.** Cả ba cách truy hồi bằng văn bản đều trả ứng viên cho cả 6 câu ngoài phạm vi. Không dùng thứ hạng để xác định đủ căn cứ hoặc thay quyết định của Rule. Đợt này có 8 lỗi 503 trong 32 lượt sinh, chưa phù hợp để bật đại trà.

## Truy hồi

18 tài liệu giáo dục do trợ lý viết riêng, 38 câu có đáp án gồm hai câu cần hai thẻ và 6 câu ngoài phạm vi. Cùng tập ứng viên cho bốn cách. Nhãn DEV do trợ lý soạn trước khi chấm, chưa có đánh giá mù hay nhãn chuyên gia. Chỉ dùng mã thẻ tại máy để so với bộ chọn hiện hành. Không gửi TEST_R8, hồ sơ, video, nhãn, P1, điểm Shadow, lời Rule hay khóa truy cập vào prompt.

| Cách | Hit@1 | Hit@3 | Recall@3 | MRR | nDCG@3 | P95 xếp hạng cục bộ |
|---|---:|---:|---:|---:|---:|---:|
| Vee hiện tại, có sẵn dữ kiện cấu trúc | 38/38 | 38/38 | 100% | 1,000 | 1,000 | 0,010 ms |
| BM25 | 22/38 | 30/38 | 78,95% | 0,708 | 0,707 | 0,088 ms |
| Dense | 33/38 | 38/38 | 100% | 0,930 | 0,948 | 1,080 ms |
| Hybrid RRF | 28/38 | 35/38 | 92,11% | 0,841 | 0,848 | 1,186 ms |

Bộ chọn có lợi thế từ dữ kiện gắn nhãn, loại được cả 6 câu ngoài phạm vi. Ba cách còn lại chỉ nhận văn bản và chưa đặt ngưỡng từ chối. Hit và MRR tính trên 38 câu dương. Thời gian xếp hạng đo trên 44 câu của edu02 khi đã có vector, không gồm mạng, lập chỉ mục, gắn nhãn và Rule. BM25 dùng k1=1,2 và b=0,75. Dense dùng cosine, [Gemini Embedding 2](https://ai.google.dev/gemini-api/docs/embeddings) 768 chiều với tiền tố tìm kiếm bất đối xứng. RRF cộng nghịch đảo với k=60 trên 10 vị trí đầu mỗi nhánh.

## Sinh và kiểm căn cứ

Bảng trên chấm truy hồi ngoại tuyến, có cả ca PAUSE. Demo tương tác kiểm Rule trước mọi cuộc gọi. Mỗi lượt có 6 PAUSE và 22 ca thiếu căn cứ hoặc không khớp, cả 28 đều bỏ qua LLM. Chỉ 16 VERIFY đi tiếp. Chọn ứng viên Dense top 3 nằm trong danh sách thẻ hợp lệ theo dữ kiện. Khóa tập đầu vào, kiểm quyền trước và sau khi sinh. Mô hình chỉ thấy câu hỏi mới cùng đoạn nguồn mới có số tham chiếu tạm. [Bộ kiểm](../backend/app/vee/rag_pilot.py) chỉ hiện câu trọn vẹn khớp nguồn, tối đa hai câu. Sai một vế thì loại toàn bộ và giữ lời Rule. Cách này đo trích dẫn và khả năng trả lời có nguồn, chưa đánh giá diễn giải tự do hay mức hữu ích đối với người dùng.

| Lượt | Đúng nguồn và đúng nhãn | HTTP 503 | Sai trích dẫn | Token LLM vào / ra | P50 / P95 LLM | USD LLM theo giá niêm yết |
|---|---:|---:|---:|---:|---:|---:|
| edu01 · vector tính theo lô | 10/16 | 5 | 1 | 2.009 / 489 | 1.040 / 3.248 ms | 0,0018252 |
| edu02 · vector từng truy vấn VERIFY | 13/16 | 3 | 0 | 2.389 / 587 | 998 / 2.108 ms | 0,0021842 |

23/32 lượt có câu được hiện, cả 23 trích đúng nguồn thuộc nhãn. Một đầu ra thiếu căn cứ bị loại, 8 lỗi máy chủ chuyển về hướng dẫn cục bộ. Không tự thử lại. Mọi P95 theo hạng làm tròn lên và gồm lỗi. Mỗi nhánh chỉ có 16 lượt sinh nên P95 là mẫu chậm nhất. Hai lượt dùng cùng mô hình Gemini 3.5 Flash-Lite và cùng prompt. Chưa thể quy chênh lệch tỷ lệ thành công cho phương pháp truy hồi.

**Độ trễ edu02** · P50/P95 embedding 759/818 ms, đầu cuối từ lúc xử lý câu đã chọn tới kết quả 1.768/2.883 ms, chưa gồm hiển thị trình duyệt. Hai lô tạo chỉ mục gồm 18 tài liệu trong 1.705 ms và 44 câu trong 2.429 ms. Trình duyệt thật ở 360/768/1440 px kiểm thêm VERIFY K10 có nguồn, PAUSE R01 và INSUFFICIENT R13. Ca K10 mất 1.877 ms phía máy chủ, 215 token vào kể cả embedding và 81 token ra. Kiểm trình duyệt tách khỏi hai lượt.

**Chi phí** · Chỉ mục 769 + 1.155 token được dùng chung. edu02 thêm 433 token embedding kể cả ca LLM gặp lỗi. Theo [giá chuẩn Google](https://ai.google.dev/gemini-api/docs/pricing), mỗi triệu token embedding văn bản là 0,20 USD, Flash-Lite vào 0,30 USD và ra 2,50 USD. Tổng hai lượt ước tính 0,0044808 USD trên phần đo được. Bài kiểm giao diện thêm 0,000264 USD. Thiếu trường sử dụng của 8 lần 503. Không suy phí thực thu hoặc miễn phí từ bảng này.

## Chạy lại

Dùng Python 3.12 trong môi trường backend từ gốc repo. Chỉ truyền `GEMINI_API_KEY` qua môi trường của tiến trình. Tùy chọn `VETRA_GEMINI_EMBEDDING=gemini-embedding-2`, `VETRA_GEMINI_MODEL=gemini-3.5-flash-lite`. Không gắn khóa vào trình duyệt, lệnh gọi, báo cáo hoặc Git. Chạy lại có thể phát sinh phí.

```powershell
python -B -m scripts.vee_rag run --label batch-run --refresh
python -B -m scripts.vee_rag run --label live-run --live
python -B -m scripts.vee_rag score
python -B -m scripts.vee_rag serve --port 8787
```

Mở [demo cục bộ](http://127.0.0.1:8787/). Mỗi máy chủ cho tối đa 20 lượt VERIFY trong 4 giờ. Chỉ nhận mã câu trong danh sách. Để thử rút nguồn khi đang mở máy chủ, tạo tệp rỗng đúng mã thẻ trong `artifacts/vee-gemini/withdrawn/`. Không tự gỡ lệnh rút. Đổi nhãn chạy để tránh ghi đè. Kết quả cục bộ ở `artifacts/vee-gemini/runs/<label>/summary.json` kèm dấu kiểm nội dung, cấu hình, prompt, thứ hạng và thời gian. `score` dùng vector đã lưu và không cần khóa. Mỗi lần tạo lại vector hoặc sinh có thể cho kết quả khác. [18 kiểm thử thuần cục bộ](../scripts/vee_rag_test.py) chạy bằng `python -m unittest scripts.vee_rag_test` và không tính vào bảng AI.

Thử nghiệm tách khỏi phiên người dùng thật. Không dùng P1 để chọn lời, không thay mô hình phân tích, không kích hoạt nhà cung cấp cho tài khoản sản phẩm. Bảng công khai không chứa vector, khóa, ID hồ sơ hay đầu ra thô.
