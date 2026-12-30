# Thống kê ngôn ngữ GitHub

Nhánh `fix/github-linguist` từ `main` tại `165d326` thêm quy tắc `.specify/scripts/** linguist-vendored` vào `.gitattributes`. Đã kiểm tra phạm vi 7 tệp bằng `git check-attr` và kiểm tra diff bằng `git diff --check`.

Chủ dự án đã duyệt việc merge và push lên `main`. Sau khi GitHub tính lại, dùng `gh repo view LeGiaHung29805/VetraDeepfake --json primaryLanguage,languages` để xác nhận Python đứng đầu. [Cách đối chiếu](../rut_kinh_nghiem/github-linguist.md).
