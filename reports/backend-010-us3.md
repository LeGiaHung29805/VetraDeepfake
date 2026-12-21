# Backend/010 US3 · Worker và phục hồi

**Review tiếp nối:** [Đã review trực tiếp trong Codex](backend-010-worker-ui-review.md), sửa chuyển hồ sơ khi mất kết nối và cách ghi quan sát NONE. Nội dung dưới giữ bằng chứng và giới hạn của lượt triển khai ban đầu.

21/12/2026 · Nhánh `feature/backend-010-worker-recovery` từ develop/1a766e5, sau khi merge fix/backend-010-signal-ui-review/262a14a theo yêu cầu. [Biên bản merge](merge-backend-010-signals-develop.md). Phần US3 được bàn giao riêng để review, không merge vào develop/main. [Thiết kế và giới hạn](../specs/backend/010-inference-integration/us3.md).

T010/T011 đã triển khai và kiểm **TESTED_SYNTHETIC**. T012 có phần kiểm dựng, T013 có báo cáo tạm; giữ hai task mở cho phần thật. Không sửa hoặc chạy agent/training, không cài thư viện/model/CA, không nạp checkpoint và không mở research/upload cá nhân. Thiếu reports/fusion-evaluation.md, gói/quyền/tham chiếu được duyệt và native transform/loader; không lấy checkpoint đang train làm gói bàn giao.

## Kết quả triển khai

- Worker riêng qua runner.run_inference_once, chỉ inference-test/vetra_test_worker với source provider và executor đăng ký trong backend. Không có callback mặc định hoặc đường nạp code từ manifest/HTTP. Kiểm pin/hash/môi trường trước claim, heartbeat và commit; không giữ khóa DB khi tính.
- Executor spawn Windows CPU float32/một worker, giới hạn job committed memory và CPU affinity bằng Windows Job Object; đóng handle cuối dừng cả process tree. RAM là bộ nhớ commit của job, không phải RSS toàn máy; GPU, hệ điều hành khác và nhiều worker bị từ chối. Scratch quota được quan sát giữa các poll, không phải filesystem sandbox cho callback tùy ý.
- Dừng tiến trình/dọn attempt trước ghi. Savepoint và khóa generation bảo đảm predictions/P1/snapshot/trạng thái/outbox cùng giao dịch; lỗi bước cuối rollback toàn bộ. Xóa/rút gói/mất lease/hết hạn chặn công bố muộn. Lỗi thiết bị/tài nguyên không thành ABSTAIN; nguồn lỗi tạm retry hữu hạn và giữ gói đã ghim.
- Reaper dọn attempt mất lease/crash theo ngân sách quét, kiểm đường tuyệt đối và từ chối symlink/junction/reparse point. Giữ attempt đang hoạt động và môi trường khác. Chỉ quản lý bản copy/derived trong attempt, không quản lý object gốc ngoài kho do provider cấp.
- API owner đọc Technical và Fusion đã lưu, không chạy lại phép đo. Frontend hiển thị M3/M4, T và g kể cả0; B1/B2/NONE không áp dụng Fusion, ca cũ không bịa metadata. Dashboard008 nhận đúng inference-test và loại số đo JOB_COMMIT, không gọi dữ liệu dựng là nguồn thực.
- Bộ đối chiếu khóa reference/protocol hash, gói, thiết bị/dtype và dung sai trước callback. So bảy đại lượng số cùng enum/phiên bản/phía ngưỡng; lỗi/NaN/overflow không thể PASS. Chỉ trả tổng hợp, deployment_approval luôn NOT_EVALUATED. Không tính chất lượng FPR/Recall hoặc tự chọn ngưỡng.

## Database và tương thích

Migration m14 thêm **một bảng inference_results**, tổng **73 bảng gồm alembic_version**. PK/FK với P1, FK ghép với nguồn hồ sơ và ku_pins ràng buộc request/bundle/hash/môi trường; snapshot bất biến, cùng hạn/xóa cascade. Thêm inference_generation cho model_predictions và trigger chặn kênh trả muộn/sai phiên bản; hai kênh phải cùng generation. App chỉ SELECT snapshot, worker SELECT/INSERT, purge SELECT/DELETE. Không backfill số đo cho ca cũ.

Monitoring thêm memory_kind và hai môi trường inference-test/research; giữ hash idempotency của telemetry RSS cũ. signals/v1 mở rộng cộng thêm fusion_state=AVAILABLE và FusionWire tùy chọn. ENG03 v4.4 giữ nguyên42 tệp baseline. Xuất lại OpenAPI backend/web và JSON Schema signals/worker-output; không thêm endpoint công khai.

Chỉ migrate schema UUID thử bằng bộ kiểm/helper; **không nâng public schema**. Kiểm lại sau review HTTP: vetra/public m13/72, vetra_test/public m13/72; preview m14/73,6 P1/6 snapshot,0 attempt còn lại. Middleware trả503/SCHEMA_UPGRADE_REQUIRED nếu chạy mã mới trên schema cũ. Trước nâng public cần backup/kiểm TOC và quy trình009; migration forward-only, không downgrade. Preview5194 cũ giữ nguyên tiến trình/mã/schema.

## Bằng chứng kiểm thử

| Kiểm | Kết quả |
|---|---|
| Lượt rộng backend/tests + tests/contracts trước bổ sung lấy mẫu đỉnh cuối; loại riêng3 tệp browser opt-in | **296/296 đạt, 683,08 giây**, Windows local PostgreSQL; không skip trong lượt này |
| Kiểm lại worker/comparison/signals/giám sát/contracts sau sửa lấy mẫu đỉnh cuối | **50/50 đạt, 118,96 giây**, gồm một ca tiến trình thật mới kiểm bộ nhớ sau khi child hoàn tất; không cộng các ca trùng với lượt rộng |
| Worker/comparison/signals/contracts tập trung | 41/41 đạt88,87s trước bổ sung guard;5/5 guard/timeout đạt9,44s; đã được bao phủ trong lượt296 cuối, không cộng số |
| Frontend API errors/status/signals | **19/19 đạt**,590,81ms trong lượt cuối |
| TypeScript/build production | Đạt; Vite2,67s |
| Ruff, định dạng Python/Prettier,42 checksum, git diff checks | Đạt |
| HTTPS thực qua Vite5195→FastAPI8467 | **32 bước đạt**, certificate system trust và hostname được kiểm |
| UI trực quan trong Codex | **BLOCKED**: getBrowser(iab) unavailable, getState browsers rỗng; open_in_codex queued. Chưa xem DOM/ảnh/modal/focus mới, không mở Chrome cá nhân |

Lệnh hồi quy từ gốc, bằng Python backend hiện có:

```powershell
python -m pytest backend/tests tests/contracts --ignore=backend/tests/test_browser.py --ignore=backend/tests/test_dev_browser.py --ignore=backend/tests/test_case_pagination_browser.py -q -x -p no:cacheprovider
```

Ca mới kiểm rollback lỗi cuối giao dịch, quyền cùng byte khác chủ, DB guard/generation, bốn mode, snapshot readback, heartbeat qua lease đầu, xóa/rút gói khi process đang chạy, supervisor chết thật, OS memory cap, timeout, retry budget và nguồn sai hash. Ca supervisor crash thực sự thoát process; ca RAM thực sự yêu cầu vượt cap, không chỉ mock exception. Mốc thời gian/độ dài trong nguồn thử là metadata do provider cấp; chưa xác nhận decoder/PTS/crop/resample native.

HTTPS sử dụng sáu hồ sơ do worker xử lý trên fixed observations TEST_ONLY: M3-B3, M4-B3, M4-B1, M4-B2, M4-NONE và M4-B3 chủ khác. Oracle Decimal60 độc lập: M3 sigmoid(4/1,2), M4 sigmoid(2/1,2), sai số≤1e-5; T=1,2, M4 g=0,5. Kiểm null/thiếu kênh, Assessment Technical theo schema đóng, đọc chéo404 tất cả ca, POSTsignals405, logout401, không lộ logit/threshold/hash/path. Đọc lại6 Technical không đổi.

008 nhận 6 ca/n total 6, hai nhóm gói CPU/một worker, JOB_COMMIT và VRAM CPU_ONLY. Đỉnh job 38.715.392/38.969.344 byte; P95 total 6.987ms gồm chờ của 6 ca thử cuối. Đây là số đo orchestration thật với đầu ra dựng, **không phải benchmark mô hình hoặc A20**, không suy sang tải 2/4 worker/GPU. Có 6 snapshot và 0 scratch sau lượt kiểm. Log/helper/private schema/tài khoản/TOTP/case IDs chỉ ở artifacts/010-us3 ignored; không đưa vào Git.

Đã sửa race heartbeat vượt deadline khiến job không chốt TIMEOUT: chỉ worker/generation còn sở hữu mới được kết thúc lỗi, tuyệt đối không công bố P1 hoặc ghi đè generation mới. Bổ sung đọc đỉnh Job Object trước chốt resource snapshot để bao gồm đỉnh giữa các poll; ca process thật chờ child hoàn tất mà không poll xác nhận phép đo cuối không dùng số cũ. Cập nhật fault injector kiểm mất DB vì câu SELECT readiness đã thêm schema gate. Frontend sửa nhãn memory kind và nguồn dữ liệu mới. Xem bài học trong docs/rut_kinh_nghiem.

## IN01–07 và phần tiếp theo

| Ca | Bằng chứng hiện có | Còn chặn |
|---|---|---|
| IN01 | US1 kiểm schema/hash/dấu duyệt/kho/cách ly dựng; hồi quy đạt | Gói/quyền/loader/probe thật |
| IN02 | US1 A→B→A, retry giữ pin; US3 rút gói khi chạy không chuyển gói | Chạy lại trên gói được duyệt |
| IN03 | Math oracle Decimal60, dung sai khóa trước, comparison protocol | Native transform/clip ngoài train/tham chiếu từng thiết bị |
| IN04 | B1/B2/B3/NONE, lỗi tài nguyên khác thiếu kênh, null đúng nghĩa | Thiếu giọng/mặt thực qua native pipeline |
| IN05 | Quyền/nguồn/hash/evidence dựng, P1 bất biến/readback | 002 UNSUPPORTED_PIN,005 NO_MANIFEST với gói mới; không coi đường này đã nối hoàn chỉnh |
| IN06 | Lease/generation/crash/xóa/rút gói/RAM/timeout/reaper dựng | Decoder/native writer/nguồn media thật và các thiết bị khác |
| IN07 | Số đo008 đúng nguồn, n/độ trễ/job memory và comparison harness | Đối chứng mô hình thật, tải và quyết định vận hành |

Preview để review: https://localhost:5195/, API8467. Owner review-010-worker, mật khẩu thử only-a-test-password; chỉ dữ liệu tổng hợp. API PID21692/session8917; Vite PID17936/session26378. Kiểm listener/cmdline trước thao tác sau; helper serve_review.py có resume schema đã tạo, không reseed hoặc nâng public. Đã tạo lại preview riêng sau sửa phép đo cuối; metadata/schema thử trước đó được giữ riêng, không sửa P1 cũ.

Tiếp theo: nối browser Codex để kiểm phần mới trực quan; nhận gói/quyền/report/tham chiếu và triển khai native adapter theo T006 rồi chạy lại T003/T005/T009/T012. Bổ sung reader002/manifest005 theo gói được hỗ trợ trước tuyên bố đầu cuối. Sau đủ bằng chứng mới chốt T013/001 T003 và xem xét phạm vi research/operations; không tự mở upload.
