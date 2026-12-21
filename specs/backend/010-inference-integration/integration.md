# 010 US1 · Kiểm gói và ghim phiên bản

**Trạng thái tiếp nối:** [US2 T006–T009](us2.md), [US3 T010–T012](us3.md), [biên bản US3](../../../reports/backend-010-us3.md). T007/T008/T010/T011 có mã và kiểm dựng, API đọc/frontend đã nối; native model/transform và nghiệm thu gói thật vẫn chặn. m14 chỉ nâng schema thử, public m13 giữ nguyên.

Bản US1 từ nhánh `feature/backend-010-model-bundle-gates`, kế thừa `fix/backend-001-codex-live-review`/88c17ec để giữ sửa gửi mẫu mới nhất. Nội dung dưới mô tả phạm vi US1 ở thời điểm bàn giao; US2/US3 được mô tả riêng ở liên kết trên. Không thay agent/training. Bằng chứng thật vẫn BLOCKED vì chưa có `reports/fusion-evaluation.md` và gói cuối được duyệt.

## Cấu hình và dữ liệu bàn giao

[Config](contracts/config.schema.json), [manifest](contracts/bundle.schema.json), [dấu duyệt ngoài gói](contracts/approvals.schema.json) là hợp đồng **sidecar của backend**, không thay định dạng đầu ra training. Khi có gói, người bàn giao phải đối chiếu sidecar với selection/fusion_report/paired_test đã khóa. Không tự suy diễn cấu trúc checkpoint hoặc hiệu chuẩn từ trọng số.

`VETRA_INFERENCE_CONFIG` trỏ đến JSON riêng ngoài Git. Mọi trường đều bắt buộc: môi trường, nguồn synthetic, CPU/CUDA, dtype, số worker/luồng, timeout, lease/heartbeat, số lần thử, RAM/VRAM, dung lượng tạm và trần tổng byte gói. CPU chỉ float32/VRAM=0; CUDA cần ngân sách VRAM dương. `2*heartbeat < lease <= timeout`, tối đa 3 lần thử. Ngân sách chạy, probe thiết bị, giới hạn bộ nhớ tiến trình và nạp mô hình thực thi thuộc T006/T010; US1 chỉ kiểm cấu hình và I/O/dung lượng kho, không tuyên bố đã giới hạn RAM/GPU khi chạy mô hình.

`bundle_root` và `workspace_root` là đường tuyệt đối riêng biệt, không lồng nhau, không nằm trong frontend. `approval_file` và `report_file` nằm ngoài cả hai kho, do người có quyền bàn giao quản lý, chỉ đọc với dịch vụ. Cấm liên kết tượng trưng/junction/reparse point, đường thoát kho, URL và đường tuyệt đối trong manifest. Dịch vụ không tải mô hình từ mạng hay cài thư viện. `inference-test` chỉ nhận synthetic và chỉ dùng database `vetra_test`; `research` không nhận synthetic. Profile fixture và con trỏ fixture vẫn riêng.

Manifest chứa đúng một M1 hình, một M2 tiếng cuối và một Fusion M3/M4 đích OR; khóa thứ tự lớp, dấu logit, biến đổi, gộp thời gian, chất lượng, hệ số, nhiệt độ dương hữu hạn, mã hiệu chuẩn và ngưỡng nullable [0,1]. Thiếu ngưỡng nghĩa là chưa được bật cảnh báo. Schema lạ/trường lạ bị từ chối.

Hash manifest là SHA-256 của `Manifest.model_dump(mode="json")` được mã hóa UTF-8 qua JSON sort_keys, separators `(',', ':')`, ensure_ascii=False, allow_nan=False; không có trường self-hash. Dấu duyệt ngoài gói khớp mã gói, môi trường, pipeline, nguồn, quyền, approval_ref, hash manifest và hash báo cáo; phải chưa hết hạn/chưa bị rút. Đây là ranh giới tin cậy vận hành dựa trên quyền ghi file, không phải bằng chứng chữ ký số. Không nhận dấu duyệt tự đặt trong gói.

Trọng số chỉ được đọc theo khối để kiểm SHA-256/kích thước trước mọi nạp; không import, pickle hay chạy checkpoint. Ba sidecar được kiểm hash trước đối chiếu nội dung: selection đúng hai nhánh, fusion_report đúng lựa chọn/hệ số, paired_test đúng hash cặp, có số ca nguyên dương và 0 sai lệch. Bộ kiểm này không thay phép đối chiếu số thực IN03 hoặc probe nạp mô hình thật.

## Registry và PostgreSQL m13

CLI nội bộ, chạy từ gốc bằng Python môi trường backend hiện có:

```powershell
python -m backend.inference check --config C:/private/inference.json --manifest C:/private/bundles/a/bundle.json --test
python -m backend.inference register --config C:/private/inference.json --manifest C:/private/bundles/a/bundle.json --test
python -m backend.inference activate --config C:/private/inference.json --manifest C:/private/bundles/a/bundle.json --test
# Những lần đổi tiếp theo phải thêm --expected-version <version hiện hành>.
```

`check` không kết nối DB. Hai lệnh ghi dùng vai trò migrate riêng, kiểm lại toàn gói và dùng CAS cho con trỏ; không phải API promotion công khai hoặc cho phép thí điểm. Không có gói thật thì không chạy các lệnh ghi trên research. `models/promote` tiếp tục 503.

m13 không thêm bảng. Thêm hash manifest bất biến và khóa ngoại ghép vào `ku_pins`, chỉ mục môi trường, bất biến nội dung model_bundles/nguồn hồ sơ sau ghim, snapshot attempt_limit/lease_seconds/heartbeat_seconds vào job_leases. Backfill hash từ gói đang tham chiếu; không sửa P1/bản chốt. Sao lưu custom-format và kiểm TOC trước nâng m12→m13; không downgrade, không chạy Alembic đồng thời với pytest tạo schema.

`accept` nội bộ nhận môi trường tường minh; đường HTTP vẫn chỉ fixture. Chỉ test actor với verifier/config đúng mới được tạo job inference-test. Intent ràng buộc môi trường; cùng key ở môi trường khác không trả nhầm hồ sơ. Worker mặc định chỉ claim fixture, lọc exact cả environment lẫn synthetic. Claim/heartbeat/commit kiểm lại bộ request_id/bundle_id/hash/environment/nguồn và quyền gói, không dùng con trỏ mới thay bản ghim. Kiểm file trước khóa dòng; mỗi poll tối đa 32 ca không hợp lệ. Mất quyền thì chặn hoàn tất, không đổi sang gói khác. Worker thật và xử lý lỗi/dọn media đầy đủ thuộc T010.

## HTTP và frontend

GET `/api/v1/deepfake/inference/readiness` cần USER; GET `/api/v1/admin/inference/readiness` cần STAFF có quyền operator. Có lớp `/web` dùng cùng cookie/Origin/session hiện hữu. Phản hồi `inference-readiness/v1` chỉ gồm stage và reason code, không đường dẫn kho, mã gói, quyền, nội dung báo cáo hoặc checkpoint. Hợp đồng additive được export trong [009](../009-backend-foundation/contracts/web.openapi.json).

Owner chỉ đọc trạng thái registry nhẹ; operator bấm **Kiểm tra lại dịch vụ** mới yêu cầu kiểm sâu artifact. Không kiểm lại các GB trọng số theo timer. Frontend hủy request cũ khi đổi tài khoản và bỏ phản hồi đến muộn. Người dùng thấy chế độ video mẫu; operator xem cấu hình/bàn giao/gói/bộ suy luận tại **Vận hành → Sức khỏe dịch vụ**.

Đăng ký và khả năng truy cập kho là hai quan sát riêng. Kho lỗi không biến gói đã đăng ký thành MISSING: giữ REGISTERED, báo lý do lưu trữ và không kiểm sâu/không xác nhận VERIFIED. Operator thấy lý do tiếng Việt theo danh sách cố định; giá trị lạ không được hiển thị nguyên văn. [Review và bằng chứng lỗi kho/quyền](../../../reports/backend-010-local-review.md). Kiểm thông báo bằng `npm --prefix frontend run test:inference-status`.

US1 luôn `runtime_ready=false`, `private_media_enabled=false`, `state=BLOCKED`, kể cả metadata/artifact VERIFIED. `/ready` và POST real trả 503 theo gate thiếu đầu tiên; không nhận job hay giả kết quả. Khi có gói thật và T006–T012 được triển khai, mở từng phạm vi theo [điều kiện chung](../README.md), không đổi ba cờ chỉ từ việc đăng ký gói.

## Tái lập

```powershell
python -m pytest backend/tests/test_inference_bundle.py -q -p no:cacheprovider
python -m scripts.export_inference_contracts
python -m scripts.export_backend_contracts
npm --prefix frontend run build
npm --prefix frontend run test:api-errors
```

Các fixture tự tạo chỉ là byte `TEST_ONLY` và dấu duyệt thử trong thư mục tạm. IN01–02 ghi TESTED_SYNTHETIC, không xác nhận loader mô hình, chất lượng Fusion hoặc quyền nguồn thật. Xem [biên bản](../../../reports/backend-010-us1.md).
