# Vee · Ba lượt thử Gemini trên tiếng Việt

**Kết luận ngày 27/12/2026** · Dense tìm được đủ nguồn trong ba vị trí đầu trên tập phát triển. Chưa có bằng chứng rằng thêm Gemini giúp người xem chọn đúng bước tiếp theo. Lượt gần nhất có ít lỗi dịch vụ hơn, nhưng chỉ **5/16** câu vừa qua kiểm nguồn vừa về trước 3 giây, so với **13/16** ở lượt trực tiếp trước. Giữ Vee V2 cục bộ cho hồ sơ người dùng.

[Bảng 132 dòng](vee-gemini.csv) · [Dữ liệu và cách chấm](../scripts/vee_rag_eval.py) · [Demo](../scripts/vee_rag.py) · [Đặc tả và việc còn thiếu](../specs/agent/007-agent-evaluation/spec.md#vee-và-gemini)

## Có cải thiện ở khâu tìm nguồn không?

Bộ `edu-vi-v1` gồm 18 bài tập giáo dục viết riêng và 44 câu tiếng Việt. Trong 38 câu có đáp án, 36 câu cần một nguồn, 2 câu cần hai nguồn. Sáu câu ngoài phạm vi được chấm riêng. Trợ lý soạn câu và nhãn trước khi chạy. Cả ba lượt dùng cùng chỉ mục, đây là **một bộ đo phát triển**.

| Cách xếp hạng | Hit@1 | Hit@3 | Recall@3 | MRR | nDCG@3 | Có ứng viên trên 6 câu âm | P95 cục bộ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Vee có dữ kiện cấu trúc | 38/38 | 38/38 | 100% | 1,000 | 1,000 | 0/6 | 0,010 ms |
| BM25 | 22/38 | 30/38 | 78,95% | 0,708 | 0,707 | 6/6 | 0,088 ms |
| Gemini Dense | 33/38 | 38/38 | 100% | 0,930 | 0,948 | 6/6 | 1,080 ms |
| Hybrid RRF | 28/38 | 35/38 | 92,11% | 0,841 | 0,848 | 6/6 | 1,186 ms |

- **So trên cùng câu hỏi văn bản**, Dense đứng đầu đúng thêm 13 câu so với BM25 và mất 2 câu, chênh ròng 11/38 hay 28,95 điểm phần trăm. So với RRF, Dense được thêm 6 và mất 1. Với 5 câu Dense xếp sai ở vị trí đầu, 4 câu đúng ở vị trí hai, 1 câu đúng ở vị trí ba. Hai trường hợp cần hai nguồn đều tìm đủ trong top 3 và đều dừng trước bước sinh.
- **Vee có lợi thế đầu vào.** Rule 003 và bộ chọn nhận dữ kiện đã gắn sẵn. Ba cách còn lại chỉ nhận câu hỏi dạng chữ. Trên cả 44 câu, danh sách `eligible` do bộ chọn tạo trùng hoàn toàn với nhãn `relevant` soạn riêng. Nhãn bị loại trước khi trả lời. Cả 16 câu VERIFY chỉ còn **một** nguồn hợp lệ mỗi câu. Lấy thẳng mã nguồn đó tại máy đã khớp 16/16. Sau khi giao với top 3, BM25 giữ 13, Dense 16 và RRF 15. Đây là độ phủ nguồn, chưa đo ích lợi của câu trả lời.
- **Sáu câu âm** đều được Rule xếp INSUFFICIENT. Ba bộ tìm bằng chữ chưa có ngưỡng từ chối. Chúng vẫn đưa ra ứng viên cho cả sáu câu. Demo không gửi các câu này tới LLM. Chưa thử trường hợp Rule cho VERIFY mà nguồn không trả lời được.

Hit@k đếm câu có ít nhất một nguồn đúng trong k kết quả. Recall@k lấy trung bình tỷ lệ nguồn đúng tìm được theo câu. MRR dùng nghịch đảo hạng đúng đầu tiên trên toàn danh sách, nDCG@3 dùng nhãn nhị phân. P95 xếp hạng tính trên 44 câu của edu02 đã có vector, loại thời gian chuẩn bị dữ kiện, lập chỉ mục, chạy Rule và gọi mạng. BM25 dùng k1 = 1,2 và b = 0,75. Dense dùng cosine trên `gemini-embedding-2` 768 chiều, với [tiền tố riêng cho tài liệu và câu hỏi](../scripts/vee_rag_index.py). RRF cộng 1/(60 + hạng) trên 10 vị trí đầu mỗi nhánh.

## Gemini trả được gì?

Cả ba lượt dùng `gemini-3.5-flash-lite` và cùng chỉ dẫn. Mỗi lượt có 6 PAUSE, 20 INSUFFICIENT và 2 NO_MATCH không gọi sinh. 16 VERIFY còn lại cùng đi qua Dense top 3, bộ chọn và kiểm quyền. [Bộ kiểm](../backend/app/vee/rag_pilot.py) chỉ nhận một hoặc hai câu nguyên văn, đủ câu, không trùng và thuộc đúng đoạn đã gửi. Lỗi ở bất kỳ câu nào đều giữ hướng dẫn Rule. Không thử lại.

| Lượt | Câu qua kiểm và đúng nguồn theo nhãn | HTTP 503 | UNSUPPORTED | Có số token LLM | Token vào / ra của LLM | USD LLM ước tính |
|---|---:|---:|---:|---:|---:|---:|
| edu01 · vector theo lô | 10/16 | 5 | 1 | 11/16 | 2.009 / 489 | 0,0018252 |
| edu02 · vector trực tiếp | 13/16 | 3 | 0 | 13/16 | 2.389 / 587 | 0,0021842 |
| edu03 · vector trực tiếp | 13/16 | 1 | 2 | 15/16 | 2.741 / 723 | 0,0026298 |

**36/48 lượt sinh** qua kiểm, tương ứng 75%. Đối chiếu lại toàn bộ câu được nhận với nội dung nguồn và nhãn, 28 lượt trích một câu và 8 lượt trích hai câu. Chỉ **9/16 câu hỏi** qua kiểm cả ba lần. Số 36/36 đúng nguồn trong phần được nhận chưa nói được câu trích có trả lời đủ, dễ hiểu và đúng hoàn cảnh hay không. Không suy ra tỷ lệ bịa đặt bằng 0.

**Hai câu về K07** (`q_080eb88cadf5`, `q_1f8f9c9541e0`) đều hỏi trước khi cài phần mềm. Cả 6 lần xếp hạng đều đưa K07 vào top 3. Kết quả là 3 lần HTTP 503 và 3 lần UNSUPPORTED, chưa có lần nào qua kiểm. Mã này bao gồm sai kiểu, câu không khớp nguyên văn hoặc câu trùng. Không lưu phản hồi bị loại nên chưa kết luận lỗi cụ thể. Giữa edu02 và edu03, 12 câu vẫn qua kiểm, 2 câu K07 chuyển từ 503 sang bị loại, 1 câu K35 phục hồi và 1 câu K10 chuyển sang 503.

## Thời gian và chi phí

P50 và P95 dưới đây tính bằng mili giây trên toàn bộ 16 lượt VERIFY mỗi lần, kể cả khi lỗi. P50 là trung vị, P95 dùng hạng làm tròn lên nên là quan sát chậm nhất với n = 16. Cột cuối chỉ đếm lượt qua kiểm có thời gian phía máy chủ **dưới** 3.000 ms.

| Lượt | P50 / P95 embedding truy vấn | P50 / P95 LLM | P50 / P95 đầu cuối máy chủ | Qua kiểm trước 3 giây |
|---|---:|---:|---:|---:|
| edu01 | Tính theo lô | 1.040,11 / 3.248,19 | Chưa đo | Chưa đo |
| edu02 | 759,15 / 818,26 | 997,67 / 2.108,13 | 1.767,63 / 2.883,17 | 13/16 |
| edu03 | 576,43 / 702,30 | 3.944,04 / 4.495,51 | 4.524,26 / 5.053,88 | 5/16 |

P95 đầu cuối tăng **2.170,71 ms (+75,29%)**. Trong 12 cặp cùng qua kiểm, embedding nhanh hơn ở cả 12, phần gọi sinh chậm hơn ở 11 và đầu cuối chậm hơn ở 9. Trung vị chênh lệch ghép cặp của phần gọi sinh tăng 2.923 ms. Phần tăng tập trung ở bước gọi LLM, chưa tách được mạng và thời gian xử lý phía dịch vụ. Chưa đủ căn cứ quy nguyên nhân cho khóa, phiên bản mô hình hoặc giờ chạy.

Đầu cuối tính từ lúc xử lý mã câu đã chọn tới khi trả kết quả tại máy chủ, gồm embedding trực tiếp, xếp hạng, gọi sinh và kiểm. Tất cả 16 lượt edu02 và 6 lượt edu03 về trước 3 giây nếu tính cả fallback. Demo không đo thời gian vẽ giao diện hay mốc giữ và giao của [AUTO_MISS](../specs/agent/001-agent-orchestration/implementation-review.md). Ba giây ở đây là phép đối chiếu, demo vẫn có thể nhận câu sau mốc này.

**Chi phí có số liệu** · Hai lô chung gồm 769 token tài liệu và 1.155 token câu hỏi, tính một lần. Mỗi lượt trực tiếp thêm 433 token embedding, cả khi bước sinh lỗi. Theo [đơn giá ghim trong mã thử](../backend/app/vee/gemini.py) tính bằng USD mỗi triệu token, tổng là (2.790 × 0,20 + 7.139 × 0,30 + 1.799 × 2,50) / 1.000.000 = **0,0071972 USD**. Chưa biết phí LLM của 9 lần HTTP 503. Đây là ước tính, không xác nhận số tiền thực thu. Tính lại từ từng dòng vì số tổng cũ của edu02 gộp một phần token truy vấn vào token đầu vào của LLM.

Phép kiểm trình duyệt riêng ở 360/768/1440 px gồm VERIFY K10 có nguồn, PAUSE R01 và INSUFFICIENT R13. K10 mất 1.877 ms phía máy chủ, 215 token vào kể cả embedding, 81 token ra, ước tính 0,000264 USD. Phép kiểm này nằm ngoài 132 dòng.

## Kiểm lại số liệu

Từ gốc kho với Python 3.12, đối chiếu trực tiếp [CSV](vee-gemini.csv) mà không cần khóa hoặc vector. Mỗi cặp `run,question` là duy nhất. `question` là mã bài tập. Các cột xếp hạng chỉ chứa tối đa ba mã. edu01 xếp hạng ngoại tuyến cho đủ 44 câu. Trong edu02 và edu03, 28 dòng không gọi để trống thứ hạng do đã dừng ở Rule. Ô token hoặc thời gian trống trên lượt gọi biểu thị thiếu số đo.

```python
import csv, math
from collections import Counter

with open("reports/vee-gemini.csv", encoding="utf-8", newline="") as file:
    rows = list(csv.DictReader(file))
assert len(rows) == len({(r["run"], r["question"]) for r in rows}) == 132
positive = [r for r in rows if r["run"] == "edu01" and r["gold"]]
for method in ("baseline", "bm25", "dense", "rrf"):
    for k in (1, 3):
        hits = sum(bool(set(r["gold"].split()) & set(r[method].split()[:k])) for r in positive)
        print(method, k, hits, len(positive))
for name in ("edu01", "edu02", "edu03"):
    calls = [r for r in rows if r["run"] == name and r["generation_requested"] == "1"]
    print(name, Counter(r["reason"] for r in calls))
    times = sorted(float(r["end_to_end_ms"]) for r in calls if r["end_to_end_ms"])
    if times:
        fast = sum(r["status"] == "GROUNDED" and float(r["end_to_end_ms"]) < 3000 for r in calls)
        print("P95", times[math.ceil(0.95 * len(times)) - 1], "grounded <3s", fast)
```

Để tính MRR từ top 3, cộng thêm nghịch đảo các hạng đúng đầu tiên bị cắt khỏi bảng. BM25 có các hạng 5, 5, 5, 6, 6, 8, 9, 12 và RRF có 4, 4, 7. Chia tổng mỗi phương pháp cho 38. Có thể chấm toàn bộ thứ hạng bằng `python -B -m scripts.vee_rag score` khi đã có chỉ mục cục bộ. Lệnh này không cần khóa.

## Chạy lại với dịch vụ thật

Dùng môi trường backend. Máy chủ đọc `GEMINI_API_KEY` từ môi trường tiến trình. Hai biến tùy chọn là `VETRA_GEMINI_EMBEDDING=gemini-embedding-2` và `VETRA_GEMINI_MODEL=gemini-3.5-flash-lite`. Thao tác sau có thể phát sinh phí. Chọn nhãn mới cho từng lượt. `--refresh` tạo lại chỉ mục, chỉ dùng khi cần. Hai lượt `--live` dùng chung chỉ mục và tính lại vector cho từng VERIFY.

```powershell
python -B -m scripts.vee_rag run --label batch-run --refresh
python -B -m scripts.vee_rag run --label live-a --live
python -B -m scripts.vee_rag run --label live-b --live
python -B -m scripts.vee_rag serve --port 8787
```

Mở [demo cục bộ](http://127.0.0.1:8787/). Mỗi tiến trình máy chủ cho tối đa 20 lượt VERIFY trong 4 giờ và chỉ nhận mã câu đã ghim. Thử rút nguồn khi đang mở máy chủ bằng tệp rỗng đúng mã thẻ trong `artifacts/vee-gemini/withdrawn/`. Không tự gỡ lệnh rút. Không gửi hồ sơ, video, TEST_R8, P1, điểm Shadow, nhãn hay lời Rule cho mô hình.

Kết quả cục bộ ở `artifacts/vee-gemini/runs/<label>/summary.json`. Đối chiếu `corpus`, `input_digest`, `prompt`, `index` và `complete` trước khi ghép các lượt. Ba lượt trên có cùng dấu kiểm, lần lượt bắt đầu lúc 05:29, 05:31 và 09:45 ngày 27/12/2026 theo giờ Việt Nam. Gọi lại có thể cho kết quả khác. Giữ khóa, vector và đầu ra thô ngoài Git. [Kiểm thử phần mềm](../scripts/vee_rag_test.py) chạy bằng `python -B -m unittest scripts.vee_rag_test`, không cộng vào số đo AI.
