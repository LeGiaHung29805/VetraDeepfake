# Rà soát frontend và backend trên develop

**Cập nhật 19/12/2026** · Các phát hiện dưới đây mô tả bản trước khi sửa. Đã ghép trên nhánh 001-vee-integration, xem [báo cáo sau ghép](vee-integration.md).

**18/12/2026 · REVIEWED · Chưa đạt tích hợp toàn bộ giao diện mới.** Đối chiếu commit 150726a, bản build production, specs frontend/001 và backend/001–006. Lượt này chỉ rà soát và ghi bằng chứng, chưa thay đổi mã sản phẩm.

## Kết luận

Giao diện Vee bốn bước đã được dựng và có kiểm thử UI. Các API tài khoản, hồ sơ, xác minh, bằng chứng và vận hành cũng đã có kiểm thử riêng. Tuy nhiên App đang phục vụ hai luồng riêng. ServerCases và Verification dùng backend. AccountPage, Review và shared/context dùng tài khoản cùng hồ sơ trong bộ nhớ tab. Vì vậy việc API và các bài kiểm riêng đạt chưa chứng minh toàn bộ thiết kế Vee mới đã kết nối dịch vụ.

Nội dung mã ở thư mục gốc và develop được kiểm từ cùng nguồn đã tích hợp. Sự khác nhau quan sát được đến từ điều hướng và thành phần được chọn khi chạy, chưa có bằng chứng backend được xây từ một commit frontend cũ khác. Backend đang theo hợp đồng dịch vụ đã ghim.

## Phát hiện

### F01 · P1 · Hội thoại Vee mới chưa nối phiên xác minh máy chủ

[App.tsx](../frontend/src/app/App.tsx:153) rẽ trang máy chủ sang ServerCases, còn các hồ sơ tại ho-so/ dùng [Review.tsx](../frontend/src/features/verification/Review.tsx:114). Thành phần Review hiển thị Vee và bốn giai đoạn. Nút Xem kết quả gọi assess và finalize cục bộ ở dòng 788.

Tái hiện trên HTTPS bằng tài khoản thử đã có hồ sơ backend. Mở Nhờ chuyển tiền từ thư viện mẫu, chọn Dừng hỏi rồi Xem kết quả. Giao diện tạo kết quả nhưng không gửi POST đến verify/start, answer hoặc finalize. Phiên backend đối chiếu vẫn finalized=false, revision=1. Bản ghi trên màn hình Vee không trở thành hồ sơ bền của backend. Tương ứng T005, T011, T015 và T020 của frontend/001 chưa thể coi hoàn tất.

### F02 · P1 · Tài khoản và lịch sử bị tách giữa hai luồng

[App.tsx](../frontend/src/app/App.tsx:42) giữ records và tài khoản thử trong bộ nhớ. [AccountPage.tsx](../frontend/src/features/accounts/AccountPage.tsx:51) kiểm mật khẩu tại máy. Trong khi đó ServerCases dùng phiên cookie qua API.

Tái hiện sau khi đăng nhập backend thành công. Sang kiem-tra vẫn thấy nút Đăng nhập. Dùng tài khoản backend hợp lệ tại dang-nhap nhận lỗi tài khoản mẫu và không có POST auth/login. Chọn Thử với Minh Anh thì giao diện hiện Minh Anh, còn auth/me vẫn trả tài khoản backend A. Các màn hình thử có nhãn thử nghiệm, nên đây là khoảng trống hợp nhất trải nghiệm, chưa phải bằng chứng vượt quyền backend.

Cần dùng một nguồn trạng thái phiên và một nguồn hồ sơ cho toàn bộ luồng trực tuyến. Đường trải nghiệm cục bộ cần có trạng thái và điều hướng rõ ràng.

### F03 · P2 · Thứ tự hiển thị kết quả trực tuyến chưa theo bốn bước mới

[context-chat.md](../specs/frontend/001-frontend-experience/context-chat.md:14) yêu cầu mở video, bổ sung, xác nhận và kết quả. Mức rủi ro chỉ hiện sau thao tác xem kết quả. [Verification.tsx](../frontend/src/features/verification/Verification.tsx:309) hiện hướng dẫn khi phiên còn đang hỏi. [ServerCases.tsx](../frontend/src/features/history/ServerCases.tsx:447) đưa điểm P1 lên trước phần xác minh.

Tái hiện phiên chưa chốt, current finalized=false nhưng đã thấy Xác minh thêm và P1 0,79. Trang máy chủ không có bố cục video và chat Vee bốn bước. Backend được phép giữ quyết định nội bộ giữa các lượt. Frontend cần điều khiển thời điểm công bố theo thiết kế. Cảnh báo an toàn OTP vẫn phải xuất hiện ngay theo backend/002 T007.

### F04 · P1 · Bộ câu hỏi và ý nghĩa câu trả lời chưa có ánh xạ thống nhất

[flow.ts](../frontend/src/features/verification/flow.ts:52) định nghĩa ca 01 bằng pressure, mismatch, callback. [service.py](../backend/app/verification/service.py:24) dùng PRESS, MISMATCH, FIRST. Callback hỏi đã gọi lại xác minh, FIRST hỏi lần đầu giao dịch. Hai dữ kiện không tương đương. Ca 14 cũng khác thứ tự và khái niệm giữa hai bộ.

Không thể ánh xạ theo số thứ tự câu rồi gửi câu trả lời vào API. Khi nối Vee cần hiển thị câu hỏi và question_id máy chủ cấp, gửi đúng version. Nếu muốn dùng các khái niệm mới thì phải đối chiếu lại spec và ngân hàng câu hỏi. Quyết định trực tuyến lấy từ backend. Luật assess ở bản mẫu chỉ phục vụ nguồn mẫu.

### F05 · P2 · Lựa chọn diễn giải trước khi chốt chưa có trên luồng máy chủ

[Verification.tsx](../frontend/src/features/verification/Verification.tsx:498) cố định include_explanation=true khi chốt. Frontend/001 FR05 và [quickstart SC04](../specs/frontend/001-frontend-experience/quickstart.md) có ca chọn hoặc tắt diễn giải. Giao diện Vee mẫu dùng settings.explain nhưng phiên máy chủ chưa cung cấp lựa chọn tương ứng. Backend đã nhận trường này, cần nối điều khiển UI tới đúng payload.

## Bằng chứng trình duyệt

Chromium, production build, HTTPS loopback, schema vetra_test tạm và MP4 tổng hợp 01. Đã kiểm ở 1440×1000 và 360×800. Schema thử được dọn sau khi chạy. Không dùng tài khoản người dùng thật.

| Quan sát | Kết quả hiện tại |
|---|---|
| R1 · Trang máy chủ | Có quyết định giữa phiên, P1 hiển thị, không có Vee |
| R2 · Chuyển sang trang thiết kế mới | Phiên backend 200 nhưng UI vẫn mời đăng nhập |
| R3 · Đăng nhập tại trang mới | Tài khoản backend hợp lệ bị bộ tài khoản thử từ chối, 0 POST |
| R4, R7 · Đi hết luồng Vee | 0 POST xác minh, phiên backend không được chốt |
| R5 · Chọn tài khoản thử khác | UI là Minh Anh, backend vẫn là A |
| R6a, R6b · Hai giao diện ở 360 px | Không cuộn ngang toàn trang |
| Lỗi JavaScript | Không ghi nhận trong các thao tác đã thử |

[Quan sát JSON cục bộ](../artifacts/frontend-audit/observations.json) · [Giao diện máy chủ](../artifacts/frontend-audit/01-server-interface.png) · [Giao diện Vee mới](../artifacts/frontend-audit/04-new-vee-interface.png) · [Mobile máy chủ](../artifacts/frontend-audit/06-server-mobile.png) · [Mobile Vee](../artifacts/frontend-audit/07-vee-mobile.png). Các ảnh và script rà soát trong artifacts/, không đưa vào Git.

## Phần đã có và giới hạn

[Đợt tích hợp develop](git-develop-integration.md) đã ghi build, frontend, 88 ca backend và HTTPS. Các kiểm đó xác nhận chức năng được triển khai trong từng luồng. Bài frontend.mjs kiểm bản Vite mẫu, server.mjs kiểm ServerCases và operator.mjs kiểm vận hành. Chưa có ca xuyên từ giao diện Vee mới đến phiên máy chủ và đọc lại sau tải trang. Lượt rà soát này bổ sung bằng chứng cho khoảng trống đó.

Backend hiện chỉ nhận sáu video mẫu, suy luận thật chờ 010. Truyền byte, phân công chuyên viên, tri thức và giám sát mở rộng còn có task hoãn. Chúng không được coi là lỗi phát sinh của lượt rà soát này.

## Phạm vi cần đồng bộ

1. Chọn giao diện Vee hiện tại làm khung trực tuyến, nối tài khoản và lịch sử qua API chung.
2. Thêm bộ chuyển dữ liệu Session, Context, Evidence và Revision vào thành phần trình bày. Giữ hành vi tự xác nhận, sửa, rút và giới hạn câu hỏi do backend kiểm soát.
3. Dùng bộ câu hỏi máy chủ cấp cùng question_id và version. Đối chiếu các khái niệm khác trước khi thay đổi ngân hàng câu hỏi.
4. Đưa nội dung hướng dẫn vào đúng bước công bố, giữ cảnh báo OTP sớm và hiện lựa chọn diễn giải khi chốt.
5. Kiểm xuyên từ màn hình Vee đến cơ sở dữ liệu, tải lại, đổi tài khoản, sai video và xung đột hai tab. Sau đó mới cập nhật nghiệm thu T020 và T027.
