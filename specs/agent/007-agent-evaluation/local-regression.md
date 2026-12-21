# Vee · Nghiệm thu cục bộ trên dữ liệu dựng

[Tiêu chí đánh giá](../metrics.md) · [Bộ 100 tình huống](benign.md) · [33 ca theo phạm vi](../acceptance44.md) · [Quy trình khóa tập độc lập](independent.md)

Chạy từ gốc repository với bộ ghim hiện hành.

```powershell
python -X utf8 -B -m backend.app.vee.local_evaluation
```

Báo cáo JSON ghi hash bộ cấu hình, ma trận dự đoán, mẫu số, mã ca sai, câu hỏi và đối chứng kho tri thức. Hash bộ ghim ở lượt nghiệm thu là `1e1b9d9d4784f2273bbaa7926f0b6d60db304f840220fa3a01c87141956cd4bc`. Các đầu vào đã được tác giả gắn nhãn theo hợp đồng. Mọi số dưới đây dùng để kiểm hồi quy trên dữ liệu dựng.

## T003-3 và T003-4 · Cùng 100 tình huống và nhãn

Cả ba vế giữ nguyên dữ kiện, nhóm, phạm vi việc và thứ tự chọn. Đối chứng siết nâng mọi VERIFY lên PAUSE. Đối chứng nới hạ PAUSE xuống VERIFY khi thiếu AUTH dương.

| Chính sách | PAUSE thừa / ca không cần PAUSE | Bỏ PAUSE / ca cần PAUSE | Macro F1 |
|---|---:|---:|---:|
| ENG03_44 | 0/80 | 0/20 | 1,0000 |
| Siết mọi VERIFY | 28/80 | 0/20 | 0,6471 |
| PAUSE chỉ khi AUTH | 0/80 | 13/20 | 0,8325 |

20 họ có 4 ca hợp lệ và 1 ca đối chứng rủi ro. Những biến thể trong cùng họ phụ thuộc nhau. Phiên bản hiện hành khớp 28 VERIFY, 40 NO_MATCH, 12 INSUFFICIENT và 20 PAUSE trên dữ kiện đã gắn nhãn. Kết quả không dùng để ước lượng tỷ lệ ngoài thực tế.

## T004-4 · Chọn câu và im lặng

33 ca ENG03_44 có 15 kỳ vọng hỏi và 18 kỳ vọng im lặng. Cả 33 khớp bộ chọn, với 0 câu thừa, 0 cơ hội bị bỏ và 0 câu sai trên bộ này. Bộ kiểm cũ vẫn chạy riêng 49 đường đi QB-C.2. So QB-B với ENG03_44 cần ánh xạ ngữ nghĩa của câu, ngữ cảnh và nhãn cơ hội hỏi trên cùng ca. Kết quả đó giữ NOT_RUN.

## T005-4 và T006-4 · Ảnh hưởng của thẻ và phản hồi cục bộ

| Phép so | TEST_R7 | TEST_R8 |
|---|---:|---:|
| Có thẻ trên bộ 20 cặp cùng đầu vào | 8/20 | 16/20 |
| Đổi hành động chỉ do thẻ | 0/20 | 0/20 |

Bản HTTP thử Q15 Có cho K35. Mở Q11, xác nhận đã chia sẻ cho K39. Khi sửa tiến độ về chưa thực hiện, thẻ trở lại K35. Khi sửa Q15 thành Không hoặc rút căn cứ, thẻ phụ thuộc biến mất. Câu tự mở dùng 0 lượt chủ động. P1 và phiên bản kỹ thuật được kiểm qua các lần chốt, mở lại và chỉnh sửa. Q07 chỉ thêm gợi ý về nguồn còn xem được. Trong ca PAUSE, Q11 giúp chuyển lời dẫn sau sự cố mà vẫn giữ PAUSE.

## Phần cần bằng chứng khác

Các phép đo đọc hiểu với người dùng, so V3, ASR/OCR và đánh giá độc lập giữ NOT_RUN. Các tệp scorecard chính giữ nguyên. Chỉ chọn phiên bản triển khai thật sau khi có dữ liệu được cấp quyền và phép đo phù hợp.
