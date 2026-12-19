# Bộ hướng dẫn thủ công và thu hồi

Backend/003 US3/T007–T008 đã có [bộ đọc](service.py), [schema](models.py), [hai GET](routes.py) và CLI [backend.knowledge](../../knowledge.py). [Tích hợp](../../../specs/backend/003-knowledge-release/integration.md) · [Bằng chứng](../../../reports/backend-003.md).

- manual-v1/fixture, giới hạn kích thước, kiểm hai người soạn–duyệt khác nhau và quyền publisher. Thẻ có ca dương/loại trừ và version bất biến.
- Kho manual_release_manifests/heads ở m09, namespace và pointer theo tổ chức; app chỉ SELECT. Import/activate/revoke qua terminal quản trị riêng có TOTP, không có bí mật trong đối số.
- Pin khi nhận hồ sơ; đọc lại quyền nguồn, hash, hạn và thu hồi CARD/SOURCE/RELEASE trên từng lần phục vụ. Thu hồi chặn cả thẻ, alias và câu phụ thuộc, giữ dữ kiện tự khai độc lập và P1.
- Reader không xác minh được trả mẫu cơ bản, không tự đổi pin hoặc gọi dịch vụ ngoài. Danh sách tối đa 100 và truncated.

API publish/releases/revoke/rollback v4.4 đầy đủ và UI biên tập thuộc US1/US2 còn hoãn theo spec. Hai GET bổ sung và CLI bộ thủ công không thay thế nghiệm thu đó. Không sửa agent/training.
