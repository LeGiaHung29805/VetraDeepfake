# Dữ liệu nghiên cứu

Xem [danh mục dataset, tỷ lệ thật/giả và cách cân bằng theo nhánh](DATASETS.md) để chọn nguồn cho mốc training/001.

Dùng [inventory mẫu](../training/inventory.example.csv) để lập danh mục trong `data/private/`. Đường dẫn media tính tương đối với CSV. Ghi nhận quyền dùng, video nguồn và tất cả người cung cấp mặt hoặc giọng bằng mã ẩn danh. Giữ thông tin nhận diện và phiếu đồng thuận trong kho có kiểm soát của nhóm.

[Spec training/001](../specs/training/001-data-protocol/spec.md) quy định cách chia nhóm, kiểm tra giao tập và khóa manifest. Các tệp ở [tests/fixtures/example](../tests/fixtures/example/) phục vụ kiểm thử phần mềm.
