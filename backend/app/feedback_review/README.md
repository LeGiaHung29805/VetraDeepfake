# Review hồ sơ và rà phản hồi

[Backend/007](../../../specs/backend/007-human-review/integration.md) triển khai tại cases.py, models.py và routes.py. Chủ gửi/hủy theo revision, case_reviewer nhận nguyên tử và gửi outcome/reason. Chỉ người được giao đọc chat đã xác nhận; review đóng hoặc mất quyền không đọc lại được. Mọi lệnh dùng cùng khóa R → S → consent → review và Intent. Đọc byte media chưa mở.

Tách quyền case_reviewer khỏi reviewer của [backend/003](../../../specs/backend/003-knowledge-release/spec.md). POST /api/v1/admin/feedback/review là thao tác rà feedback thuộc 003, vẫn chưa triển khai; không dùng nó để xử lý review hồ sơ.

[Hợp đồng](../../../specs/backend/contracts-v2.md) · [Kiểm thử](../../tests/test_human_review.py) · [Cạnh tranh và migration](../../tests/test_review_races.py).
