# Thứ tự triển khai

[Pipeline chi tiết theo thư mục code](PIPELINE.md) nối từng chức năng ML, DL, backend và frontend với đầu vào, cách thực hiện, sản phẩm bàn giao và ca nghiệm thu.

Đọc từ trên xuống. Mỗi dòng có đầu ra riêng; mở spec để đọc hành vi và trường hợp biên, plan để xem thứ tự thực hiện, tasks để theo dõi nghiệm thu. Mốc 001 là nền tảng đã dựng. Mốc 002–009 là công việc của nhóm; mã và dữ liệu từ ENG03 là đầu vào tham chiếu.

| Bước | Đặc tả | Kế hoạch | Công việc | Sản phẩm bàn giao |
|---|---|---|---|---|
| 001 | [Khởi động workspace và đọc hồ sơ mẫu](001-developer-workbench/spec.md) | [Plan](001-developer-workbench/plan.md) | [Tasks](001-developer-workbench/tasks.md) | Trang React đọc tệp cục bộ, bundle demo và manifest nguồn. |
| 002 | [Lập inventory và khóa tập dữ liệu](002-data-protocol/spec.md) | [Plan](002-data-protocol/plan.md) | [Tasks](002-data-protocol/tasks.md) | Manifest có hash, seed, số người/nguồn/nhãn theo split. |
| 003 | [Trích xuất tín hiệu và huấn luyện mô hình đơn kênh](003-media-branches/spec.md) | [Plan](003-media-branches/plan.md) | [Tasks](003-media-branches/tasks.md) | Cache, checkpoint, train report và coverage riêng cho từng kênh. |
| 004 | [Hiệu chuẩn Fusion và kiểm định theo nhóm](004-fusion-evaluation/spec.md) | [Plan](004-fusion-evaluation/plan.md) | [Tasks](004-fusion-evaluation/tasks.md) | Báo cáo sáu phương án, độ phủ theo nhóm và phiên bản hiệu chuẩn. |
| 005 | [Nhận video và quản lý vòng đời tác vụ](005-analysis-api/spec.md) | [Plan](005-analysis-api/plan.md) | [Tasks](005-analysis-api/tasks.md) | Dịch vụ /analyze, /jobs, /assessments, /health và /ready có contract test. |
| 006 | [Hiển thị căn cứ theo đoạn và kết quả kỹ thuật](006-evidence-ui/spec.md) | [Plan](006-evidence-ui/plan.md) | [Tasks](006-evidence-ui/tasks.md) | Trang kết quả có timeline, căn cứ có nguồn và đường xem khi thiếu kênh. |
| 007 | [Xác nhận dữ kiện và chốt hướng dẫn](007-verification-policy/spec.md) | [Plan](007-verification-policy/plan.md) | [Tasks](007-verification-policy/tasks.md) | Session có version, revision, dấu vết dữ kiện và lượt diễn giải. |
| 008 | [Duyệt nguồn, xuất bản và thu hồi tri thức](008-knowledge-release/spec.md) | [Plan](008-knowledge-release/plan.md) | [Tasks](008-knowledge-release/tasks.md) | Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi. |
| 009 | [Diễn tập vận hành và nghiệm thu thí điểm](009-operations-acceptance/spec.md) | [Plan](009-operations-acceptance/plan.md) | [Tasks](009-operations-acceptance/tasks.md) | Biên bản nghiệm thu, báo cáo hồi quy và quy trình rollback. |
