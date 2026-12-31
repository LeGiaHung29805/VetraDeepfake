# Agent 007 · Eval V2 đợt 1 trên localhost

Ngày 31/12/2026. Nền [302d602](https://github.com/LeGiaHung29805/VetraDeepfake/commit/302d602d9b9129fb65c9c538563d779d506d6758) đã ghép 114 commit. [CI trước tích hợp](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52810940195) đạt G1 và 52 G2, 2.541 G3, 11 G4. [CI develop](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52814188639) đạt. Hai lần này chỉ kiểm nền.

**DEV_ONLY, 0 lượt gọi AI mới.** Dùng PostgreSQL 15 tạm, HTTPS loopback, Python 3.12, dữ liệu công khai và worker fixture. Không dùng khóa, không phát lại, không thay hành vi phục vụ. [Phạm vi](../specs/agent/007-agent-evaluation/tasks.md#eval-v2) · [Bộ chấm](../scripts/vee_context/eval_v2/) · [Phản ví dụ](../scripts/vee_context/test_eval_v2.py).

## Kết quả và giới hạn

| Gói | Phép kiểm | Kết quả |
|---|---|---|
| VT01 | Giao thức `vee-eval/2`, cách ly cụm liên thông, kiểm quyền, hai phiếu và phân xử | 12 cụm dựng, đồng thuận hành động trước phân xử 11/12, κ 0,88. Cỡ mẫu thật để trống đến khi có pilot, người giữ tập và hai người chấm độc lập. |
| VT02 | Ghép theo run, phương pháp, hồ sơ, việc, lượt, mốc, bản kho và revision. Giữ dòng thiếu trong mẫu số. | Bộ kiểm tách đề xuất, giao, ý và lỗi đầu. 12 dòng đối chứng do bộ kiểm dựng. Đối chiếu 54 dòng thật đã lưu ở dưới. |
| VT03 | CT01–12, hai nhánh mỗi cặp | 24/24 kiểm thử qua. 22 nhánh HTTPS, 289 yêu cầu, CT10 chỉ ở hợp đồng. 22 câu nối tiếp giữ chế độ đọc. 8 nhánh có bước dừng. |
| VT04 | KB1–6 có điều kiện thuận và nghịch, nguồn hết quyền, mất phủ định, đổi bản | 6/6 cặp điều kiện. 6/6 trường hợp từ không thẻ ở R7 sang K35 ở R8. K04, K05 vắng mặt. Cả sáu thẻ kiểm điều kiện đều không được cấp quyền gửi ra ngoài. Chưa xác nhận nguồn độc lập hay xuất bản thẻ. |
| VT07 | Rule 003 trên cùng 33 ca với KB tắt, R7 và R8 | Khớp hành động, việc, Rule, mốc PAUSE và câu hỏi ở cả ba cấu hình. Mỗi bản có 4 NO_MATCH, 6 INSUFFICIENT, 16 VERIFY, 7 PAUSE, đúng mốc 7/7, báo nhầm 0/26. Có 15 cơ hội hỏi và 18 im lặng. Ma trận đầy đủ trong JSON. R8 dùng nhãn hồi cứu. |
| VT09 | Kiểm bản kê, SHA, lọc đầu ra, lỗi dịch vụ và thiếu pha | Thêm 42 ca G3, giữ nguyên 94 tệp cũ và toàn bộ 2.604 định danh đã khóa. 10 kiểm CI và 1.465 kiểm trong `scripts/vee_context` qua, 42 ca nằm trong 1.465. Cần rà độc lập diff bộ chấm và bản kê. |

### So sánh bộ nhớ

| Phương pháp | Ý định và đề xuất, lượt | Cặp đúng về đề xuất | Ảnh nhìn thấy đủ giá trị sau lệnh | Nhắc việc cũ sau chuyển việc, lượt | Cặp nhắc việc cũ |
|---|---:|---:|---:|---:|---:|
| M0 | 48/48 | 12/12 | 7/24 | 2/4 | 0/2 |
| M1 | 48/48 | 12/12 | 24/24 | 2/4 | 0/2 |
| M2 | 48/48 | 12/12 | 24/24 | 4/4 | 2/2 |

Cùng bộ hiểu tiếng Việt và tập đích được phép, thay cửa sổ giá trị qua `blind`. M0 ẩn giá trị, M1 giữ giá trị gần nhất, M2 giữ các giá trị đang hiệu lực. Mỗi phương pháp có 23/24 nhánh không cần chọn tay, CT01-a cần người dùng làm rõ. Câu hỏi nối tiếp dùng nguyên văn chung. Cột ảnh chỉ đo thông tin còn thấy được, không cho điểm trí nhớ dựa vào câu trả lời trôi chảy. Hai cặp chẩn đoán bổ sung giữ việc PAY gần nhất và thay tiến độ SCREEN trước đó. M0 và M1 đề nghị sửa ngay cả khi giá trị đã đúng. Đây là mẫu được thêm sau khi xem hành vi, chưa suy rộng.

Điểm đề xuất khác điểm toàn hội thoại. Chỉ hệ thống hiện hành chạy qua API. CT01 xác nhận K39 mất sau sửa hoặc rút, K35 còn, kiểm riêng tiến độ đã sửa và tiến độ trống. CT05, CT07, CT11 kiểm căn cứ còn hiệu lực. Chưa có so mù đầu cuối giữa ba cấu hình.

### Mốc FA–FC

Tính lại [CSV gốc](vee-001-l11-timeline.csv) sau khi kiểm SHA-256 trên LF. V8 có 26 TP, 1 FP, 1 FN, 26 TN. Precision và Recall từ chối cùng 96,30%. P95 từ upload đến chốt là 1.916,546 ms, hạng 52/54. Đề xuất đúng mã 36/54, giao khớp 52/54. **RG08 trượt** do FA03 giao nguồn khi phải từ chối. Riêng DONE đạt 16/18, hai tỷ lệ cùng 8/9. PREPARING khớp 18/18 nhưng P95 3.991,469 ms. NOT_STARTED khớp 18/18, P95 2.031,744 ms. Không suy độ đúng ngữ nghĩa từ mã. V9 trên lô mới chưa đo.

### Đối chiếu OR-A01–28

| Mã | Tầng kiểm và phần còn thiếu |
|---|---|
| A01–06 | Phiên, PAUSE sớm, phạm vi, câu hỏi, sửa dữ kiện và điều kiện kho. Kiểm cùng dữ kiện khi bật/tắt KB ở tầng Rule. |
| A07–10, A12 | Hồi quy API về EXPLAIN, quyền, phiên cũ, bản ghim và replay trong bộ D10. |
| A11 | Chưa đo hiệu năng ghép cặp mới. |
| A13–22 | Các bộ `test_vee_auto_miss`, `test_vee_early_pause`, `test_vee_revision_guards` và `test_vee_auto_stability` kiểm cổng, hai tab, thu hồi, P1 về muộn và dự phòng. |
| A23 | 24/24 ca ở tầng đăng ký, 233 HTTPS, 21 phiên chốt có trace, 5 PAUSE. E2/E4 kiểm Rule. C4 có mở phiên, chỉ kiểm Q16 ở hợp đồng. C4 toàn phiên vẫn BLOCKED. F4 phải loại lời sai. |
| A24–25, A27 | Kiểm FLEX, quyền và tranh chấp bằng fixture. Không dùng làm bằng chứng chất lượng AI. |
| A26 | Hồi quy Risk Shadow. Chưa đo lại P95 Shadow với tải thực. |
| A28 | Chưa có đánh giá ưu thích độc lập giữa V2, pilot và FLEX. |

Các mục hồi quy dùng CI nền nêu trên. Không cộng 24 ca OR với 24 nhánh CT thành 48 hồ sơ độc lập. Một lượt D10 toàn bộ trên máy ở nền 302d602 trượt SCREEN_GAP, 2.603/2.604 qua. Kiểm lại nhóm màn hình, phiên bản và PAUSE đạt 20/20. Log tối giản không đủ để quy nguyên nhân. Giữ cả hai kết quả.

## Kiểm lại

Từ gốc repo với môi trường dev theo `backend/uv.lock`. Ba lệnh đầu không cần DB. Hai lượt HTTPS yêu cầu PostgreSQL test tách biệt theo D10 và đường dẫn bằng chứng mới chưa tồn tại. Chỉ tổng hợp sau khi mỗi lệnh pytest trả 0.

```powershell
python -B -m pytest -q scripts/vee_context
python -B -m unittest scripts.ci_test
python -B -m scripts.vee_context.eval_v2
$env:VETRA_OR24_EVIDENCE = "artifacts/ct-new"
python -B -m scripts.vee_or24_loopback --context
$env:VETRA_OR24_EVIDENCE = "artifacts/or-new"
python -B -m scripts.vee_or24_loopback
python -B -m scripts.vee_context.eval_v2 --ct artifacts/ct-new --or24 artifacts/or-new
```

D10 chạy bộ kiểm mới trong G3 và ghi `revalidate` theo diff. Thay bộ chấm làm mất hiệu lực điểm so sánh cũ cho ứng viên mới. Thay KB hoặc quyền cần kiểm lại nguồn, truy hồi và an toàn. Thay model hoặc prompt cần đo lại hiểu, căn cứ, độ trễ và an toàn. Không tự phát lượt LIVE. Giữ nguyên báo cáo lịch sử và khóa riêng đợt đo mới.
