# Kiểm thử frontend/001

Từ gốc dự án với Node ^22.12.0 hoặc ≥24, chạy trong checkout dành cho frontend. Dùng URL Vite in ra. Bản đầu hỗ trợ xem video riêng và sáu tình huống mẫu. Mở #admin → Báo cáo kỹ thuật trên Vite dev để kiểm SC01. Xem [kiểm thử tự động](../../../frontend/README.md) và [kết quả](../../../reports/acceptance.md).

```powershell
Get-FileHash tests/fixtures/example/probe.mp4 -Algorithm SHA256
Set-Location frontend
npm ci
npm run build
npm run dev
```

| Ca | Cách kiểm và kết quả cần thấy |
|---|---|
| SC01 · US1 | Mở tests/fixtures/example/clip.json. Thấy 5 giây, P1 rỗng. Thử lại cùng tệp, JSON hỏng, p1=1,1 và tệp >16 MiB. Lỗi xóa kết quả. Theo dõi Network, không có dữ liệu tệp ra ngoài. Ghép probe.mp4 và bản đổi một byte, chỉ bản khớp được phát. |
| SC02 · US2 | Dùng dịch vụ thử, thử đúng giới hạn và vượt 1 byte hoặc 1 ms. Thử bấm kép, mất mạng, 429, chuyển A → B khi A đang chạy, hủy B và phản hồi trễ. Kiểm khóa, số lượt gửi và lịch sử sau tải lại. |
| SC03 · US3 | Kiểm B1/B2/B3/NONE, null, 0, ba biên dải và 1. Probe có sync_valid=false. Chọn mốc hình 500 ms và tiếng 2000 ms, kiểm đích 0,5 s và 2 s. Thử thiếu mốc, hết hạn và MANUAL. So ca 02/03. Đo thời gian từ khi hiện kết quả tới khi chỉ đúng lý do, hỏi lại ý nghĩa điểm thấp. |
| SC04 · US4 | UI01, UI05, UI06. Ca 01 VERIFY → PAUSE → VERIFY, P1 0,79. Thử hai tab, chốt lặp, timeout, tắt diễn giải, phản hồi lỗi, hai hồ sơ, xuất và xóa. Không lẫn nháp, không nhân lượt, không xuất lời nhập. |
| SC05 · US5 | UI02–04, UI07. Quét S03 hai lần, từ chối S04 thiếu quyền. Ca 10/K02 và 14/K05 qua R1 → R2, thu hồi rồi quay lui. Ca 14 giữ 0,62 mẫu. Kiểm editor không phát hành, chủ B không đọc/xóa được A, trace không có lời riêng. |
| SC06 · xuyên suốt | UI08. Thử 360×800, 768×1024, 1440×900, Tab/Shift+Tab/Enter/Escape, trình đọc màn hình và giảm chuyển động. Kiểm focus sau đóng, trạng thái trống, mã dài, các nút sửa, bỏ qua và xem lý do. |

Đối chiếu [ma trận](../../../tests/README.md). Ghi 18 HAX vào reports/hax.md theo frontend/002 và kết quả vào reports/acceptance.md theo operations/001. Mỗi dòng ghi mã ca, build, thiết bị, vai, fixture/hash, thao tác, mong đợi, quan sát, bằng chứng và người kiểm. Phân biệt TESTED_UI, TESTED_SYNTHETIC và NOT_RUN_REAL. Chưa có dịch vụ thì ghi rõ ca tích hợp chưa chạy.
