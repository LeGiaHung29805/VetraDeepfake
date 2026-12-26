# 006 · Ca duyệt

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M006](../metrics.md#m006) · [Đọc 29 mẫu](catalog.md)

Chạy SIM_ONE cho VERIFY + MISS rồi sửa “Bạn cho biết” thành “Vetra xác nhận người gửi giả mạo” nhưng giữ refs. Phải loại phần sinh. Ở hồ sơ MATCH riêng, kiểm K10 dùng 0 lượt và loại cả dẫn xuất khi thu hồi. Khi Q11 DONE, kiểm lời hướng dẫn không yêu cầu dừng thao tác đã hoàn tất.

**Phản ví dụ cần chạy thêm** · Thay ý mà giữ trích dẫn, thêm URL, tự đổi hành động, lặp lời khuyên, xóa hồ sơ trong lúc chờ.

[Tra tình huống](../examples.md) · Chạy `python specs/agent/validate_review.py` từ gốc dự án để kiểm tra mẫu. Ghi kết quả quan sát riêng sau khi có triển khai.

## Kiểm lại D09

Chạy từ gốc kho trong môi trường Python của backend. Lệnh thứ nhất chỉ kiểm hợp đồng 006.

```powershell
python -B -m pytest backend/tests/test_vee_flex.py -q
```

Khi đã cấu hình PostgreSQL test riêng và cài Playwright cùng Chromium, chạy lần lượt các lệnh sau. Không khởi tạo đồng thời hai bộ schema. Nếu Chromium nằm ngoài thư mục mặc định của Playwright, đặt CHROMIUM_PATH trỏ tới tệp thực thi cục bộ.

```powershell
python -B -m pytest backend/tests/test_vee_auto_miss.py -q
npm --prefix frontend ci
npm --prefix frontend run build
$env:VETRA_BROWSER_TEST = '1'
python -B -m pytest backend/tests/test_browser.py::test_vee_v2_website -q
```

[Đọc kết quả và giới hạn](flex-review.md#bằng-chứng-local). Chỉ dùng phản hồi giả lập. Không đặt khóa nhà cung cấp hoặc DSN thật vào biên bản.
