# Backend010 · Bàn giao phần backend trước tích hợp mô hình

21/12/2026 · Phạm vi đã làm rõ: hoàn thiện backend hiện có, chưa triển khai agent hoặc mô hình. Báo cáo này hoàn thành đầu ra T013: ghi IN01–07, bằng chứng, việc chưa chạy và quyết định từng phạm vi. Các ca cần mô hình, bộ trích hoặc dữ liệu thực tế được giữ cho giai đoạn tích hợp sau.

## Phiên bản và kiểm tra

Nguồn đã review `fix/backend-010-worker-ui-review`/9592390, gồm worker bd11455. Đã merge/push vào develop/2c64218, main165d326 giữ nguyên. [Biên bản merge](merge-backend-010-worker-develop.md). Phần hoàn thiện database/bàn giao ở nhánh feature/backend-010-local-database-handoff, chờ review riêng.

Trên cây merge có mã sản phẩm bằng9592390: **297/297 backend/contracts đạt729,82s**,19/19 frontend, typecheck/build đạt (Vite2,88s), Ruff/42 checksum/diff qua. Loại riêng ba tệp browser opt-in; không cộng lại71 ca review hoặc các lượt cũ. Phần tiếp theo chỉ thay tài liệu/task và vận hành migration có sẵn, không đổi mã ứng dụng.

UI/HTTPS dùng [biên bản review](backend-010-worker-ui-review.md) trên cùng mã sản phẩm: ngắt worker rồi phục hồi cùng request, generation2/attempt2 và đúng1 P1/1 snapshot/1 COMPLETED; Fusion M3/M4 đã lưu, bốn mode, quyền, retry và số đo bộ nhớ.41 bước HTTPS đạt,8 P1/snapshot; sáu snapshot cũ không đổi,0 attempt còn lại. Đây là bằng chứng lượt review nguồn, không ghi là lượt browser mới của merge.

## IN01–07

| Ca | Backend đã kiểm bằng dữ liệu dựng | Phụ thuộc cho giai đoạn sau |
|---|---|---|
| IN01 | Schema/hash/dấu duyệt ngoài gói, kho, cách ly môi trường, từ chối gói lỗi; không nạp code từ manifest | Probe/nạp gói thật được bàn giao |
| IN02 | Pin A→B→A, retry giữ pin, rút gói khi đang chạy không chuyển gói | Kiểm lại trên gói đích |
| IN03 | Logit/q/g/P1/T với oracle Decimal60 và dung sai khóa trước, phía ngưỡng, comparison protocol | Decoder/transform/native adapter và tham chiếu từng thiết bị |
| IN04 | B1/B2/B3/NONE, null/thiếu có lý do; lỗi thiết bị/RAM/timeout không thành ABSTAIN | Clip mất giọng/mặt thực qua bộ trích |
| IN05 | Context/nguồn/evidence cùng hồ sơ, hai chủ cùng byte, đọc lại bất biến và schema đóng | 002 sự kiện thật/reader gói mới;005 manifest/tài sản từ bộ trích |
| IN06 | Lease/heartbeat/generation, rollback nguyên tử, crash/retry, xóa/rút gói, RAM/timeout và dọn attempt | Native writer/decoder và thiết bị khác |
| IN07 | Đo008 đúng môi trường/n/missing/loại memory, tách bộ đối chiếu với phê duyệt triển khai | Đối chứng mô hình, tải inference thật và nghiệm thu vận hành |

## Môi trường và số đo

| Môi trường | Tình trạng |
|---|---|
| Windows CPU float32, một inference worker, TEST_ONLY | Đã chạy process thật với fixed observations, Job Object, heartbeat/crash và cleanup |
| Fixture CPU1/2/4 worker | Đã kiểm tải mẫu; giữ riêng với inference worker và A20 thật |
| CUDA/VRAM, nền tảng khác | Chưa chạy; executor hiện từ chối cấu hình chưa có enforcement |
| Mô hình/agent | Chưa tích hợp trong phạm vi lượt này; không thay hoặc chạy training/agent |

Cohort review2 ca có một retry; đỉnh Job Object của attempt đã đo37,21MiB, P95 total42.466ms/n2 gồm thời gian cố ý giữ/ngắt dịch vụ. Không dùng các số này làm benchmark mô hình hoặc kết luận SLO. Số đo mất do crash giữ thiếu, không thay bằng0. Xem [thiết kế US3](../specs/backend/010-inference-integration/us3.md) về CPU, kho tạm, source provider và giới hạn quota.

## Database local

| Database/public | Trước | Sau | Hồ sơ/P1 trước → sau |
|---|---|---|---|
| vetra_test | m13/72 | m14/73, READY | 0/0 → 0/0 |
| vetra | m13/72 | m14/73, READY | 3/3 → 3/3 |

Mỗi schema73 bảng gồm alembic_version, tương ứng72 bảng ứng dụng. Bảng inference_results mới đang rỗng trong public; không dựng snapshot/model output cho hồ sơ cũ. Các schema UUID/preview của lượt kiểm vẫn riêng biệt.

Backup đầy đủ custom-format tại `%LOCALAPPDATA%/VetraDeepfake/postgres/backups/m14-20261221T104838Z-7225411c/`, ngoài Git trong thư mục local đã giới hạn quyền. Mỗi TOC560 mục; pg_restore đọc lại toàn bộ archive ra thiết bị bỏ dữ liệu thành công. Đã restore **chỉ cấu trúc** vào namespace rehearsal riêng trong đúng database, nâng thử m14 và kiểm73 bảng/khóa ngoại không trỏ sang public; namespace thử đã dọn. Không phục hồi dữ liệu cá nhân sang test hoặc ghi đè live.

Sau pytest mới nâng tuần tự vetra_test rồi vetra. Đối chiếu số hàng và SHA-256 nội dung của mọi cột dữ liệu cũ trên71 bảng nghiệp vụ mỗi DB, tất cả giữ nguyên; phiên bản Alembic và các cột mới được kiểm riêng. Không downgrade, không restore live, không xóa dữ liệu cũ.

Quyền snapshot đã kiểm: app SELECT/không INSERT; worker INSERT/không UPDATE; purge DELETE. Cùng mã API với public m13 trước đó trả503 SCHEMA_UPGRADE_REQUIRED; sau nâng trả401 khi chưa đăng nhập, xác nhận schema gate đã qua và xác thực vẫn bắt buộc. Không tạo tài khoản mới trong public.

| Backup | SHA-256 |
|---|---|
| vetra_test-public.dump | `43c86bd7270f3b9d200a4a386c923f4f257abbfd33b7c2e128e412f3e66fa811` |
| vetra-public.dump | `3117bb5c9394bcd744df759f832eeef3936dabb398a0d86bc7fd82947e68d2d1` |

M14 thêm inference_results, generation guard, metadata Fusion bất biến và loại số đo bộ nhớ; không backfill P1/g/T hoặc trạng thái đo cho ca cũ. Kiểm quyền app chỉ đọc snapshot, worker thêm, purge xóa qua lifecycle. Các schema thử có UUID và preview hiện hữu được giữ riêng với public.

## Quyết định từng phạm vi

| Phạm vi | Quyết định hiện tại |
|---|---|
| Backend/local bằng mẫu và TEST_ONLY | Sẵn sàng review/tích hợp tiếp theo giới hạn đã ghi |
| Quản trị, tài khoản, quyền, lịch sử, hạn lưu/xóa/biên nhận và quan sát mẫu | Giữ các luồng backend đã kiểm; không đổi quyền tài khoản khi merge/nâng schema |
| Nghiên cứu với mô hình thật | Chờ giai đoạn mô hình; runtime thật vẫn đóng |
| Upload video cá nhân | Chưa mở; cần điều kiện riêng tại specs/backend/README.md |
| Media từ xa/Range | 005 T005–T006 vẫn hoãn theo quyền/kho và EV01–04 |
| Promotion/production/thí điểm | Chưa mở; operations/001 và G2/G5 có nghiệm thu riêng |
| Agent | Ngoài phạm vi lượt này |

Đăng ký gói/schema sẵn sàng không bật runtime hoặc private_media_enabled. Không thay đổi luật, ngưỡng, hiệu chuẩn, con trỏ model hoặc quyết định thí điểm.

## Việc còn lại theo specs

| Mốc | Task còn mở | Thời điểm thực hiện |
|---|---|---|
| 001 | T003,T008,T009 | Nối/kiểm suy luận, kho và tải thật sau giai đoạn mô hình |
| 002 | T008 | Khi có bộ trích được duyệt và010 T009 |
| 005 | T005,T006 | Khi mở quyền truyền byte/kho từ xa; không thuộc trình phát tại máy |
| 005 | T008 | Khi có tài sản/bằng chứng từ bộ trích thực tế |
| 010 | T003,T005,T006,T009,T012 | Nạp/biến đổi/đối chiếu/đầu cuối trên gói và clip thật |

003/004/006/007/008/009 đã có các task triển khai được đánh dấu trong specs, với giới hạn dữ liệu mẫu/tải/vận hành tại từng biên bản. Không sửa checkbox các mốc đó hoặc operations/001 trong lượt này. T013 được chốt vì báo cáo đã ghi đủ kết quả và các phần chờ; năm task tích hợp mô hình của010 vẫn mở.

Giai đoạn sau dùng lại contract sidecar/context/adapter/output và source/executor tin cậy đã có; nhận mô hình và bộ biến đổi tương ứng, chạy IN01–07 theo từng thiết bị, rồi nối nguồn002/005 và đối chiếu điều kiện mở phạm vi. Báo cáo backend không xác nhận chất lượng cảnh báo, FPR/Recall hoặc quyền sử dụng của mô hình tương lai.
