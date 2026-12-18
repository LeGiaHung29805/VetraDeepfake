# Pipeline triển khai VetraDeepfake

Để chạy các bước nghiên cứu bằng bộ mã đã bàn giao, xem [lệnh thực thi mốc training/001–004](research-runbook.md).

Bắt đầu ở workspace/001. Các số đầu dòng giữ thứ tự pipeline gốc. Dùng [frontend/001](frontend/001-frontend-experience/spec.md) để dựng UI bằng mẫu ngay sau khi có workspace. Mỗi hàng là một lần bàn giao. Mở tên thư mục để đọc trách nhiệm và ca nghiệm thu của module. Backend có thêm bảng endpoint, role và HTTP status cho từng nhóm chức năng. Mỗi mốc dùng task và mã SC của spec tương ứng để chốt kết quả trước khi sang mốc sau.

## workspace/001-developer-workbench

[Đặc tả](workspace/001-developer-workbench/spec.md) · [Kế hoạch](workspace/001-developer-workbench/plan.md) · [Task nghiệm thu](workspace/001-developer-workbench/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 1.1 | [frontend/src/features/report-import](../frontend/src/features/report-import/README.md) | Tệp eng03.clip.4.4 | Kiểm tra schema, thời lượng, mã pipeline và miền P1. Xóa trạng thái cũ trước mỗi lần đọc. | **Thời lượng, P1 và mã pipeline.** Mẫu probe hiển thị 5 giây; JSON hỏng báo lỗi và xóa kết quả cũ. |

## training/001-data-protocol

[Đặc tả](training/001-data-protocol/spec.md) · [Kế hoạch](training/001-data-protocol/plan.md) · [Task nghiệm thu](training/001-data-protocol/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 2.1 | [ml/datasets](../ml/datasets/README.md) | Clip có quyền, source_id, person_ids và hai nhãn y_v/y_a | Kiểm tên cột, ID duy nhất, nhãn và đường dẫn. Nối nhóm bắc cầu theo người hoặc nguồn trước khi gọi split.py với seed 44. | **manifest.csv, hash và thống kê theo split.** Giao người và nguồn giữa bốn tập rỗng; biến thể của một clip ở cùng split. |

## training/002-media-branches và training/003-single-channel-training

[Train đơn kênh](training/003-single-channel-training/spec.md) · [Kế hoạch](training/003-single-channel-training/plan.md) · [Task](training/003-single-channel-training/tasks.md)

[Đặc tả](training/002-media-branches/spec.md) · [Kế hoạch](training/002-media-branches/plan.md) · [Task nghiệm thu](training/002-media-branches/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 3.1 | [dl/preprocessing](../dl/preprocessing/README.md) | Manifest đã khóa và video gốc | Kiểm byte, thời lượng và độ phân giải. Dùng FFmpeg lấy frame và audio. Lưu thời gian và lý do khi thiếu kênh. | **index.json và features.npz cho mỗi run.** Clip mất tiếng vẫn có frame; quá giới hạn trả lý do và không đi vào cache hợp lệ. |
| 3.2 | [ml/baselines](../ml/baselines/README.md) | Metadata và nhãn có can thiệp ở ít nhất một kênh | Fit chuẩn hóa và logistic trên train. So kết quả validation theo nguồn, thời lượng và bitrate. | **Báo cáo M0 cùng hash manifest.** Chỉ số của M0 được ghi riêng; adapter phục vụ người dùng không sử dụng M0. |
| 3.3 | [dl/vision](../dl/vision/README.md) | Ảnh mặt, mốc thời gian, y_v và split | [M1](training/models/M1/plan.md) so các cấu hình học từ đầu, chuyển giao và đóng băng trên B1/B3. | **Điểm hình và chất lượng.** Kiểm hash và báo lý do khi thiếu mặt. |
| 3.4 | [dl/audio](../dl/audio/README.md) | Cửa sổ âm 16 kHz, y_a và split | [M2](training/models/M2/plan.md) so các cấu hình tự học với AASIST-L đóng băng trên B2/B3. | **Điểm âm và chất lượng.** Kiểm dấu logit và đánh dấu thiếu âm. |
| 3.5 | [Chọn M1 và M2](training/model-selection.md) | Bảng validation riêng mỗi kênh | Xếp hạng theo Recall ở FPR ≤ 2%, AP và độ trễ. | **selection.json** kèm hai cấu hình và hash trọng số. |

## training/004-fusion-evaluation

[Đặc tả](training/004-fusion-evaluation/spec.md) · [Kế hoạch](training/004-fusion-evaluation/plan.md) · [Task nghiệm thu](training/004-fusion-evaluation/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 4.0 | [Tạo điểm theo nhóm](training/004-fusion-evaluation/plan.md) | Cặp M1/M2 từ 003 và manifest 002 | Chấm ngoài fold trên train cho nhánh tự học. Dùng bản cuối trên các split còn lại. | **train_oof.csv** và điểm từng split có hash riêng. Chặn rò rỉ nhóm. |
| 4.1 | [ml/fusion](../ml/fusion/README.md) | Hai logit và chất lượng theo clip B3 | Fit lại M3/M4, chọn trên validation rồi hiệu chuẩn và khóa ngưỡng trước test. | **fusion_report.json và phiên bản calibration.** Từ chối sai cặp, sai hash hoặc demo khi yêu cầu điểm P1 thật. |
| 4.2 | [ml/evaluation](../ml/evaluation/README.md) | Report đã khóa và test có group_id | Chạy sáu phương án trên cùng các clip đủ kênh. Tính macro-F1, Brier, coverage từng ô nhãn và bootstrap theo nhóm. | **paired_test.json và bảng sai số.** Khôi phục được mẫu số từng nhóm; ghi lý do khi không đủ nhóm để báo khoảng tin cậy. |

## backend/001-analysis-api

[Đặc tả](backend/001-analysis-api/spec.md) · [Kế hoạch](backend/001-analysis-api/plan.md) · [Task nghiệm thu](backend/001-analysis-api/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 5.1 | [backend/app/access](../backend/app/access/README.md) | Danh tính đã xác thực, role và chủ hồ sơ | Đối chiếu x-required-role từng operation. Lọc ownership khi đọc và khi ghi trong cùng giao dịch. | **Ngữ cảnh người dùng cho handler.** Hai tài khoản có cùng hash clip vẫn chỉ đọc được hồ sơ thuộc quyền. |
| 5.2 | [backend/app/health](../backend/app/health/README.md) | Trạng thái tiến trình, DB và gói inference | Tách kiểm tra tiến trình sống khỏi kiểm tra phụ thuộc sẵn sàng nhận job. | **Health, HTTP 200 hoặc 503.** Mất DB hoặc thiếu model làm readiness trả 503. |
| 5.3 | [backend/app/analysis](../backend/app/analysis/README.md) | Media multipart và thông tin người gửi | Kiểm container thực, tối đa 30 MiB, 30 giây, 4096 × 2304 pixel tính theo tích. Ghi job, chủ sở hữu và gói xử lý. | **Accepted với request_id để poll.** Đúng biên đi tiếp; vượt byte trả 413, sai loại trả 415. |
| 5.4 | [backend/app/jobs](../backend/app/jobs/README.md) | request_id, chủ hồ sơ và trạng thái job | Đọc trạng thái hoặc ghi yêu cầu hủy. Phối hợp với worker qua lease và bỏ kết quả đến muộn. | **Assessment hoặc xác nhận hủy theo OpenAPI.** Hủy giữa khi chạy rồi để worker trả muộn; hồ sơ không tái xuất hiện. |
| 5.5 | [backend/app/inference](../backend/app/inference/README.md) | Job hợp lệ, media và phiên bản model/calibration đã ghim | Lấy lease, gọi adapter hai nhánh, xác định B1/B2/B3/NONE. Ghi technical, provenance và trạng thái cuối nguyên tử. | **Assessment có mode, p1, reason và model_version.** Mất cả hai kênh trả NONE và P1 rỗng; phát lại job không tạo assessment thứ hai. |
| 5.6 | [backend/app/history](../backend/app/history/README.md) | User, cursor và bộ lọc của hợp đồng | Lọc theo chủ sở hữu trước khi phân trang, chỉ trả thông tin tóm tắt. | **Page chứa Summary.** Hai trang liên tiếp không lặp hồ sơ trên cùng tập ổn định; hồ sơ người khác vắng mặt. |
| 5.7 | [frontend/src/features/submission](../frontend/src/features/submission/README.md) | Tệp video do người dùng chọn | Hiện giới hạn trước khi gửi, gửi multipart, gắn request_id khi server chấp nhận và giải thích lỗi 413/415. | **Job vừa tạo hoặc trạng thái lỗi có thể chọn lại tệp.** Thử đúng giới hạn và vượt giới hạn; nút gửi lặp không tạo lần gửi ngoài ý muốn. |
| 5.8 | [frontend/src/features/job-status](../frontend/src/features/job-status/README.md) | request_id và kết quả poll | Hiện trạng thái hàng đợi, đang chạy, lỗi, hủy hoặc hoàn tất. Dừng poll khi rời hồ sơ hoặc có trạng thái cuối. | **Liên kết tới kết quả hoặc xác nhận hủy.** Chuyển hồ sơ khi request cũ chưa về không ghi đè kết quả mới. |

## frontend/002-evidence-ui

**Thư viện tình huống mẫu.** Nhận các ca dựng trong workbench, mã ca và cờ mô phỏng. Lập danh sách ca minh họa. Khi chọn, mở hồ sơ mẫu với nhãn mô phỏng; cho phép tạo lần kiểm tra mới sau khi đổi release. Bàn giao ca minh họa tách biệt với kết quả nhập từ pipeline. Kiểm tra: Ca 14 giữ điểm minh họa và release của lần kiểm tra ban đầu. [Thư mục chức năng](../frontend/src/features/scenarios/README.md).

[Đặc tả](frontend/002-evidence-ui/spec.md) · [Kế hoạch](frontend/002-evidence-ui/plan.md) · [Task nghiệm thu](frontend/002-evidence-ui/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 6.1 | [dl/explainability](../dl/explainability/README.md) | Frame/cửa sổ hợp lệ, model và lớp đích | Tạo Grad-CAM cho hình, che đoạn 200 ms cho tiếng. Gắn mã clip, lớp đích và khoảng thời gian. | **Bằng chứng theo từng nhánh.** Mốc đỉnh nằm trong thời lượng clip; kênh lỗi có lý do và không sinh ảnh minh họa giả. |
| 6.2 | [backend/app/evidence](../backend/app/evidence/README.md) | Kết quả XAI và sự kiện có nguồn hình, âm hoặc lời | Ánh xạ vào Evidence, kiểm khoảng nửa mở và tham chiếu clip. Ghi nguồn, polarity, quality và cờ minh họa. | **Danh sách events trong Assessment.** MANUAL thiếu mốc giữ null; đoạn vượt thời lượng bị chặn. |
| 6.3 | [frontend/src/features/results](../frontend/src/features/results/README.md) | Assessment và tùy chọn ghép video | Tách P1, căn cứ và hướng dẫn; ghép media sau khi xác nhận SHA-256. | **Hồ sơ kết quả có giới hạn diễn giải.** Clip khác hash bị từ chối; P1 bằng 0 hiển thị khác P1 null. |
| 6.4 | [frontend/src/features/evidence](../frontend/src/features/evidence/README.md) | Evidence, media đã ghép và timestamp | Đổi ms sang giây khi seek, cho phép chọn kênh và hiển thị văn bản thay thế. | **Đoạn đang chọn, lớp đích và nguồn.** Điều khiển được bằng bàn phím; sự kiện không có mốc vẫn có mô tả. |
| 6.5 | [frontend/src/features/history](../frontend/src/features/history/README.md) | Danh sách assessment theo trang | Mở đúng request_id, nối lại phiên tương ứng và cập nhật danh sách sau khi xóa. | **Hồ sơ đã chọn hoặc danh sách rỗng.** Xóa một trong hai mục rồi tải lại; mục kia vẫn mở đúng dữ kiện. |

## backend/002-verification-policy

**Tùy chọn hỗ trợ.** Nhận lựa chọn xem giải thích và chia sẻ mã tại thời điểm chốt. Cho xem và sửa tùy chọn trước khi gửi finalize. Gắn lựa chọn với đúng phiên. Bàn giao include_explanation và share_codes. Kiểm tra: Tắt diễn giải trước khi chốt giữ nguyên P1 và không tiêu lượt diễn giải. [Thư mục chức năng](../frontend/src/features/preferences/README.md).

**Trích sự kiện nội dung.** Nhận đoạn asr/ocr hoặc câu nhập tay có provenance. Chuẩn hóa tiếng Việt, đối chiếu từ điển của release đang ghim, ghi polarity và evidence ID. Tách câu phủ định, trích dẫn khỏi yêu cầu trực tiếp. Bàn giao sự kiện ứng viên cho policy và phiên xác minh. Kiểm tra: Câu “không đọc mã” giữ NEGATED; nội dung nhập tay có thể thiếu timestamp. [Thư mục chức năng](../backend/app/content_events/README.md).

[Đặc tả](backend/002-verification-policy/spec.md) · [Kế hoạch](backend/002-verification-policy/plan.md) · [Task nghiệm thu](backend/002-verification-policy/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 7.1 | [backend/app/verification](../backend/app/verification/README.md) | Assessment ghim release_id và sự kiện từ người dùng | Start, đề xuất, xác nhận, thu hồi, bỏ qua và finalize theo expected_version. Ghi client_event_id và kết quả trong giao dịch. | **Session cùng version, revision và receipt.** Gửi lại cùng event trả kết quả cũ; sửa payload với cùng ID gây xung đột. |
| 7.2 | [backend/app/decision_policy](../backend/app/decision_policy/README.md) | P1 đã lưu, polarity, facts được xác nhận và policy version | Tính PAUSE/VERIFY/INSUFFICIENT/NO_MATCH; ưu tiên hướng dẫn đã duyệt. Kiểm ngân sách trước lượt diễn giải. | **Decision có revision, reasons và nguồn hướng dẫn.** Ca 01 thêm/rút PRESS đổi khuyến nghị; P1 giữ 0,79. Timeout không tiêu thêm lượt khi retry. |
| 7.3 | [frontend/src/features/verification](../frontend/src/features/verification/README.md) | Session, proposal và câu hỏi hiện tại | Cho xác nhận, sửa, chưa rõ, bỏ qua và chốt. Khi version cũ, tải lại phiên trước khi người dùng tiếp tục. | **Danh sách dữ kiện và hướng dẫn mới.** Mở hai tab sửa cùng dữ kiện chỉ có một cập nhật hợp lệ. |
| 7.4 | [backend/app/feedback](../backend/app/feedback/README.md) | Feedback có liên kết hồ sơ | Kiểm quyền và mã phản hồi, lưu biên nhận để hàng đợi người duyệt đọc được. | **Receipt cho lần gửi.** Gửi phản hồi trên hồ sơ ngoài quyền bị từ chối. |
| 7.5 | [frontend/src/features/feedback](../frontend/src/features/feedback/README.md) | Hồ sơ và lựa chọn của người dùng | Cho xem lại dữ liệu sắp gửi, hiển thị trạng thái chờ, thành công hoặc lỗi. | **Biên nhận gắn đúng hồ sơ.** Khi mạng lỗi, form giữ lựa chọn và cho gửi lại. |

## backend/003-knowledge-release

[Đặc tả](backend/003-knowledge-release/spec.md) · [Kế hoạch](backend/003-knowledge-release/plan.md) · [Task nghiệm thu](backend/003-knowledge-release/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 8.1 | [backend/app/knowledge_sources](../backend/app/knowledge_sources/README.md) | Nguồn đăng ký, quyền thu thập và phiên bản | Kiểm quyền, đưa scan vào hàng đợi, khử trùng và cung cấp tiến trình theo job_id. | **ScanResult và tài liệu ứng viên.** Quét S03 hai lần chỉ sinh một ứng viên; S04 thiếu quyền bị chặn. |
| 8.2 | [frontend/src/features/admin/sources](../frontend/src/features/admin/sources/README.md) | Danh sách nguồn được phép và scan job | Nhập nguồn, hiển thị quyền sử dụng, khởi chạy và theo dõi scan. | **Trạng thái scan và số bản trùng.** Nguồn thiếu quyền được giải thích tại màn hình. |
| 8.3 | [backend/app/knowledge_review](../backend/app/knowledge_review/README.md) | Draft, phiên bản và ca dương/âm | Tạo proposal, chạy test, rà riêng tư rồi ghi quyết định reviewer kèm expected_version. | **Card đã duyệt và báo cáo kiểm thử.** K05 thiếu ca phủ định hoặc có xung đột phiên bản chưa đủ điều kiện publish. |
| 8.4 | [frontend/src/features/admin/reviews](../frontend/src/features/admin/reviews/README.md) | Proposal, báo cáo kiểm thử và quyền reviewer | Hiện nguồn, so sánh ca dương/âm, ghi lý do duyệt hoặc trả sửa. | **Trạng thái thẻ sau duyệt.** Người duyệt nhận rõ xung đột nếu mở một phiên bản cũ. |
| 8.5 | [backend/app/knowledge_releases](../backend/app/knowledge_releases/README.md) | Các thẻ đã duyệt và release đang hoạt động | Publish manifest nguyên tử. Ghim bản vào hồ sơ mới; áp danh sách thu hồi khi truy xuất cả hồ sơ cũ. | **Release, manifest_hash và dấu vết rollback.** Quay về bản chứa thẻ đã rút vẫn chặn thẻ. |
| 8.6 | [frontend/src/features/admin/releases](../frontend/src/features/admin/releases/README.md) | Danh sách release, thẻ và quyền publisher | Xem thay đổi, xác nhận publish/revoke/rollback và làm mới phiên bản đang dùng. | **Bản hoạt động và lịch sử thao tác.** Ca 14 giữ R1 ở hồ sơ cũ; kiểm tra mới dùng R2. |
| 8.7 | [backend/app/feedback_review](../backend/app/feedback_review/README.md) | Phản hồi đã nhận và quyền reviewer | Ghi kết quả rà, lý do và liên kết phản hồi nguồn. | **Biên nhận thao tác review.** Người gửi feedback không có quyền reviewer bị từ chối khi duyệt. |
| 8.8 | [frontend/src/features/admin/feedback](../frontend/src/features/admin/feedback/README.md) | Phản hồi được giao và quyết định reviewer | Hiển thị ngữ cảnh phù hợp quyền, cho sửa lý do trước khi gửi duyệt. | **Trạng thái xử lý phản hồi.** Lỗi quyền hoặc lỗi lưu giữ nguyên dữ liệu đang xem. |

## operations/001-operations-acceptance

[Đặc tả](operations/001-operations-acceptance/spec.md) · [Kế hoạch](operations/001-operations-acceptance/plan.md) · [Task nghiệm thu](operations/001-operations-acceptance/tasks.md)

| Thứ tự | Nơi viết code | Đầu vào | Xử lý | Đầu ra và ca kiểm tra |
|---|---|---|---|---|
| 9.1 | [backend/app/model_registry](../backend/app/model_registry/README.md) | Model bundle, calibration, kết quả nghiệm thu và quyền operator | Đối chiếu digest và compatibility, chuyển gói cho lần phân tích mới, lưu dấu vết đổi bản. | **Phiên bản active và trace phát hành.** Hồ sơ cũ giữ mã gói cũ; rollback khôi phục bộ artifact đồng bộ. |
| 9.2 | [frontend/src/features/admin/models](../frontend/src/features/admin/models/README.md) | Báo cáo train/Fusion và gói được chọn | Hiện nguồn dữ liệu, cờ synthetic, metric và phiên bản; gọi promote khi đủ quyền và điều kiện. | **Thông tin gói đang phục vụ.** Sai schema bị báo lỗi; báo cáo synthetic không tự động promote. |
| 9.3 | [backend/app/monitoring](../backend/app/monitoring/README.md) | Các sự kiện job, phiên, giải thích và release | Tổng hợp attempts, calls, dups, lỗi và độ trễ theo cửa sổ. Rút gọn dữ liệu nhận diện khi lưu trace. | **Monitoring và Trace có as_of, partial.** Mất một phần telemetry phải ghi partial; trace không chứa raw media. |
| 9.4 | [frontend/src/features/admin/monitoring](../frontend/src/features/admin/monitoring/README.md) | Monitoring, trace_id và thời gian cập nhật | Hiện số liệu cùng mẫu số, nhãn partial, mở các stage của trace khi điều tra. | **Bảng theo dõi và chi tiết sự cố.** Dữ liệu thiếu hiển thị trạng thái thiếu; bộ đếm 0 vẫn đọc được. |
