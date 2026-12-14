# Hiến chương VetraDeepfake

Phiên bản 1.0.0 · thông qua ngày 15/12/2026.

1. **Quyền dữ liệu.** Mỗi clip nghiên cứu phải truy được nguồn, quyền sử dụng và phạm vi lưu trữ. Dữ liệu nhận diện, cache khuôn mặt và checkpoint nội bộ nằm ngoài Git.
2. **Tính độc lập của P1.** Ghi kết quả kỹ thuật và phiên bản trước đối thoại. Thay đổi tự khai, chính sách hoặc tri thức chỉ sinh revision của hướng dẫn. Tín hiệu thiếu phải có trạng thái và lý do.
3. **Thực nghiệm có thể tái lập.** Khóa nhóm người/nguồn, manifest, seed, trọng số và calibration. Báo rõ số mẫu, coverage, phần tổng hợp và số đo từ dữ liệu thật.
4. **Hợp đồng và quyền hạn.** Thay đổi giao diện dịch vụ phải đi cùng thay đổi contract và ca kiểm thử. Phiên bản model và bản phát hành tri thức có vòng đời riêng. Người dùng chỉ được thao tác hồ sơ thuộc quyền mình.
5. **Nghiệm thu theo bước.** Mỗi PR ghi mã spec, task, ca kiểm thử và kết quả. Bước sau dùng đầu ra đã kiểm tra ở bước trước. Khi đổi tiêu chí, sửa spec và ghi tác động tới dữ liệu, UI và contract trong cùng PR.

Người duyệt PR đối chiếu năm nguyên tắc trên. Thay đổi phá vỡ nguyên tắc tăng major, bổ sung nguyên tắc tăng minor, sửa diễn đạt tăng patch.
