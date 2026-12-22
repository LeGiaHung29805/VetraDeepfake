# Agent 005 · Đối chiếu quyền nguồn cho K35 và K39

Ngày kiểm 22/12/2026. Phạm vi là hai thẻ tiếng Việt trong môi trường mẫu `fixture` của Vee V2. Đã đối chiếu [sổ nguồn](../specs/agent/005-agent-knowledge-base/samples/sources.json), [sổ duyệt thẻ](../specs/agent/005-agent-knowledge-base/samples/review_register.json), điều khoản của cơ quan xuất bản và đúng bài được dẫn. Cả bốn nguồn trong sổ đang ở `REFERENCE_ONLY`. K35/K39 có `display_rights=false` và `publish=false`.

| Nguồn | Căn cứ đối chiếu | Việc còn thiếu để mở quyền |
|---|---|---|
| D02 · FCA, Anh | Điều khoản 3.3 yêu cầu FCA cho phép trước bằng văn bản nếu tái tạo hoặc lưu nội dung trang trong website khác hay hệ thống truy xuất công khai hoặc riêng tư. Mục 3.9 áp dụng cho việc tái sử dụng ngoài phạm vi đã cho phép. Trang bài viết không nêu Open Government Licence cho nội dung này. [Bài nguồn](https://www.fca.org.uk/consumers/screen-sharing-scams) · [Điều khoản FCA](https://www.fca.org.uk/legal) | Chưa tìm thấy văn bản FCA cho phép Vetra lưu và hiển thị phần nội dung dự kiến trong KB mẫu. Với phương án chỉ dẫn link và dùng lời Vetra tự biên soạn, cần xác nhận phạm vi sử dụng và duyệt lại cách ghi quyền trước khi áp dụng. |
| D03 · ASD's ACSC, Úc | Chính sách trang công bố CC BY 4.0 đối với phần do ASD sở hữu, trừ ngoại lệ. Đoạn mô tả được đối chiếu tại mục Background. [Bài nguồn](https://www.cyber.gov.au/alert/australian-businesses-targeted-with-fake-it-support-calls) · [Chính sách quyền](https://www.cyber.gov.au/copyright) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en) | Có căn cứ giấy phép công khai. Nếu sử dụng nội dung theo giấy phép, cần đăng ký nội bộ đúng phiên bản, loại phần bên thứ ba và đáp ứng ghi công của ASD, liên kết giấy phép và thông báo chuyển thể khi có. Giao diện hiện chỉ trình bày tên đơn vị, tiêu đề và mục dẫn. |
| US02 · FTC, Hoa Kỳ | FTC cho biết đa số nội dung do cơ quan tạo thuộc phạm vi công cộng theo luật Hoa Kỳ. Đã đối chiếu phần chữ về thông tin tài khoản và truy cập máy tính. [Bài nguồn](https://consumer.ftc.gov/articles/what-do-if-you-were-scammed) · [Chính sách FTC](https://www.ftc.gov/policy-notices/website-policy) | Có căn cứ cho phần chữ do FTC biên soạn, kèm dẫn nguồn và không hàm ý FTC bảo trợ Vetra. Cần reviewer ghi nhận phạm vi dùng tại dự án và loại logo, nội dung nhúng hoặc bên thứ ba. |
| US06 · FTC, Hoa Kỳ | Cùng chính sách FTC. Trên bài hiện hành, đoạn về yêu cầu truy cập từ xa nằm trong mục *How a Tech Support Scam Works*. [Bài nguồn](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams) · [Chính sách FTC](https://www.ftc.gov/policy-notices/website-policy) | Có căn cứ cho phần chữ do FTC biên soạn. Cần xác nhận nội bộ như US02 và cập nhật mục dẫn trong bản nguồn khi duyệt lại. |

D02 là phụ thuộc chung của K35 và K39. K35 còn cần D03 và US06. K39 còn cần US02 và US06. Theo [quy trình đã duyệt](../specs/agent/005-agent-knowledge-base/authorized-release.md), mỗi nguồn của thẻ phải có bản ghi quyền còn hiệu lực và được reviewer xác nhận. Chính sách công khai của ACSC và FTC là căn cứ để lập bản ghi, còn biên nhận phát hành của dự án chưa được ký. Cả hai thẻ tiếp tục chờ quyền. Không cải biên danh sách nguồn hay cấp quyền gửi nhà cung cấp.

## Trạng thái môi trường mẫu

Đã kiểm chỉ đọc database Vetra cục bộ. Schema `public` còn ở m15 và chưa có bảng đầu phát hành. Lúc kiểm, `https://localhost:8443/` chưa lắng nghe. Chưa nâng m16 hoặc ghi bản phát hành vào môi trường mẫu do nguồn chung chưa đủ quyền.

## Bằng chứng chạy lại

Từ develop `7d0f6dc`, build frontend đạt. Chạy lại năm ca API và một ca Chromium với biên nhận `TEST-ONLY` trên schema PostgreSQL riêng nâng đến m16. Kết quả 6/6 đạt trong 100,91 giây.

- Fixture 01, Q15 Có hiển thị K35. Q11 xác nhận đã chia sẻ cùng thao tác chuyển sang K39. Quyết định giữ R08 VERIFY và P1 minh họa giữ 79%.
- Kiểm quyền chủ hồ sơ, phân tách tổ chức, thiếu quyền, hết hạn và đổi bản phát hành. Kiểm thu hồi thẻ, nguồn chung và release qua API. Đọc lại phiên đã chốt và lặp lệnh áp cùng quyền hiện hành.
- Trên Chromium, publisher thử thu hồi D02 sau khi chốt. Thẻ biến mất khi giao diện kiểm lại. Quyết định và P1 minh họa giữ nguyên. Ảnh trong `artifacts/frontend-007/` cục bộ gồm `desktop-knowledge-k35.png`, `02-q11-k39.png` và `03-after-withdrawal.png`.

Ảnh hiển thị nhãn ứng dụng “Tri thức đã duyệt” trong ca giả lập vai trò và biên nhận. Quyền thật và kích hoạt trên môi trường mẫu vẫn ở trạng thái chờ.
