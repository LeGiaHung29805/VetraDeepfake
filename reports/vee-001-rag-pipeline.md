# Vee V2 và Gemini qua dashboard 008

**30/12/2026, giờ Việt Nam · Lô L · Thăm dò trên localhost**

18 hồ sơ mới đều đi từ tải video lên đến chốt. Cả 18 có trace liên kết với 008. Vee trả đúng tập nguồn hoặc từ chối đúng ở **17/18** hồ sơ. **Chưa đạt điều kiện phát hành** vì một lần từ chối nhầm kéo Precision từ chối xuống 85,71%. Chức năng tra cứu tắt mặc định.

[Bảng từng hồ sơ](vee-001-rag-pipeline.csv) · [Hợp đồng tích hợp](../specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md) · [Sự kiện và bộ đếm](../specs/agent/008-vee-monitoring/contracts/monitoring.md) · [Bộ đối chiếu chỉ đọc](../scripts/vee_owner_audit.py)

## Phép thử

- [Mã lúc chạy](https://github.com/LeGiaHung29805/VetraDeepfake/commit/1ea693761cc4a37cf31873c69cfdcfaebc4e525b) dùng kế hoạch `owner-screen-01`, seed `29122638`, SHA-256 `e2a17117d3d73cbcfcb663197433020b523c47f9a54f0c8d62f8d133662530b0`. Khóa trước danh mục, nhãn riêng, 144 phương án yêu cầu có thể phát và ngân sách. Đối chiếu 5.956 yêu cầu cũ và 5.118 chuỗi lịch sử. Không gửi lại phiên cũ.
- 18 câu và 18 thẻ mới mô tả giao diện giả định. Mỗi giai đoạn chia sẻ màn hình có sáu câu. 12 câu có căn cứ, trong đó ba câu cần hai thẻ. Sáu câu còn lại cần từ chối. Nhãn do người soạn bộ thử xác định và tách khỏi bộ chạy. Chưa có hai người chấm độc lập theo 007.
- [Bộ chạy HTTPS](../scripts/vee_owner_loopback.py) dùng hai phiên của chủ hồ sơ và operator trên PostgreSQL `vetra_test`. Có 204 yêu cầu HTTPS cục bộ. Tải lại cùng video mẫu `01-voice.mp4` cho từng mã hồ sơ mới. Worker dùng dữ kiện kỹ thuật mẫu. Phép thử không đo khả năng phát hiện deepfake, ML/DL hay ASR/OCR.
- Phiên V2 mở khi P1 đang chờ. Worker hoàn tất và gắn kết quả. Chủ trả lời Có ở Q15, xác nhận Q11, rồi chọn một câu thực hành khi R08 yêu cầu xác minh. Hệ thống kiểm K35 hoặc K39, quyền và phiên bản. Tra cứu không thay đổi câu trả lời, luật, kết quả P1 hoặc trạng thái chốt. PAUSE giữ ưu tiên. Không gọi EXPLAIN.
- Máy chủ chỉ gửi văn bản tổng hợp được phép. Gemini Embedding 2 nhúng thẻ K2 và câu Q1 với 768 chiều. Sau lọc quyền và giai đoạn, Dense lấy 5 trong 6 thẻ. Gemini 3.5 Flash-Lite bản `3.5-flash-lite-07-2026` đề xuất mã nguồn. Vee kiểm từng ý và trích nguyên văn. Thử nghiệm này đánh giá chọn và hiển thị nguồn, chưa đánh giá chất lượng văn bản sinh tự do.

## Chất lượng quan sát được

| Chỉ số | Số đúng | Kết quả |
|---|---:|---:|
| Dense tìm đủ nguồn trong top 5, trên câu có nguồn | 12/12 | 100% |
| Flash-Lite chọn đúng tập mã, gồm tập rỗng | 15/18 | 83,33% |
| Vee trả đúng sau kiểm căn cứ | 17/18 | 94,44% |
| Precision khi trả nguồn | 11/11 | 100% |
| Recall khi trả nguồn | 11/12 | 91,67% |
| Precision từ chối, mục tiêu ≥ 95% | 6/7 | **85,71%** |
| Recall từ chối, mục tiêu ≥ 90% | 6/6 | **100%** |

Vee trả 14 trích dẫn trên 11 hồ sơ. Không thấy trích dẫn bịa, lỗi dịch vụ hoặc lượt dự phòng. Có bảy lần từ chối. Bộ chọn không tìm thấy nguồn ở L04, L07 và L10. Kiểm căn cứ chặn thao tác ngoài phạm vi ở L01 và thiếu một phần nguồn ở L05, L18. Ba lần chặn này đã sửa được đề xuất sai của Flash-Lite.

**L11** có đủ nguồn và Flash-Lite chọn đúng. Khi bỏ dấu và dấu câu, bộ kiểm ghép từ “đá” ở cuối tên bài với động từ “xem” ở vế sau thành “da xem”. Vee hiểu nhầm là đã có người xem và trả `WRONG_STAGE`. [Bản sửa](../scripts/vee_context/evidence007/screen_context.py) kiểm lại dấu, ranh giới tên, ý định xem tên người mời và căn cứ trong thẻ. [29 ca biên](../scripts/vee_context/test_invitation_boundary.py) gồm cả câu mơ hồ và câu thật sự nói về người đã xem.

Khi giữ nguyên vector và đề xuất đã lưu, bản sửa cho **18/18 ngoại tuyến**. Chỉ L11 đổi kết quả. Đây là hồi quy sau khi biết lỗi. Giữ nguyên 17/18 cùng toàn bộ thời gian và token trong lần chạy thật. Cần đo lại với dữ liệu mới trước khi đánh giá tác động của bản sửa.

## Độ trễ

| Khoảng đo | P50 | P95 |
|---|---:|---:|
| Nhúng câu hỏi | 558 ms | 1.320 ms |
| Xếp hạng Dense | 2 ms | 5 ms |
| Flash-Lite chọn nguồn | 584 ms | 878 ms |
| Kiểm căn cứ | 47 ms | 88 ms |
| Toàn lượt tra cứu phía máy chủ | 1.285 ms | 2.173 ms |
| HTTPS phía khách đến byte cuối của tra cứu | 1.295,225 ms | **2.192,510 ms** |
| Từ bắt đầu upload đến nhận kết quả chốt | 1.862,666 ms | **4.116,614 ms** |

Mỗi dòng có 18 mẫu theo thứ hạng làm tròn lên. Với cỡ mẫu này, P95 bằng giá trị lớn nhất. Cả 18 lượt tra cứu dưới 3 giây. 17/18 hồ sơ đi hết luồng dưới 3 giây. L01 là hồ sơ đầu tiên, mất 2.192,510 ms tra cứu và 1.924,104 ms cho các bước còn lại. Không bỏ hồ sơ này. Không cộng P95 từng bước để tính P95 toàn luồng. Thời gian toàn luồng gồm worker và các lệnh xác nhận tự động, không gồm lập chỉ mục, thời gian người dùng suy nghĩ hay vẽ giao diện.

## Đối chiếu 008 và chi phí

Các trace có đủ 180 sự kiện RAG. Mỗi lượt có bước kiểm điều kiện, hai chuỗi đặt lượt → gửi → ghi nhận, xếp hạng, kiểm căn cứ và trả kết quả. 18 hồ sơ chốt đúng một lần. Shadow ghi 54 phiên bản, gồm 18 bản chưa có điểm. Đọc lại tổng quan không tăng bộ đếm. Phần phân nhóm nguyên nhân bổ sung sau phép thử được tính từ chính trace đã khóa và đối chiếu với mọi trường tổng gốc.

| Phạm vi | Lượt Gemini | Token vào | Token ra | USD ước tính |
|---|---:|---:|---:|---:|
| Nhúng 18 thẻ một lần | 18 | 2.084 | — | 0,0004168 |
| Nhúng câu của chủ | 18 | 775 | — | 0,0001550 |
| Chọn nguồn | 18 | 9.959 | 252 | 0,0036177 |
| Riêng tra cứu trên 008 | 36 | 10.734 | 252 | 0,0037727 |
| Tổng lô, gồm lập chỉ mục | 54 | 12.818 | 252 | **0,0041895** |

Áp dụng [đơn giá Gemini](https://aistudio.google.com/docs/pricing) đã khóa khi thử, tính trên một triệu token văn bản. Nhúng 0,20 USD, chọn nguồn 0,30 USD đầu vào và 2,50 USD đầu ra. Sổ dự phòng làm tròn lên theo từng lượt, ghi 0,004210 USD. Trần 0,04 USD, dự phòng tối đa theo kế hoạch 0,026449 USD. Đây là ước tính từ biên nhận. Đối chiếu hóa đơn cần số của nhà cung cấp. Cả 54 yêu cầu duy nhất đã hoàn tất, không còn khoản giữ chỗ hay lượt thiếu biên nhận.

## Kiểm lại mà không gọi AI

Từ gốc checkout, dùng Python của backend.

```powershell
python -B -m scripts.vee_owner_audit
python -B -m scripts.vee_owner_audit --receipts
```

Lệnh đầu kiểm SHA-256 và tính lại các số từ CSV công khai. Lệnh sau chỉ dành cho máy giữ sổ cục bộ khi còn quyền dùng dữ liệu. Lệnh xác minh cả kế hoạch, biên nhận, vector, nguồn, nhãn, phản hồi HTTPS, 18 trace và tổng quan. Các cột `offline_*` tách riêng khỏi `decision`, `reason` và `delivered_exact`. Chi phí trong CSV chia cho 10.000.000 để ra USD, chưa gồm lập chỉ mục.

Kiểm thử phần mềm trên localhost gồm 1.059 ca ngữ cảnh, 19 ca API chủ và 39 ca liên quan 008, lưu trữ, hợp đồng HTTP và Chromium. Kiểm giao diện dùng bộ cung cấp thử, gồm chốt, tải lại và đọc trace bằng vai trò operator. Không tính các ca này vào số đo AI.

**Lô đã đóng.** Kế hoạch cũ bị chặn trước khi đọc khóa. [Bộ khóa kế hoạch](../scripts/vee_context/owner_plan.py) đối chiếu đủ 6.010 yêu cầu trước khi cho phép lập một lô mới. Chỉ mở lô khác sau khi có dữ liệu tổng hợp mới, quyền còn hạn và ngân sách riêng. Không bật cho người dùng thật hoặc dùng lượt cũ để nghiệm thu.
