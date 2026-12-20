# Kế hoạch module 007 · Đánh giá độc lập và cải tiến

20/12/2026 · `feature/agent-single-vee` · Dự thảo trước triển khai

[Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Công việc](tasks.md) · [Đo lường](../metrics.md#m007)

## Summary

Nhóm nghiên cứu cần biết thay đổi nào giúp người xem chọn đúng hành động, khi nào hệ thống can thiệp quá mức và kết quả còn bất định ở nhóm nào. Đầu ra cần duyệt là kịch bản phát triển và mẫu báo cáo. Dùng ca đối chứng ngắn để định vị lỗi, sau đó đánh giá giữ kín. Cùng một mẫu vừa soạn luật vừa chấm điểm sẽ đánh giá quá cao khả năng khái quát.

## Technical Context

- Phạm vi đầu tiên là hồ sơ dựng tiếng Việt. Ca công khai chỉ để rà logic. Bộ giữ kín và khảo sát có đồng thuận cần thu nhận độc lập sau khi chốt giao thức.
- Tài liệu dùng JSON Schema 2020-12 và JSON UTF-8. [cases · 48 dòng](samples/cases.json) · [Schema](contracts/cases.schema.json) · [scorecard · 7 dòng](samples/scorecard.json) · [Schema](contracts/scorecard.schema.json) · [labels · 8 dòng](samples/labels.json) · [Schema](contracts/labels.schema.json). Tách mẫu đánh giá và bản dùng thật. Không tự nạp các tệp này vào hệ thống.
- Dự kiến dùng bộ kiểm Python và báo cáo đã lược. Chạy ngoại tuyến, lưu nhãn kín tách khỏi repository.
- Khóa giao thức trước khi chỉnh 002–006 và chờ đầu ra ứng viên để đo. Định nghĩa đầu vào qua [mô hình](data-model.md), dùng dữ kiện dựng để kiểm riêng trước khi nối. Đo so với V0, V1, V2, V3 và các lượt bỏ từng thành phần. [Căn cứ lựa chọn](research.md).

## Constitution Check

Đối chiếu [hiến chương](../../../.specify/memory/constitution.md) trước thiết kế và tại bước duyệt. Dùng nguồn có quyền, tách chủ hồ sơ, giữ P1 độc lập, ghim phiên bản, giữ hợp đồng công khai và nghiệm thu theo từng phần. Không có nhóm gốc xuất hiện ở nhiều tập, không có kết quả tự gán làm chuẩn, không trình bày số mô phỏng như số thực nghiệm. Chưa có bằng chứng chạy thực tế. Không xin ngoại lệ.

## Project Structure

- Tài liệu tại `specs/agent/007-agent-evaluation/`. `contracts/` quy định hình dạng, `samples/` chứa ví dụ. [Quickstart](quickstart.md) chỉ cách kiểm từng nhánh.
- Vị trí sau duyệt dự kiến ở `tests/agent/`. Tập kín ở vùng kiểm soát quyền. Báo cáo đã lược tại `reports/agent/007.md`. Người phụ trách dự kiến là phụ trách đánh giá độc lập và người duyệt nghiên cứu.

## Trình tự và phục hồi

1. US1 · Khóa nhóm, sổ nhãn độc lập và phiên bản đánh giá. 0 nhóm gốc lọt giữa phát triển và tập kín. 100% ca kín có biên bản hai người trước khi chấm.
2. US2 · So cặp trên từng hồ sơ, kiểm khuyết dữ liệu và sai khác theo nhóm. 100% cặp có trạng thái và mẫu số. V2/V3 không có khác biệt P1 hoặc hành động trên cùng căn cứ.
3. US3 · Rà điều kiện dừng, thống kê và xác nhận tái lập trước bàn giao. 7/7 chỉ số chính có trạng thái hợp lệ. Chặn mọi bản thử có rò bí mật, mất truy vết hoặc số giả.
4. Đối chiếu M007, rà lỗi và ký nhận phạm vi. Nếu vi phạm điều kiện, cách ly phiên bản, giữ bằng chứng đã lược và kiểm lại bản trước còn quyền. Không đổi ghim lịch sử hoặc tự bỏ ca lỗi.

## US4 · Đánh giá tác dụng của Vee

007 là quy trình kiểm định ngoại tuyến. Người đánh giá khóa nhãn và phép so trước thử, không can thiệp vào câu trả lời đang phục vụ người xem.

Giữ tách biệt tác dụng của hỏi, tri thức và diễn đạt. Đăng ký một chỉ số chính cho từng giả thuyết trước khi mở tập kín. Khóa phương pháp trước khi chỉnh các module khác. Đo sau T005–T009 khi đủ dữ liệu.

Đối chiếu [mã nền và giới hạn](../integration.md#m007) trước khi nối. Kiểm [ca X01–X12](../acceptance.md) theo SC-05 trước khi bàn giao.

## Complexity Tracking

Khi một lớp không có ca dương hoặc chỉ có một nhóm nguồn, ghi không ước lượng được cho phép đo liên quan. Không gộp để che thiếu mẫu. Giữ ranh giới trên ở bản đầu. Mọi thay đổi trường công khai, quyền, chính sách hoặc nguồn thật cần đối chiếu hợp đồng và ca kiểm quay lui trước khi tích hợp.
