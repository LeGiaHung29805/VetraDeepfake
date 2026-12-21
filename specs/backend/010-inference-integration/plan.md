# Kế hoạch 010 · Từ gói đã kiểm đến kết quả P1

[Đặc tả](spec.md) · [Căn cứ](research.md) · [Dữ liệu](data-model.md) · [Hợp đồng](contracts/inference.md) · [Nghiệm thu](quickstart.md) · [Task](tasks.md)

## Summary

Tích hợp trong môi trường nghiên cứu cô lập, dùng video ngoài train được phép. Tách việc chứng minh dịch vụ tái lập phép đo khỏi cho phép người dùng gửi tệp riêng.

## Technical Context

Dùng nền Python, PostgreSQL m12→m13 cho US1 và m14 cho snapshot/worker US3, FastAPI và worker của001. [Tích hợp US1](integration.md), [US2](us2.md) và [US3](us3.md) ghi rõ kiểm dựng và phần thật còn chặn. Khóa phiên bản môi trường suy luận riêng, gồm decoder và thư viện mô hình. Một worker trên thiết bị đích ban đầu. Cấu hình rõ CPU hoặc GPU, kiểu số, thời hạn job, hạn lease, nhịp gia hạn, số lần thử, RAM, VRAM và dung lượng tạm trước chạy. Không tự đổi thiết bị hay giảm FPS khi hết bộ nhớ. US3 hiện chỉ có executor CPU Windows cho TEST_ONLY; GPU/nền tảng khác và gói thật chưa mở.

## Constitution Check

Trước tích hợp kiểm quyền nguồn, không đưa clip, trọng số hoặc cache vào Git. Sau thiết kế kiểm IN01–IN07 về tái lập, P1 bất biến, quyền, hợp đồng và bằng chứng riêng từng bước. Chỉ thay đổi giao diện qua hợp đồng và ca tương thích. US1/US2 có IN01–05 dựng; US3 bổ sung kiểm worker/IN06, bộ đối chiếu/008 cho IN07 bằng số dựng. Native loader/transform, clip tham chiếu và nghiệm thu thật vẫn chờ; không thay phần thật bằng thành công của mẫu.

## Project Structure

1. **US1 · Gói.** Nhận [training/003 T010](../../training/003-single-channel-training/tasks.md) và [training/004 T007–T009](../../training/004-fusion-evaluation/tasks.md). Đối chiếu selection.json, fusion_report.json, paired_test.json, quyết định và giới hạn trong reports/fusion-evaluation.md với bản duyệt ngoài gói. Xác minh hash trước nạp. Dùng hai bản cuối và Fusion đã chọn. Giữ điểm OOF trong training. Kiểm nạp lại trên clip tham chiếu trước khi ready. Cặp cũ, schema lạ hoặc môi trường sai phải bị chặn khi không khớp gói duyệt.
2. **US2 · Tính điểm.** Trong backend/app/inference/ dùng lại quy trình đã khóa. Kiểm FPS, PTS, lấy mẫu mặt, cắt và chuẩn hóa hình, tần số âm, cửa sổ và biến đổi âm theo từng nhánh. Kiểm thứ tự lớp, dấu logit, gộp đoạn và q_v, q_a trước nhiệt độ. Chỉ chạy Fusion trên B3. Ánh xạ theo hợp đồng, kiểm giá trị hữu hạn. Tách dữ liệu minh họa khỏi mọi phép đo.
3. **US3 · Vận hành.** 001 ghim ở thời điểm nhận. Worker kiểm lại gói và phạm vi ở claim và commit. Không giữ khóa DB trong khi suy luận. Gia hạn lease trước khi hết hạn. Lỗi tạm thử lại trong hạn và số lần đã cấu hình. Lỗi gói, sai dữ liệu hoặc hết ngân sách dừng ngay. Dưới khóa hồ sơ kiểm generation, hạn, xóa và hash, ghi predictions, P1, tham chiếu 005, trạng thái và outbox một lần. Dọn tệp tạm khi lỗi, hủy hoặc mất lease. Dọn cả tệp mồ côi sau crash.
4. **Bàn giao.** Kiểm đường phân tích nội bộ với 001 T003. 008 đo tải riêng. Phát hành hoặc quay lui cho người dùng thuộc operations/001. Chưa có gói hoặc chưa đạt điều kiện thì chỉ tiếp tục kiểm bằng mẫu.

## Complexity Tracking

Giữ một bộ chuyển đổi nội bộ và hàng việc PostgreSQL. Chưa cần thêm dịch vụ, API công khai hoặc huấn luyện trong worker.
