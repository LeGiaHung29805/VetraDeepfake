# Kế hoạch · Duyệt nguồn, xuất bản và thu hồi tri thức

## Đầu vào và ranh giới

Phiên ghim release_id từ bước 007. Đối chiếu 12 Knowledge Update, 03 Protocol, Workbench ca 14. Rollback về bản chứa thẻ đã thu hồi vẫn phải chặn thẻ; quét lặp chỉ tăng bộ đếm trùng.

## Trình tự triển khai

### 1. Trong backend/ thực hiện đăng ký nguồn, scan, poll scan và proposals; lưu quyền dùng, hash và dấu vết trùng.

Kiểm tra trước khi tiếp tục: Quét S03 hai lần có một đề xuất; nguồn S04 thiếu quyền không vào hàng xuất bản.

### 2. Tạo test, review và feedback/review theo vai trò; ghi ca khẳng định, phủ định và expected_version.

Kiểm tra trước khi tiếp tục: K05 qua cả ca dương/âm mới đủ điều kiện duyệt; quyền editor không thể tự phát hành.

### 3. Triển khai publish/releases/revoke/rollback và UI quản trị tương ứng; ghim release theo lần kiểm tra.

Kiểm tra trước khi tiếp tục: Với ca 14, hồ sơ cũ hiện R1, kiểm tra mới dùng R2 và P1 giữ 0,62 trong demo; thu hồi K05 chặn truy xuất ở cả hai bản.

## Tách ghim phiên bản và thu hồi khẩn

Snapshot của phiên trỏ một release_id và question_bank_version. Publish tạo manifest và đổi con trỏ active trong cùng giao dịch. Khi truy xuất, áp dụng danh sách thu hồi cả với release cũ. Rollback chỉ đổi bản active; recheck tạo assessment mới với bản mới và ngân sách riêng.

Đối chiếu A09–A14, UI02–UI04, DL07 trong [ma trận nghiệm thu ENG03](../../tests/README.md).

## Bàn giao

Nguồn, đề xuất, báo cáo kiểm thử, manifest bản phát hành và danh sách thu hồi. Dùng [danh sách task](tasks.md) để theo dõi bằng chứng từng lần chạy.
