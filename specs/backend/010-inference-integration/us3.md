# US3 · Worker, kết quả bất biến và đối chiếu

[Review trong Codex](../../../reports/backend-010-worker-ui-review.md) đã kiểm phục hồi/Fusion/bộ nhớ, sửa item cũ khi chuyển hồ sơ và cách ghi kênh NONE. NONE non-fixture đã đo hai kênh thiếu phải ghi usable=false cho cả hai; thiếu phép đo lịch sử vẫn giữ thiếu, không backfill từ P1.

Tiếp tục T010–T012 và phần báo cáo T013 sau US2. Không thay agent/training, không tự mở tiếp nhận research/upload cá nhân. Runtime mặc định vẫn không có native adapter; gói/tham chiếu thật còn BLOCKED. Checklist yêu cầu5/5 PASS; không có extension hook.

1. Worker riêng chỉ nhận inference-test trên database thử khi có source provider và executor tin cậy do backend đăng ký. Không nhận đường dẫn, callback hoặc điểm từ HTTP. Kiểm gói ngoài khóa hồ sơ, ghim lại cùng bundle/hash ở claim/heartbeat/commit. Phiên bản con trỏ mới không thay bản ghim.
2. Copy nguồn vào thư mục attempt riêng, kiểm hash/30MiB, giới hạn duration do provider cung cấp và ngân sách tạm. Decoder/PTS/crop/resample thật còn thuộc T006, chưa được xác nhận bằng callback dựng. Tính trong tiến trình con, parent gia hạn lease bằng các giao dịch ngắn và hủy tiến trình khi mất lease, xóa, hết hạn hoặc timeout. CPU Windows ban đầu; thiết bị/nền tảng chưa có enforcement bị chặn, không tự fallback. Executor không phải sandbox chạy Python không tin cậy.
3. Chỉ xuất bản sau dừng tiến trình và dọn scratch. Dưới khóa hồ sơ kiểm generation/owner nguồn/bundle/hash/hạn, resolve bằng chứng, compose lại và ghi hai prediction, P1, snapshot Technical/context, trạng thái và outbox cùng một giao dịch. Không nhét Fusion vào xai_json. Snapshot riêng có khóa ngoại, bất biến, hết hạn/cascade cùng hồ sơ; ca cũ không backfill số đo.
4. Lỗi nguồn tạm thử lại trong hạn/số lần đã ghim; lỗi model/đầu ra/tài nguyên dừng, không ABSTAIN giả. Mất DB để lease hết hạn và dọn scratch; không công bố kết quả đã mất quyền. Reaper chỉ xóa attempt đã mất lease, xác minh đường dẫn nằm trong kho cấu hình và không theo junction/symlink.
5. API chủ hồ sơ đọc Technical và Fusion đúng snapshot, không tính lại. Chi tiết kỹ thuật phân biệt metadata đã lưu/chưa lưu/không áp dụng; giữ nhãn minh họa/TEST_ONLY. Không mở 002 hoặc005 cho gói chưa hỗ trợ.
6. Bộ đối chiếu khóa gói, thiết bị, kiểu số, tham chiếu và dung sai trước đo; kiểm số/rời rạc/phía ngưỡng, báo số mẫu và sai lệch tổng hợp, không lộ hồ sơ. Đối chiếu số đo008 theo đúng môi trường, phân biệt memory commit của job với RSS tiến trình cũ. Thiếu clip/hardware/tham chiếu thật thì chỉ TESTED_SYNTHETIC và giữ task tương ứng mở.

Migration m14 chuẩn bị cho snapshot kết quả và ngữ nghĩa môi trường/số đo. Chỉ nâng schema thử trong lượt này; public schema và preview5194 hiện hữu giữ nguyên tới khi review phiên bản mới. Bổ sung kiểm transaction rollback, ghi trễ/xóa/đổi gói/thu hồi, heartbeat, retry budget, lỗi xử lý, dọn crash, quyền và contract, rồi nối frontend cùng thay đổi hợp đồng.

## Mã và giao dịch

`runner.run_inference_once` gọi `jobs/inference_worker.py`; mặc định thiếu source/executor thì từ chối trước claim. Chỉ `test=True`, role vetra_test_worker và config inference-test/synthetic được chạy. Source provider là callback đăng ký trong backend, trả tham chiếu file cục bộ và duration; không phải trường HTTP. Callback runtime phải trì hoãn import/nạp mô hình nặng đến lúc được parent cho chạy. Không import code từ manifest hoặc tải checkpoint.

Claim/heartbeat/commit cùng bộ request/bundle/hash/môi trường/generation. Hash/kiểm dấu duyệt ngoài khóa hồ sơ, dùng verifier hằng đã kiểm ngay trước giao dịch ngắn; SQL vẫn kiểm pin bất biến dưới khóa. Tác vụ bị rút gói chỉ được ghi lỗi, không có P1. Khi heartbeat đi qua deadline, chỉ generation/worker còn sở hữu được kết thúc FAILED/TIMEOUT. Lỗi nguồn tạm xếp lại sau2^attempt giây, tối đa số lần đã ghim và không vượt deadline; không phát ACCEPTED lần thứ hai.

Sau compute, dừng process tree và dọn scratch trước khi `commit` resolve ID bằng chứng/compose và ghi nguyên tử. Savepoint rollback cả predictions/P1/snapshot/state/outbox nếu bước cuối lỗi. Khi DB mất kết nối, không công bố; process/scratch được dọn và lease cho phép lần xử lý sau. Lock file chỉ giới hạn một worker/host/workspace, không giữ kết nối hoặc khóa dòng DB khi tính.

## PostgreSQL m14

Thêm một bảng `inference_results`: request_id là PK/FK tới P1; FK ghép ràng buộc bundle/hash/môi trường với ku_pins và request/source_sha256 với analysis_requests. Lưu duration, generation, Technical JSON đóng, missing_reasons, UUID bằng chứng, thời gian chốt/hạn, device/dtype nếu đã đo, phía ngưỡng nội bộ, đỉnh bộ nhớ và loại phép đo. Không có video/logit hoặc hội thoại trong JSON Technical; logit ở model_predictions như trước. Không trả phía ngưỡng hoặc context/hash qua signals.

Trigger từ chối cập nhật snapshot, bản ghi hết quyền/hạn, P1/Technical không khớp hoặc tham chiếu khác hồ sơ. `model_predictions.inference_generation` bắt buộc đúng generation đang chạy và phiên bản trong manifest trên đường non-fixture; worker cũ không chèn thêm kênh sau khi có kết quả cuối. Hai kênh của snapshot phải cùng generation. Ca cũ không backfill g/T hoặc điểm. Quyền app chỉ SELECT snapshot; worker SELECT/INSERT; xóa cascade theo hồ sơ. Schema mới có73 bảng gồm alembic_version; database public local vẫn m13/72 cho tới khi triển khai migration riêng.

Middleware trả503/SCHEMA_UPGRADE_REQUIRED trước thao tác nghiệp vụ khi thiếu bảng m14, không báo ready rồi hỏng lúc đọc kết quả. Health giữ nguyên yêu cầu xác thực. Sao lưu/kiểm danh mục và thử restore theo009 trước khi nâng public; không downgrade. Không chạy Alembic đồng thời với pytest tạo schema.

## Process và kho tạm

`inference/execution.py` dùng spawn, pipe JSON tối đa128KiB, đúng hai Channel và tối đa1.000 ID bằng chứng. Parent gán [Windows Job Object](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) trước cho phép staging/callback. Giới hạn commit memory cho job/các process, tối đa8 process, CPU affinity và biến môi trường theo số CPU cấu hình; đóng handle cuối dừng process tree. [Kiểu số đo và giới hạn bộ nhớ](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information) là committed memory của job, không phải RSS hay ngân sách toàn máy. Bootstrap Python/parent và GPU không nằm trong kết luận đo của lượt này; CUDA, nền tảng khác và nhiều worker mới bị chặn.

Scratch có tên môi trường/request/generation/random, nằm trong workspace_root/attempts. Source copy tối đa30MiB; kích thước tạm được quan sát giữa các poll, không phải quota filesystem cứng cho callback tùy ý. Native writer/decoder thật phải được kiểm cùng T006/005 trước mở phạm vi. Reaper tối đa32 entry/lượt, không theo link/junction, giữ generation còn lease và bỏ qua môi trường khác. Xác minh absolute target cùng parent root trước recursive delete. Chỉ dọn bản copy/derived trong attempt, không nhận trách nhiệm xóa object gốc ngoài kho do provider quản lý.

## Đọc và frontend

Assessment Technical v4.4 đọc đúng snapshot, giữ null/thiếu trường theo chế độ. signals/v1 mở rộng cộng thêm `fusion_state=AVAILABLE` và `fusion` với variant/g/temperature/sync_valid; legacy B3 vẫn NOT_RECORDED, B1/B2/NONE NOT_APPLICABLE. Đọc không chấm lại, đổi P1 hoặc suy ngược g. Frontend Chi tiết kỹ thuật hiển thị M3/M4, T, g kể cả0, không áp dụng với một kênh; từ chối trạng thái mâu thuẫn và số không hữu hạn. Metadata chưa lưu không thành0. Giám sát008 nhận đúng environment inference-test/research và phân biệt JOB_COMMIT, PROCESS_HIGH_WATER hoặc hỗn hợp; UI không gọi inference-test là nguồn thực.

## Bộ đối chiếu và nghiệm thu

`backend/tests/inference_comparison.py` khóa references/tolerances/thiết bị/dtype/bundle bằng protocol hash trước callback đầu tiên. Candidate chỉ nhận key, không được cung cấp điểm mong đợi. So bảy đại lượng số với dung sai riêng (mặc định1e-5), các enum/phiên bản/phía ngưỡng so chính xác. Kiểm lại binding request/nguồn/kênh; sai gói/thiết bị, NaN hoặc lỗi đo không thể PASS. Báo số mẫu/thiếu, sai lệch/null đúng nghĩa; overflow hiệu không tạo JSON Infinity, không xuất key hồ sơ hoặc đường dẫn.

Các ca dựng kiểm transaction/lease, hai chủ cùng byte, callback/thiết bị/bộ nhớ/timeout, xóa/rút gói đang chạy, parent chết đột ngột, dọn/retry, đọc lại nguyên trạng và contract. Đối chiếu quality/độ trễ từ008 không phải FPR/Recall hoặc phê duyệt mở upload. T006/T009 và phần IN05–07 trên native adapter/clip tham chiếu thật vẫn BLOCKED; đối chiếu schema, math oracle và TEST_ONLY không thay phần đó.
