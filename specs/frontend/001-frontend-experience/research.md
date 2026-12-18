# Căn cứ thiết kế · 17/12/2026

| Nguồn đã xem | Quyết định cho Vệt | Lý do và giới hạn |
|---|---|---|
| [Magic UI](https://magicui.design/) · [Bento Grid](https://magicui.design/docs/components/bento-grid) | Gom trình phát, căn cứ và thông tin kỹ thuật thành vùng có độ rộng khác nhau. Dùng viền phản hồi khi thả tệp. | Đưa video và lý do vào cùng tầm mắt. Dùng CSS hiện có, giữ số liệu tĩnh. |
| [MotionSites](https://motionsites.ai/) | Mượn cách phân khu và lọc danh mục cho Tình huống mẫu. Giữ tiêu đề lớn và hai vệt tín hiệu ở màn vào. | Người xem tìm ca theo nhu cầu. Loại nền 3D và chuyển động liên tục khỏi màn phân tích. |
| [lucianLabs](https://lucianlabs.dev/en/) | Dùng tiêu đề ngắn, mô tả một câu, hành động chính và mục mở rộng như phần hướng dẫn sử dụng công cụ. | Giữ lý do dễ đọc, cho phép xem nguồn và thông số tại chỗ. |

Màu, lời dẫn và bố cục cụ thể là đề xuất riêng. Không tải mã mẫu, script, font hay tài sản từ ba trang vào ứng dụng.

## Đối chiếu dự án

- [Thiết kế ENG03](../../../docs/design/README.md) và [UI Workflow](../../../docs/prototypes/ENG03_05_UI_Workflow_v4.4.html) đặt hành động trước điểm. [Workbench](../../../docs/prototypes/ENG03_Workbench_v4.4.html) cung cấp ca mẫu. Giữ nguyên các bản bàn giao.
- [Pipeline](../../PIPELINE.md) và [frontend/002](../002-evidence-ui/plan.md) phân biệt dữ liệu từ training/001–004 với căn cứ người xem. Không dùng chỉ số trên tập test, log train hay ngưỡng cảnh báo Fusion để ra quyết định cho một clip.
- [Điểm vào](../../../frontend/src/main.tsx) hiện chỉ dựng [ReportImport](../../../frontend/src/features/report-import/ReportImport.tsx). Giữ React 19, TypeScript, Vite và CSS để dựng bản đầu. Chưa cần bổ sung thư viện hiệu ứng.
- [Ma trận nghiệm thu](../../../tests/README.md) chi phối ca mẫu và kiểm quyền. Các giới hạn của hợp đồng được tách trong [bảng tích hợp](contracts/api.md).
