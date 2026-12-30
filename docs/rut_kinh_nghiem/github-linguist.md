# Kiểm tra thống kê GitHub Linguist

Trên `main` tại `165d326`, các script Spec Kit chiếm 69.866 trong 70.587 byte PowerShell. Quy tắc `linguist-vendored` cho `.specify/scripts/**` cũng loại 8.347 byte Python của `markdown_sections.py`. Dựa trên số liệu GitHub ban đầu, dự kiến còn 44.128 byte Python và 721 byte PowerShell.

Chạy `git ls-files | git check-attr --stdin linguist-vendored` và lọc các dòng kết thúc bằng `: set`. Chỉ 7 tệp trong thư mục script của Spec Kit được đánh dấu. Các tệp trong `training/` giữ nguyên thuộc tính.
