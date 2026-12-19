# Sức khỏe dịch vụ

Đã nối backend/008 trong `#van-hanh`, dùng phiên STAFF/TOTP và vai trò operator của 004. [Tích hợp](../../../../../specs/backend/008-system-monitoring/integration.md) · [Bằng chứng](../../../../../reports/backend-008.md).

`api.ts` đọc `/web/api/v1/admin/monitoring` với Accept ops-v2; `Monitoring.tsx` hiển thị bộ đếm riêng, bộ lọc nguồn/thiết bị/worker/gói/cửa sổ, heartbeat, độ trễ, coverage, tài nguyên và trace tối thiểu. Null hiển thị chưa có số đo, có partial/as_of và lý do thiếu. UI mặc định chọn ca mẫu, tách khỏi ca thật.

Poll 15 giây và khi quay lại, hủy request/bỏ phản hồi cũ khi đổi bộ lọc hoặc phiên. 401/403 xóa dữ liệu và trở lại đăng nhập. Không lưu trace hoặc bí mật ở localStorage. Không có promote/rollback. Kiểm Chromium thật trong `frontend/tests/monitoring.mjs` và pytest `test_monitoring_website`, ở 360/768/1440 px.
