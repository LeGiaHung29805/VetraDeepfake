# Review010 US3 trong Codex

21/12/2026 · Nhánh `fix/backend-010-worker-ui-review` từ `feature/backend-010-worker-recovery`/bd11455. Đã kết nối browser iab và review trực tiếp giao diện, không mở Chrome cá nhân. Khởi động lại frontend5195/API8467 trên đúng schema thử m14 hiện có, không reseed, migration public, cài CA hoặc thư viện. Chỉ TEST_ONLY/fixed observations; không native ML, agent hoặc training. [Triển khai gốc](backend-010-us3.md).

## Hai lỗi đã sửa

1. **Chuyển hồ sơ giữ dữ liệu của hồ sơ trước.** Khi đi nhanh từ B2 sang M3, URL đã đổi nhưng modal vẫn hiện mã cũ; mất kết nối khiến trạng thái sai kéo dài, còn cả nút xóa/quyền của hồ sơ cũ. `useWorkspace` nay chỉ cung cấp `item` khớp `requestId` hiện tại. Cả phần hiển thị, polling và lệnh xóa/quyền dùng giá trị đã ràng buộc này. Trong khi tải hoặc lỗi mở hồ sơ khác, không còn màn hình/thao tác từ hồ sơ trước. Kiểm trực tiếp trước/sau khi API bị dừng và chuyển nhanh khi API hoạt động.
2. **NONE bị tính là chưa quan sát kênh.** Worker đã ghi hai prediction MISSING nhưng bỏ hai hàng monitoring_channels, làm ca đã kiểm bị loại khỏi mẫu số độ phủ. Nay kết quả NONE của inference-test/research ghi visual=false/audio=false; giữ hành vi fixture cũ khi chưa có phép đo kênh. Ca PostgreSQL thất bại trước sửa, đạt đủ bốn mode sau sửa. Không backfill ca cũ hoặc dựng số đo từ P1.

Chỉ ba tệp mã/test thay đổi: workspace.ts, jobs/leases.py và test_inference_worker.py; phần còn lại là bằng chứng/bàn giao. API, schema và Fusion math không đổi. Định dạng lại các dòng trong workspace.ts theo cấu hình Prettier đã dùng của dự án.

## Luồng đã quan sát

| Luồng | Kết quả trực tiếp |
|---|---|
| Fusion đã lưu | M3 hiển thị0,96555/T1,2; M4 hiển thị0,84113/T1,2/g0,5, đúng mã hồ sơ và nhãn kiểm thử dựng |
| B1/B2/NONE | Không bịa P1/hiệu chuẩn/g; nêu đúng kênh thiếu và không áp dụng Fusion. Kiểm thêm NONE mới sau sửa telemetry |
| Tải lại/mất kết nối | Cập nhật chi tiết chuyển sang thông báo lỗi và nút cập nhật; dashboard bỏ số đo cũ, báo chưa đọc được báo cáo, không thay bằng0. Kết nối lại tự đọc đúng hồ sơ |
| Chuyển hồ sơ offline | Sau sửa, chỉ báo chưa mở được hồ sơ đích và Tải lại; không còn mã, Fusion, nút xóa hoặc quyền của hồ sơ cũ |
| Phục hồi worker | QUEUED→RUNNING→ngắt API/worker thật→UI giữ cùng mã/báo chờ cập nhật→restart→tự COMPLETED/Fusion M4. Không gửi lại analyze qua UI |
| Trace vận hành | Một mốc tiếp nhận, hai mốc bắt đầu, một retry và một hoàn tất; cùng gói đã ghim |
| Bộ nhớ | Nhãn Kiểm thử dựng/CPU/1 worker, Job committed memory/MiB, VRAM Đo trên CPU. Số đo khớp snapshot/API |
| Modal/bàn phím | Escape đóng modal, focus trả nút Tùy chọn hồ sơ; mở lại/refresh đúng kết quả. Đã xem ảnh owner trong panel hẹp và dashboard ở viewport rộng hiện tại |

Phục hồi dùng một tác vụ inference-test đăng ký nội bộ bằng source provider hiện có và clip dựng01; helper riêng tạm giữ worker trước claim và trì hoãn callback để ngắt đúng lúc RUNNING. Không thêm endpoint điều khiển vào sản phẩm, không sửa fetch, bỏ xác thực hoặc bỏ TLS. Generation1/attempt1 chưa có P1 trước ngắt. Sau phục hồi: **generation2/attempt2, đúng1 P1,1 snapshot,2 predictions và1 sự kiện COMPLETED**; giữ nguyên request và bundle pin.

Đã tạo thêm một NONE để kiểm cách ghi độ phủ. Lọc hai ca mới từ17:10 local: hai ca hoàn tất, một retry; hình/tiếng đều **1/2 ca dùng được,0 ca chưa quan sát**, đồng bộ chưa đo giữ thiếu. Không sửa các hàng monitoring của ca cũ; khi xem toàn bộ, NONE từ bản cũ vẫn có dấu thiếu quan sát.

## Đối chiếu dữ liệu và tài nguyên

Sáu snapshot trước review giữ nguyên byte JSON Technical, RAM và memory_kind; digest đối chiếu không đổi. Schema thử hiện có **8 P1/8 snapshot/16 prediction**,0 thư mục attempt còn lại. Hai public schema vẫn vetra/m13/72 và vetra_test/m13/72; không chạy DDL hoặc DML vào public.

Ca phục hồi ghi peak39.014.400 byte (**37,21 MiB**), NONE mới38.891.520 byte; cùng JOB_COMMIT, đo trên CPU. Đây là đỉnh của Job Object ở attempt có số đo, không phải RSS toàn máy hoặc đỉnh của attempt đã mất do crash. Cohort2 ca có n độ trễ2 và P95 total42.466ms, gồm thời gian cố ý giữ hàng đợi/ngắt dịch vụ; **không phải benchmark ML, A20 hoặc kết luận SLO**. Crash có thể làm mất số đo của attempt đó; không thay thiếu bằng0.

Các trường g/T/P1 được đọc từ snapshot. Không fit, suy ngược g hoặc chấm lại khi bấm cập nhật. Kiểm HTTPS dùng Decimal60 độc lập, schema Technical đóng, quyền giữa hai chủ cùng byte, POSTsignals405 và logout401. Log/helper/control/TOTP/case IDs chỉ trong artifacts/010-us3 ignored.

## Kiểm thử

Backend/contracts **71/71 đạt, 191,17 giây**: worker, comparison, signals, monitoring/denominators/performance, analysis lifecycle/load và contracts. Gồm tải fixture1/2/4 worker như hồi quy, tách với số đo hai ca UI. Không chạy các runner browser bên ngoài Codex. Lượt này không chạy lại toàn bộ296 ca của bản gốc; không cộng các ca trùng.

HTTPS thực qua Vite→API **41 bước đạt** trên8 hồ sơ: oracle Decimal60 M3/M4 trong dung sai1e-5, bốn mode/null đúng nghĩa, schema đóng, đọc chéo404, POSTsignals405, logout401, đọc lại0 P1 thay đổi. Cohort2 ca mới có đúng1 retry/n total2/JOB_COMMIT và độ phủ1/2 mỗi kênh. TLS kiểm system trust/hostname; không tắt kiểm chứng chỉ.

Frontend API errors/status/signals **19/19 đạt**,716,65ms; typecheck và production build đạt, Vite2,99s. Prettier/Ruff/định dạng Python/42 checksum/diff checks được kiểm trước bàn giao. Ca NONE trước sửa thất bại đúng thiếu hai hàng theo dõi; sau sửa4/4 mode đạt6,70s, không cộng lại vào hồi quy cuối.

## Bàn giao

Giữ tab owner ở Fusion của ca đã phục hồi và tab vận hành lọc hai ca mới để review. https://localhost:5195/, owner review-010-worker/only-a-test-password. API/helper serve_worker_ui_review.py và Vite nằm trong worktree backend-010-worker-recovery; kiểm listener/cmdline trước dừng. File control đã trả về `{}` và worker hoạt động bình thường. Metadata private-fixture.json giữ đúng schema cũ để resume; không cần tạo lại tài khoản hoặc schema.

Commit/push nhánh sửa và xác minh remote theo Agent.md §5, detached nhả nhánh cho người dùng; không merge develop/main. T012/T013 phần thật và001 T003 tiếp tục BLOCKED gói/quyền/native transform/tham chiếu; 002/005 cho gói mới vẫn còn giới hạn đã ghi. Thành công của UI/worker TEST_ONLY không mở research/upload hoặc xác nhận chất lượng mô hình.
