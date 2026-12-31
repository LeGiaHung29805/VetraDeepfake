# Tiếp tục train VetraDeepfake

## 31/12/2026 · Agent 007 Eval V2 đợt 2

Đợt 1 đã vào develop tại `33d958e`. [Báo cáo VT05, VT06, VT08](../../reports/vee-007-wave2.md) trên `feature/agent-007-eval-wave2`, mã đo `61bba4f`. V9 chốt 54/54, Precision và Recall từ chối cùng 100%, P95 2,184 giây. Đã đóng hai tập, 234 lượt Gemini khác nhau. Không phát lại, không dùng số dư. Trước đợt khác cần nối cả hai sổ và các biến thể bị khóa vào lịch sử cấm phát. Chỉ đọc các phép đối soát trong báo cáo.

Chưa chuyển cấu hình truy hồi. Cần ánh xạ R0 thật, cùng bộ lọc và tập kín sau pilot VT10. M11 đạt 15/18, cần tách tải, kiểm SQL và đo UI. Chưa nghiệm thu vận hành hoặc tích hợp đợt 2 vào develop.

## 31/12/2026 · Agent 007 Eval V2 đợt 1

Nền develop `302d602` đã nhận đủ 114 commit. [Báo cáo đợt 1](../../reports/vee-007-wave1.md) ghi các phép kiểm cục bộ VT01–04, VT07, VT09 trên `feature/agent-007-eval-wave1`. CT và OR cùng qua 24/24 theo tầng. Cần rà độc lập bản kê và bộ chấm. Giữ C4 toàn phiên, pilot, tập kín và V9 mới ở trạng thái chưa nghiệm thu. Không phát lại AI.

## 31/12/2026 · Tích hợp 114 commit Vee cho Eval V2

Ghép `fix/agent-001-l11-latency` tại `70bfa39` với `develop` tại `6bbde50` trên `chore/agent-007-vee-dependencies`. Giữ đặc tả đã duyệt, lịch sử Vee và bằng chứng T007-8. Kiểm CI đúng cây tích hợp trước khi cập nhật develop. Đợt 1 chỉ dùng dữ liệu công khai và phép kiểm cục bộ. Không phát lại AI.

## 31/12/2026 · Agent 007 · Đã duyệt Eval V2 cho develop

Tích hợp riêng 9 tệp Markdown của [bản đã duyệt `eb4404d`](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/007-agent-evaluation/spec.md#eval-v2) từ `docs/agent-007-eval-v2` qua `docs/agent-007-eval-v2-integration` trên nền `develop` tại `34353cb`. [EV2-01–10](../../specs/agent/007-agent-evaluation/spec.md#eval-v2) · [H01–H16](../../specs/agent/007-agent-evaluation/quickstart.md#eval-v2) · [VT01–VT10](../../specs/agent/007-agent-evaluation/tasks.md#eval-v2). Giữ nguyên trạng thái 12 ô gốc trên `develop`. [T007-8 cùng bằng chứng trên nhánh Vee](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/specs/agent/007-agent-evaluation/tasks.md) chưa tích hợp mã vào đây. Các liên kết tới phần phụ thuộc ngoài `develop` ghim theo bản đã duyệt.

Trên nhánh Vee, đã kiểm `python -B scripts/reference.py` với 42 tệp gốc và `python -B specs/agent/validate_review.py` với 46 cặp schema, 1.471 dòng, 73 mã. Đối chiếu tại máy từ [CSV FA–FC](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/reports/vee-001-l11-timeline.csv) cho 26 TP, 1 FP, 1 FN, 26 TN, 36 đề xuất đúng, 52 lần giao đúng và P95 hạng 52 bằng 1.916,546 ms. V9 chưa có phép đo mới. M11 bản B đạt 18/18 tuần tự. Tải đồng thời là phép đo khác.

Tiếp theo làm phần cục bộ của VT01, VT02 và VT09. Quyền chạy FA–FC đã dùng hết. Không mở lại lô gián đoạn hay phát lại yêu cầu. Phép thử V9 mới cần cấp quyền và trần riêng. Nghiệm thu độc lập cần người giữ tập, hai người chấm và phân xử. Không đổi mặc định hoặc triển khai dịch vụ.

Kiểm bản tích hợp bằng `python -B scripts/reference.py`, `python -B specs/agent/validate_review.py`, biên dịch Python, build frontend và đối chiếu các liên kết, nội dung EV2, VT và H với bản đã duyệt. Không mở thêm phiên AI hoặc thay đổi mã ứng dụng.

## 30/12/2026 · L11 và tra lịch sử chia sẻ màn hình

[Báo cáo](../../reports/vee-001-l11-latency.md) · [Số đo FA–FC](../../reports/vee-001-l11-timeline.csv) · [T041–T056](../../specs/agent/001-agent-orchestration/context-v2/tasks.md). Nhánh `fix/agent-001-l11-latency` dựa trên `feature/agent-001-rag-pipeline` tại `bd9bf41`. Đợt thực nghiệm FA–FC dùng `911734e`, Gemini Embedding 2 và Gemini 3.5 Flash-Lite. Đã chốt 54/54, khớp 540 sự kiện RAG với 008. Precision và Recall từ chối cùng 26/27 (96,30%). P95 từ upload đến chốt 1,917 giây, 53/54 dưới 3 giây. Đúng 9/9 câu gần L11, 52/54 toàn đợt. Đạt ba ngưỡng trên tập mới, chưa qua RG08 do FA03 trả thẻ thiếu căn cứ.

- [V9 sau chấm](../../reports/vee-001-l11-read-only.csv) sửa FA03 và FC01 ngoại tuyến. Không đổi 489 quyết định còn lại, giữ 12 lượt dự phòng. Tám đợt đầy đủ và năm đợt gián đoạn được báo riêng. Không phát lại. Đã khớp 7.500 lượt gửi, loại thêm 4.126 phương án chưa phát. Sổ L11 gồm dự phòng là 84.651 micro-USD. Quyền phát một đợt đã dùng hết.
- Tính lại 20 CSV từ gốc kho bằng `python -B -m scripts.vee_l11_audit`. Thêm `--receipts` tại worktree có sổ riêng khi còn quyền. Bản xem chỉ đọc nằm ở `artifacts/vee-l11/Vee-L11.html` trong worktree Codex. Không đưa sổ, vector hay bản HTML cục bộ vào Git.
- Đã kiểm tại máy 1.423 ca ngữ cảnh, 82 ca backend trên PostgreSQL 15, build, 23 ca frontend và 11 ca trình duyệt trên Windows. Kiểm bảng tra cứu tại sáu độ rộng 320–1.440 px. Xem CI theo đúng SHA. Cần rà độc lập thay đổi danh sách kiểm thử theo D10 trước tích hợp. Chưa bật mặc định, chưa triển khai. Lần đánh giá mới cần quyền riêng, đặc biệt cho câu sau khi dừng, tải CPU cao và bộ kín hai người chấm của 007.

[CI lần đầu](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52756571932) qua G1–G3, G4 đạt 10/11. Ca Vee dùng kho đã duyệt hết thời gian chờ tab một trở về đăng nhập. Đã sửa [quản lý phiên](../../frontend/src/shared/workspace.ts) và bổ sung [kiểm thử hai tab](../../frontend/tests/vee-v2.mjs). Tại máy, cả hai chế độ kho đều qua. Kiểm thêm ba lượt lấy lại tiêu điểm giữa nhấn và nhả chuột và hai lượt đổi trang khi chờ đăng xuất. Mỗi lượt nhận đúng một phản hồi 204 và phiên cũ trả 401. Kiểm CI ở SHA mới trước khi tích hợp. Không gửi thêm dữ liệu cho Gemini.

[98 ca hồi quy T056](../../specs/agent/001-agent-orchestration/context-v2/tasks.md) kiểm riêng các câu hỏi vị trí và thao tác. Với đúng hai tệp kiểm mới đặt trên mã `b0865bf`, 38/98 đạt. Bản sửa đạt 98/98. Bản kê CI giữ 2.506 ca trước đó và thêm 98 ca G3. Đây là kiểm thử phần mềm. Không dùng thay số đo Gemini. Kiểm lại 491 hồ sơ với mạng bị chặn vẫn chỉ đổi FA03 và FC01 so với V8.

## 30/12/2026 · Vee V2 tra cứu Gemini trong hồ sơ mẫu

[Hồ sơ L01–L18](../../reports/vee-001-rag-pipeline.md) · [CSV](../../reports/vee-001-rag-pipeline.csv) · `feature/agent-001-rag-pipeline` từ `fix/agent-007-screen-evidence` tại `c601b22`. Agent 001 T038–T040 và 008 T024–T025 đã nối trên localhost. 18/18 hồ sơ chốt, 17/18 đúng nhãn, P95 tra cứu 2,193 giây, upload đến chốt 4,117 giây. Precision từ chối 6/7, Recall 6/6. L11 qua khi kiểm lại bộ lọc ngoại tuyến. Chưa đạt 007, chưa bật cho người dùng, chưa merge.

- Bản đầu thiếu đường dẫn RG02 trong bài kiểm tương thích CT08. Đã bổ sung đúng API và kiểm lại 52/52 ca G2 trên PostgreSQL cục bộ, giữ nguyên các ngưỡng và danh sách ca. Kiểm kết quả CI ở đầu nhánh.
- Từ gốc checkout dùng `python -B -m scripts.vee_owner_audit`. Máy giữ sổ tại worktree `artifacts/vee008` có thể thêm `--receipts` khi còn quyền. Bản đọc 008 cục bộ `artifacts/vee-bridge001/Vee-008.html` chỉ có số liệu và sự kiện đã lược. Không đưa dữ liệu thử, sổ hoặc bản đọc này lên kho.
- Không chạy lại lô đã đóng. Loại toàn bộ 6.010 lượt cũ, gồm 5.956 trước L và 54 lượt L, khi lập kế hoạch khác. Đợt kiểm tiếp cần dữ liệu mới, kinh phí riêng, hai người chấm độc lập và kiểm quyền theo hạn. Giữ P1, luật, PAUSE và EXPLAIN độc lập. Đối chiếu CI và duyệt D10 trước khi xét tích hợp nhánh.

## 29/12/2026 · Vee 007, chia sẻ màn hình và bước nối hồ sơ

[So sánh N đến Q](../../reports/vee-007-screen.md) · `fix/agent-007-screen-evidence` từ `feature/agent-007-evidence-gate` tại `152d0c0`. Q từ chối đúng 44/46 lượt không trả thẻ, phát hiện 44/45 câu thiếu căn cứ, trả đúng 70/72 câu có nguồn, P95 1,562 giây. Ba lỗi Q012, Q042, Q114 đã sửa ngoại tuyến. Giữ riêng kết quả chạy thật 114/117. Cần hai người chấm độc lập trước khi xét nghiệm thu. Chưa merge hay kích hoạt trên hồ sơ.

- Dùng `python -B -m scripts.vee_context.evidence007 --full` từ gốc kho để tính lại [CSV](../../reports/vee-007-evidence.csv). Trên worktree `artifacts/vee008`, thêm `--receipts` để đối chiếu sổ. Dùng `python -B -m scripts.vee_context.evidence007.screen_audit` để so bộ lọc ngoại tuyến. Bản xem cục bộ ở `artifacts/vee-guard007/Vee-007-evidence.zip` chỉ chứa dữ liệu thực hành. Không đưa bản này lên kho.
- Không phát lại 2.565 ca. Khi có lô mới phải loại 5.956 yêu cầu đã gửi, gồm 485 lượt trước nghiên cứu và 5.471 lượt của 21 lô. P081 là 429, chưa biết chi phí. 54 ca chưa gửi sau P081 đã hoàn tất, không còn lượt chờ. Mỗi lượt mới cần kế hoạch và hạn mức riêng.
- Đã kiểm bốn hồ sơ từ upload đến trace 008 cùng ba hồ sơ nhận 117 câu qua `context-preview`. Chưa có đường gọi RAG 007 từ hồ sơ. Bước nối đầu tiên là tách ý hỏi chỉ đọc, kiểm chủ hồ sơ, phiên bản, PAUSE và Q11 rồi kiểm nguồn, quyền và thời hạn trước khi gọi. Không dùng K35 để đoán giai đoạn. Giữ P1 và Rule độc lập.
- Danh mục CI bổ sung ba tệp, 432 ca. Giữ nguyên 1.725 ca đã khóa. D10 cần người duyệt độc lập cho thay đổi danh mục.

## 29/12/2026 · Vee 007, kiểm tra căn cứ trước khi trả lời

[So sánh M với V2 và các bộ lọc](../../reports/vee-007-evidence.md) · `feature/agent-007-evidence-gate` dựa trên `2b9b695`. Đã khóa 17 lô DEV_ONLY trong `artifacts/vee-guard007` ở worktree `artifacts/vee008`. Không phát lại 2.025 ca. Chạy `python -m scripts.vee_context.evidence007 --full` để đối chiếu [kết quả](../../reports/vee-007-evidence.csv) và [chi phí](../../reports/vee-007-usage.csv) mà không gọi AI. Thêm `--receipts` trên máy giữ sổ. Đợt sau phải loại cả 4.320 yêu cầu mới và 485 yêu cầu cũ. Tập M có Precision trả lời 100,0%, Recall 97,22%, P95 1,517 giây. Khi tính trên quyết định từ chối, Precision 95,74% và Recall 100,0%. Bộ lọc Z và M dùng cùng đề xuất trên M. Hai câu cần xử lý tiếp là M010 và M089. Chỉ đánh giá thay đổi bằng tập mới. Dùng trang chỉ đọc `http://127.0.0.1:8880/#mapping/errors` khi máy đang phục vụ. Tại worktree Codex có thể dùng `python -B artifacts/vee-guard007/server.py` nếu máy chủ đã dừng và còn thời hạn cấp quyền. Giữ V2 trên hồ sơ thật. Cần kho đủ quyền, bộ kín do hai người chấm, đối chiếu người xem và review D10 độc lập. Chưa mở C4 qua HTTP hay giao diện sản phẩm.

## 29/12/2026 · Agent 007 và RAG trên 108 câu mới

[Đối chiếu hai phép thử](../../reports/vee-007-paired.md) · `feature/agent-007-rag-comparison` tách từ `7d51262`. Đã khóa ba sổ trong `artifacts/vee-eval007`, 175 lượt mới gồm cả K0 dừng. Không phát lại. Kiểm CSV bằng `python -m scripts.vee_context.paired007`, thêm `--receipts` tại máy giữ sổ. G4a trả đủ và kịp 31/31 nhưng bỏ sót trước sinh 17/48. G3 đủ nguồn 23/24, trả sai 5/12 câu âm. Giữ V2. Thử tiếp bộ lọc từng ý trên nhóm khác. T007-1/2/3 còn chấm kín, quyền và đánh giá người xem. Chờ rà soát D10 độc lập.

## 29/12/2026 · Độ trễ Gemini và PAUSE

[Kết quả LT1–LT3](../../reports/vee-latency.md) · [Điều kiện trước khi thử với người xem](../../specs/agent/001-agent-orchestration/context-v2/latency.md). Nhánh `fix/agent-vee-latency` dựa trên `71bb37a`. Gemini thật 108 yêu cầu mới, đã đóng cả hai sổ. Không phát lại. G4a xác nhận 60/60, G4b 24/24. P95 tới localhost 906 và 785,1 ms. M11 16/18 trước sửa, A 17/18, B 18/18. [CI mã `72560b0`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52360823661) qua G1–G4, đã đối chiếu 1.367 mã. Giữ V2, C4 còn thiếu HTTP/UI, cần thẩm định nguồn, chấm kín 007, đánh giá ích lợi và review D10 độc lập. Chưa merge.

## 29/12/2026 · Ngữ cảnh, RAG và kiểm EXPLAIN

[Bằng chứng](../../reports/vee-grounding.md) trên `feature/agent-vee-grounding`, gốc `1846825`. M2 18 → 22/24 lần đầu trên tập mới. Phối hợp Lite cũ 34 → 35/36. Truy hồi đủ nguồn 2 → 8/8, nhưng G4a trong 3 giây vẫn 0/8. Không gửi lại. Tách C4 hợp đồng, M11 trượt 1/12, HOLDOUT 007 và rà soát CI độc lập. Giữ V2, xác nhận tay và quyền nguồn hiện tại. [CI tại `dc39249`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52346045572) qua G1–G4, đối chiếu 1.316/1.316 ca. Đã kiểm ENG03 của 004 và T005-R8-2 tại máy. Đã sửa lỗi V1 chọn sai thẻ khi đổi ứng dụng xem hóa đơn, 17/17 có thẻ, 7/7 ngoài phạm vi sau sửa. Đối chiếu CI theo SHA mới nhất.

## 28/12/2026 · Câu hỏi nối tiếp, M2 và Flash-Lite

[CI ở `2e9f94c`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52299460902) phát hiện lỗi CT07 khi hai người xuất hiện trong một câu. [Bản sửa](../../backend/tests/test_vee_followup_clauses.py) qua 30 ca mới và hai nhánh CT07 trên API. Chủ hồ sơ xác nhận thay đổi tiến độ vẫn giữ `AUTH` trực tiếp và `PAUSE` của R01. Bản kê hiện có 1.200 ca. Đối chiếu lượt CI cuối theo SHA trên nhánh. Điểm dev không đổi và không phát sinh lượt Gemini.

Nhánh `feature/agent-vee-follow-up` nối tiếp `87d114b`. [Đợt dev mới](../../reports/vee-followup-dev.md) đã đóng 72 lượt trên Free tier, không trùng 130 lượt trước. Trên cùng 36 trạng thái, Lite đạt 10 → 30 lượt đúng, M2 đạt 19 → 27. Phối hợp Lite mới với M2 đúng 32 lượt. M2 khôi phục cả 4 lượt bị lỗi hoặc bị loại, nhưng bác nhầm 2 câu xin hướng dẫn không dấu hỏi. Đã chốt mốc lần đầu ở `a8c0e6b`. Sau khi xem lỗi, [bản sửa](../../reports/vee-followup-dev.md#sau-khi-xem-loi) giữ 16/16 câu hỏi tiếp, đúng 34/36 lượt Lite kèm M2. Trên 40 câu mới chỉ cho M2, lần đầu đạt 37/40. Ba lỗi còn lại đã có ca hồi quy. Xem bằng `status`, `report` và `review` theo [hướng dẫn](../../specs/agent/001-agent-orchestration/context-v2/quickstart.md). Không gửi lại Gemini. Cần tập chưa mở để kiểm hai lỗi đọc nhầm loại lời kể và lý do dừng. Không dùng tập đã mở để tuyên bố nghiệm thu. Giữ xác nhận tay và chờ kiểm độc lập 007, D10.

## 28/12/2026 · C04–C05 đã gửi hết lượt, Flash-Lite xử lý 4 cặp cuối

Nhánh `feature/agent-vee-flash-lite` nối tiếp `c11987f` trên `feature/agent-vee-context-lab`. Chủ dự án chọn Gemini 3.5 Flash-Lite cho 16 lượt G1 chưa gửi. [Kết quả theo model](../../reports/vee-context-v2.md#flash-lite) ghi 15 phản hồi Lite trong hạn, 7 hợp lệ, 5 đúng. M2 đúng 4/16 trên cùng nhóm. Điểm yếu là 0/8 câu nhắc đúng. Hai lượt qua kiểm cùng trả `BLOCK / NONE`. Chưa có cặp hiểu đúng cả bốn lượt ở cả hai nhóm. Giữ xác nhận tay. Trước khi chỉnh prompt, chuẩn bị dev mới để phân biệt câu hỏi tiếp với yêu cầu sửa và kiểm riêng các điều kiện `UNSUPPORTED`, `BAD_CODE`. Không chỉnh trên đợt đã mở.

Nhánh `feature/agent-vee-context-lab` dựa trên `f1cd280` của P0. [T021–T032](../../specs/agent/001-agent-orchestration/context-v2/tasks.md) có [biên bản và số đo](../../reports/vee-context-v2.md). Các phần chính nằm ở `02eaf5b`, `3a66a7e` và `7786365`. C04 có 355 yêu cầu HTTPS, 24/24 nhánh đúng sau lệnh chuẩn, 0/12 cặp trọn vẹn ở M2 và 12/12 phép so P95 đạt trên `ctx-c05-measure-01`. C05 kiểm căn cứ từng ý và sáu nhóm thẻ. K0 Q1 sau ngưỡng có Dense 7/8, BM25 6/8 và RRF 2/8. Cùng ngưỡng K0, ba cách chia đều giữ 7/8 với Dense. So Q0 với Q1 trên cùng nhánh, BM25 thêm đúng hai và mất đúng hai. Trong 32 lượt G1 đầu có 5 phản hồi hợp lệ. Hai nhánh cùng một câu hỏi bị lẫn `NO_ELIGIBLE_TARGET` với `FOLLOW_UP`. Kiểm riêng trên dev mới. Xem riêng 48 lượt ở `artifacts/vee-context/review/conversation.csv` và 66 cấu hình ở `retrieval.csv` cùng thư mục, chỉ trên máy giữ biên nhận.

Đợt Free tier `ctx-c05-261228-a` đã nhận 62/62 vector Gemini Embedding 2 và gửi 52 lượt sinh trước khi chuyển 16 lượt cuối sang `ctx-c05-261228-a-lite`. Gemini 3.6 Flash có 8/52 phản hồi qua kiểm, 36 lượt hết giờ và 7 lỗi 503, 1 lỗi khác. Dấu điểm `bbce41744319`. Trần chi trả 0 USD. Không tính lượt thiếu biên nhận là sai nghĩa. Đã đối chiếu lại bằng cách chặn mạng và chấm từ sổ.

[Chấm tại máy](../../specs/agent/001-agent-orchestration/context-v2/quickstart.md) bằng `status` và `report` trong worktree có sổ. Phiên mẹ `done=false` do `G1_CONTINUED_IN_LITE`, phiên con đã kết thúc, đủ 68 lượt sinh và 62 lượt nhúng. Đã kiểm 130 yêu cầu duy nhất và 48 vị trí G1 không trùng. Không gỡ khóa hay chạy lại bất cứ lượt nào. Đã chặn mạng và đối chiếu ba dấu điểm `d9b71bfe78e7`, `bbce41744319` và `e88f2c185dd3`. Dấu 10 phiên cũ giữ nguyên. Giá và quyền đợt đầu có hạn đến 31/12/2026. Chỉ Free tier đã xác minh, chi trả tối đa 0 USD. [CI bản trước](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52253656244) đạt 969/969. Nhánh Lite giữ nguyên các mã cũ và thêm 19 ca. Đã qua riêng 88/88 C04–C05 và 10/10 tự kiểm CI.

Ở bản trước Lite, sau khi tách khởi tạo trình khách khỏi các lệnh đồng thời, localhost đạt 969/969 ca trong 1.454,21 giây, gồm 52 G2, 907 G3 và 10 G4. Đã đặt cảnh báo Pydantic từng xuất hiện thành lỗi và không gặp lại. Tập C04–C05 đạt 69/69, Node 23/23, TypeScript, Vite, Ruff, hợp đồng và 10/10 ca tự kiểm CI đều đạt. [CI trước khi chỉnh cách khởi tạo trình khách thử](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52249000131) đạt đủ 969 ca trên `e2868e7`. [D10](../../specs/operations/001-operations-acceptance/vee-ci.md) cần rà độc lập phần đổi danh sách, bộ chọn và workflow, đối chiếu artifact đúng SHA trước tích hợp. Tiếp theo cần tập dev mới cho câu nhắc, sửa hoặc rút, chủ thể, ca âm cùng giai đoạn và thời gian chờ dịch vụ. Chưa có tập nghiệm thu đã phân xử theo 007. Chưa kích hoạt AI trong sản phẩm, thay kho 005, deploy, ML/DL hay ASR/OCR.

## 28/12/2026 · Ngữ cảnh Vee V2 cho hồ sơ mẫu

Trên `feature/agent-vee-context-p0` từ `9ae13d4`, đã làm [T001–T020](../../specs/agent/001-agent-orchestration/context-v2/tasks.md) cho C01–C03. [Biên bản](../../reports/vee-context-p0.md) có kết quả cục bộ, P95 theo cấu hình và giới hạn. Mã `aeb3446` đạt 244/244 ca P0 và 24/24 nhánh CT trên hồ sơ mới, 22 qua HTTPS, 2 ở tầng hợp đồng. Lượt P95 gốc `ctx-p0-measure-01` đạt 10/12 và `ctx-p0-measure-02` trên mã mới đạt 12/12, cao nhất +4,516%. Đối chứng `ctx-p0-loop-01` đạt 12/12, cao nhất +4,486%. [Thử CT01](../../specs/agent/001-agent-orchestration/context-v2/quickstart.md) để thấy sửa khác rút. Cờ `VETRA_VEE_CONTEXT_V2` tắt mặc định, không chuyển phiên đã có.

Trước tích hợp cần rà độc lập phần bổ sung danh sách 900 ca và nhóm G4 theo [D10](../../specs/operations/001-operations-acceptance/vee-ci.md). Đối chiếu artifact CI đúng SHA với 52 ca G2, 838 ca G3 và 10 ca G4. Tại mốc P0, T021–T032, thử Gemini và nguồn mới còn mở. Không phát lại phiên AI cũ. Chưa đổi kho, deploy, ML/DL hay ASR/OCR.

## 27/12/2026 · Ngữ cảnh nhiều lượt trong Orchestrator 001, chờ duyệt

[Đọc C01–C05](../../specs/agent/001-agent-orchestration/context-v2/spec.md) và [hồ sơ chia sẻ màn hình](../../specs/agent/001-agent-orchestration/context-v2/quickstart.md). Nhánh `feature/agent-vee-context-v2` dựa trên `feature/agent-vee-v1-retrieval` tại `3609f70`. Chưa code, không đổi OpenAPI hoặc kho đang dùng, không gọi Gemini, không chạy lại phiên AI. Kiểm tĩnh đạt 42 tệp tham chiếu, 46 cặp schema, 1.471 dòng, 73 chỉ số. Đối chiếu tài liệu đủ 15 yêu cầu, 8 tiêu chí, 32 công việc và 12 cặp minh họa. Đây chưa phải kết quả đo các ca mới.

Chờ chủ dự án duyệt. Sau đó làm [P0 theo thứ tự T001–T020](../../specs/agent/001-agent-orchestration/context-v2/tasks.md) trong 001, giữ P1 kỹ thuật, 003 và PAUSE. [Phòng thử Gemini 3.6 Flash và Embedding 2](../../specs/agent/001-agent-orchestration/context-v2/contracts/rag-gemini.md) cần dữ liệu tổng hợp có quyền và hạn mức. Chỉ tiếp tục phần chưa gửi, giữ nguyên kết quả đã có.

## 27/12/2026 · G4 trên nhánh hướng dẫn V1

[CI `78cde88`](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52072766837) trượt 2 ca trình duyệt. Đã bổ sung [điều kiện chờ và định vị lỗi](../../specs/agent/review-rag-llm-ci.md#g4-trên-nhánh-hướng-dẫn-v1) trên cùng nhánh. Đạt 10/10 tự kiểm CI, Ruff và cú pháp Node. Xem artifact đúng SHA sau push. Giữ kết quả từng lượt, không chạy lại phiên cũ. Không đổi chỉ số V1 hoặc quyền phát hành.

## 27/12/2026 · Hướng dẫn V1 trên máy

[Đọc báo cáo, lệnh mở và kết quả theo câu](../../reports/vee-v1.md) rồi [điều kiện còn thiếu](../../specs/agent/007-agent-evaluation/spec.md#đánh-giá-hướng-dẫn-v1). Nhánh `feature/agent-vee-v1-retrieval` từ `b4de1e2`. Đã đo một lần từng tập `pilot01`, `choose01`, `transfer01`, `live01`, `audit01`, `scope01` và `short01`. Không chạy lại các phiên đã xong. Kiểm số liệu bằng `report verify`, `coverage verify` và `short verify` trong `scripts.vee_v1`. Không lưu khóa, cache hoặc vector trong Git.

Bản 1.2 tại `63649d6` đúng 69/70 và từ chối 22/24. Sau sửa, `ec59bb5` đúng 68/70 và từ chối 28/30 trên tập ngắn mới. Các lỗi sau lần đo ngắn đã có kiểm thử riêng. Đã qua 66 kiểm thử V1. Giao diện thử tại `http://127.0.0.1:8791/`, 70 mục, 51 nguồn bắt buộc và 11 tài liệu đọc thêm. Người dùng nhập tự do tại máy. Bản ghi Gemini chỉ đọc, không tạo lại yêu cầu.

Giữ thử nghiệm tách khỏi hồ sơ và không tự mở quyền TEST_R8. Chưa có căn cứ đóng OR-T4 hoặc M005–M007 trên mẫu độc lập. Việc tiếp là câu hỏi có quyền, phân nhóm theo nguồn và hai người chấm độc lập. Không thêm dịch vụ giám sát, deploy, ML/DL hoặc ASR/OCR.

## 27/12/2026 · Tổng hợp thực nghiệm Gemini và phạm vi Vee

[Đọc đặc tả 007](../../specs/agent/007-agent-evaluation/spec.md#vee-và-gemini) rồi [bảng 132 dòng](../../reports/vee-gemini.csv). Nhánh `docs/agent-vee-gemini-results` từ `b98a447` chỉ sửa tài liệu và thêm số đo edu03 đã lưu. Ba lượt có 36/48 câu qua kiểm nguồn, 9/16 câu qua cả ba lần. P95 đầu cuối hai lượt trực tiếp tăng từ 2,88 lên 5,05 giây. Ưu tiên đề xuất là xác định lỗi K07, so với lời cục bộ và kiểm truy hồi khi có nhiều nguồn khả dụng. Chưa nối Gemini vào hồ sơ, chưa đóng OR-T4. Không gửi TEST_R8 hoặc dữ liệu người dùng.

[CI trên 660ea36](../../specs/agent/review-rag-llm-ci.md#kết-quả-ci-của-bản-tổng-hợp) đã xong ba lượt cùng danh mục. Mỗi lượt đạt 655/656 và trượt một ca trình duyệt G4. Chỉ dùng lại bằng chứng đã lưu theo yêu cầu của chủ dự án. Không chạy lại các lượt đã hoàn tất. Bản cập nhật kết quả CI giữ cục bộ vì đẩy nhánh sẽ kích hoạt workflow mới.

## 27/12/2026 · Vee m20 và chuyển ưu tiên sang Gemini

[24 ca localhost và giới hạn](../../reports/vee-auto-miss.md) · Đã duyệt D01–D10. Theo yêu cầu mới, dừng mở rộng checklist, monitoring và giả lập. [Demo và hai lượt đo Gemini](../../reports/vee-gemini.md) đã chạy. Giữ kết quả riêng với các phép kiểm giả lập. Không gửi TEST_R8 ra ngoài. Tránh đưa khóa, log hoặc vector vào Git.

## 27/12/2026 · Vee V2 · Giám sát trong Orchestrator 001

Nhánh `docs/agent-001-vee-supervision` từ `docs/agent-vee-rag-llm-ci@8224418`. Chủ dự án chốt giữ một Orchestrator, không tách Supervisor. Đọc [bốn bước và ví dụ D2](../../specs/agent/001-agent-orchestration/implementation-review.md) rồi [phiếu D08–D10](../../specs/agent/review-rag-llm-ci.md). Chi tiết D01–D10 chờ review, nhất là thứ tự xử lý nhiều lỗi, hạn nhận kết quả và bằng chứng thiếu trên 008. Sau khi chốt chi tiết mới triển khai OR-T1. Không mở nhóm task mới.

Kiểm tài liệu bằng `python -B scripts/reference.py`, `python -B specs/agent/validate_review.py` và `git diff --check`. Đạt 42 tệp gốc, 46 cặp schema, 1.471 dòng và 73 chỉ số. Đã đối chiếu 18 yêu cầu với 12 task D08–D10. Giữ nguyên 28 nhóm OR-A và đáp án 24 ca NOT_RUN. Chưa sửa runtime, CI, DB hoặc UI. Deploy, ML/DL và ASR/OCR để sau.

## 26/12/2026 · Vee V2 · RAG, LLM và CI chờ chốt

Nhánh `docs/agent-vee-rag-llm-ci` dựa trên `docs/agent-001-vee-review@87b51eb`. Đọc [D01–D07](../../specs/agent/review-vee-v2.md) và [D08–D10](../../specs/agent/review-rag-llm-ci.md). Phạm vi OR-T1–OR-T4 đã duyệt, chi tiết và ba phần bổ sung đang review. Có 18 yêu cầu, 12 đầu việc chờ và ma trận nối vào 28 nhóm gốc. Chưa thay chương trình, workflow hoặc dữ liệu.

Kiểm tĩnh bằng `python -B scripts/reference.py` và `python -B specs/agent/validate_review.py` trên bản specs. Kết quả 42 tệp gốc, 46 cặp schema, 1.471 dòng, 73 chỉ số. [24 ca](../../specs/agent/001-agent-orchestration/review-24.md) còn NOT_RUN. Bước sau khi chủ dự án chốt là khóa bản chuẩn và môi trường thử theo OR-T1. Giữ deploy, ML/DL và ASR/OCR ngoài đợt này.

## 24/12/2026 · Vee V2 · Chờ chốt trước khi viết mã

Nhánh `docs/agent-001-vee-review` từ `develop@34353cb`. Đã duyệt phạm vi OR-T1–OR-T4. Đọc [phiếu D01–D07](../../specs/agent/review-vee-v2.md) và [24 ca](../../specs/agent/001-agent-orchestration/review-24.md) trước khi thực hiện. Đợt này chỉ cập nhật Markdown. Chưa triển khai AUTO_MISS, chưa chạy 24 ca, chưa thu dữ liệu thật hoặc gọi nhà cung cấp. Không merge trước khi chốt. Sau chốt xử lý OR-T1, OR-T2, OR-T3 cùng FX-T1–T3 rồi OR-T4. Loại trừ deploy, ML/DL và ASR/OCR.

## 24/12/2026 · Agent 008 · M11 sau tối ưu PAUSE

Nhánh `fix/agent-008-pause-latency` từ `develop@f53dbb2`. [Phân tích và 12 phép so](../../reports/vee-pause-stability.md) · [Cách đo lại](../../specs/agent/008-vee-monitoring/quickstart.md#kiểm-độ-ổn-định-m11-sau-t023). Đã đạt 12/12 phép so trên localhost, 79 ca hồi quy và 3 ca kiểm cách tính. Mỗi yêu cầu dùng một kết nối trước phản hồi. Trong ba vòng kết nối mới, mức tăng cao nhất của Shadow là 1,09%, của ghi quan sát là 1,06%. Với pool, cần để ý biến động khi thời gian nền thấp. Vòng sát ngưỡng nhất tăng 8,41%. Chưa chuyển mốc. Trước thí điểm vẫn cần phản hồi đọc 7/7 và nghiệm thu tải đồng thời. Không bật ML/DL, ASR/OCR hoặc nhà cung cấp.

## 24/12/2026 · Agent 008 T018–T023

Nhánh `feature/agent-008-vee-completion` từ `develop@327d091`. [M01–M11, SC-01–06 và P95](../../reports/vee-monitoring.md) · [Chạy lại](../../specs/agent/008-vee-monitoring/quickstart.md). Tóm tắt độc lập với 200 mốc, Việt hóa lý do, độ phủ và chế độ lịch sử, đo PAUSE đầu và từng bước. Giữ m19, v4.4, ops-v2. Không bật mô hình hay nhà cung cấp. Trước thí điểm cần kiểm lại độ ổn định P95 với kết nối mới và lấy kết quả đọc 7/7 của người duyệt.


## 24/12/2026 · Agent 008 đã nối trace và tổng quan Vee

M01 và [specs](../../specs/agent/008-vee-monitoring/spec.md) đã duyệt. Nhánh `feature/agent-008-vee-ops` từ `develop@05e4d62`. [Biên bản localhost](../../reports/vee-monitoring.md) · [Phiếu bảy câu](../../specs/agent/008-vee-monitoring/quickstart.md). Dùng m19 trên schema thử riêng, ops-v3 cho operator. Giữ mặc định v4.4 và ops-v2. Chủ dự án đã duyệt M01 và cho phép công bố lên GitHub. [CI Agent 008](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/51530361168) đạt. Nhánh `fix/frontend-008-typography` từ `b86e3eb` cập nhật cách ngắt dòng, kiểu chữ và ảnh mẫu. Khi đổi nội dung các thẻ, chạy lại kiểm giao diện cho cả phần mở rộng. Chưa mở rộng sang dữ kiện thật, AUTO_MISS, nhà cung cấp, ML/DL, ASR/OCR hay phát hành.

## 24/12/2026 · Vee · Agent 002 N1–N3

Nhánh `feature/agent-002-ml0` từ develop `f9b21e0`. [Kết quả M002](../../reports/vee-ml0-dev.md) · [Bảng 73 mã](../../specs/agent/metric-review.md) · [Chạy thử](../../backend/app/vee/README.md). Lời nhập qua CLI cục bộ, chat chỉ đề cử câu hỏi. API tiếp tục giới hạn theo nguồn đã duyệt. Kiểm N1–N3 đạt trên mẫu, gồm 30/30 dương, 50/50 cực tính, hành động đúng 45/45 và 100/100. Không có cuộc gọi sinh ở 002 hoặc thay đổi P1 khi sửa và rút. 298 kiểm thử Vee qua, cùng Ruff, 46 cặp schema, 42 tệp gốc, compileall training và build frontend.

Tiếp theo khóa bộ kiểm độc lập theo T007-1 và T007-R8-1/2. Rà khác biệt APP ở sáu câu cũ trước khi dùng EE1, kiểm nguồn thật và độ phủ. Chưa bật ASR/OCR mới, chưa dùng bằng chứng phát triển để phát hành. Giữ nguyên checklist duyệt và phiếu NOT_RUN.

## 23/12/2026 · Vee · M001-04 đạt trên mẫu

Đã tích hợp `docs/agent-metric-review` vào develop tại `e31c518`. Nhánh `fix/agent-001-early-pause` từ mốc này hoàn tất [T001-5/6](../../specs/agent/001-agent-orchestration/tasks.md#or-a01). [Báo cáo và phiếu đo](../../reports/vee-early-pause.md) · [Tổng quan 73 mã](../../specs/agent/metric-review.md). Trả PAUSE trước, tra thẻ trên bản ghim bằng GET bổ sung. Khi cập nhật client, dùng hai hợp đồng OpenAPI mới và giữ đường đọc không chờ kho.

P95 Shadow so với V2 tăng 4,82% khi kết nối mới, giảm 6,76% khi dùng lại, 160 cặp mỗi loại. Đọc lại với cờ EXPLAIN giả lập tăng 3,64% trên 100 cặp. Đều dưới trần tăng 10%. Hồi quy Vee, HTTP nền và hợp đồng đạt 327 ca, ba phép đo tách riêng đều đã chạy đạt. Pydantic cảnh báo alias source_id ở ca EXPLAIN, không làm hỏng kiểm thử. Ca mới phát PAUSE từ câu trả lời được kiểm riêng. Chromium qua HTTPS 2/2, node 23/23, npm test, build, Ruff, 42 tệp gốc và kiểm tĩnh 46 schema qua. Chưa có đo ngoài mẫu.

Tiếp theo N1–N3 của 002, kiểm quyền ở 005 và T007-1 cùng T007-R8-1/2. Không dùng kết quả cục bộ để đóng những phần này. Không đổi cấu hình máy chủ đang chạy, cơ sở dữ liệu thật hay ngưỡng.

## 23/12/2026 · Vee 001–007 · Rà metric

Nhánh `docs/agent-metric-review` từ `origin/develop` tại `7f09551`. [Bảng 73 mã](../../specs/agent/metric-review.md) ghi 13 đạt trên mẫu, 1 chưa đạt, 29 một phần và 30 thiếu phép đo. T007-4 chỉ hoàn thành trên bộ phát triển. Đã phát lại hai lần cùng kết quả, 223/223 kiểm thử liên quan đạt, 46 cặp schema và 1.471 dòng kiểm tĩnh qua, 42 tệp gốc khớp. Không sửa mã chạy, dữ liệu, ngưỡng hoặc phiếu mẫu.

Ưu tiên [T001-5/6](../../specs/agent/001-agent-orchestration/tasks.md#or-a01). Ngoài bộ hồi quy, ca HTTP giữ kho 500 ms tái hiện PAUSE bị chậm hai lần khi P1 chờ dù số P95 đã lưu đạt trần. [Tái hiện và sáu ca K35](../../specs/agent/007-agent-evaluation/local-regression.md#pause-kb) · [Việc cần duyệt ở 007](../../specs/agent/007-agent-evaluation/tasks.md). Chưa mở tập kín, gọi nhà cung cấp hay phát hành.

## Vee · Agent 007 trên bộ ngữ cảnh có nhãn

Nhánh `test/agent-007-labeled-context` từ `develop` tại `4ec251e`. [Báo cáo và ngưỡng](../../reports/vee-007-labeled-context.md). T007-4 chạy 33 ca qua phiên Vee. Khớp 33/33 câu hỏi hoặc im lặng, 33/33 hành động và 8/8 thẻ chính. Kiểm riêng 20 cặp R7/R8 và 100 ca đối chứng mức cảnh báo. Có manifest đầu vào, kết quả từng ca và 223 bài hồi quy đạt. Cần phiếu chấm người xem và tập độc lập cho các chỉ số còn mở của 007.

## Vee V2 · Chọn câu hỏi theo thẻ có thể dùng

Nhánh `fix/agent-004-kb-question-gates` từ `develop` tại `2948279`. [Biên bản kiểm Agent 004 và 005](../../reports/vee-question-card-gates.md). API mở phiên và nhận câu trả lời nay dùng bộ chọn KB mẫu trên bản ghim. Q16/Q17/Q19 chỉ phát khi có đáp án có thể đổi thẻ chính. Kiểm cả trường hợp rút K18 sau khi mở Q19, từ chối lượt trả lời cũ và vẫn cho tự mở Q07. M004-06 đạt 6/6 trên mẫu R7 và R8. Không dùng điểm này thay cho M004-02 đo người xem. ASR/OCR và ML/DL thật vẫn theo mốc riêng.

## Vee V2 · Ngữ cảnh và nghiệm thu Agent 005

Nhánh `test/agent-005-context-metrics` từ `develop` tại `0986d67`. [Biên bản theo M005 và tổng quan 73 chỉ số](../../reports/vee-kb-context.md). Đối chiếu 20 cặp cùng đầu vào và chạy 126/126 ca qua bộ chọn dùng chung với API. Bốn tình huống không có thẻ trên R8 đều giữ đúng trạng thái. R8 đạt 19/19 thẻ đúng và 16/16 ca đủ điều kiện trả đúng thẻ. Thêm ca Q07, Q11 và đổi bản/thu hồi chéo bản trên luồng phát hành K35/K39. Các hồ sơ mẫu và bản kiểm cục bộ dùng dữ liệu dựng.

Tiếp theo dùng biên bản để theo dõi phép đo còn mở. Giữ tách đánh giá độc lập, nghiệm thu nguồn và quyền thật, hàng thiếu tri thức, ML/DL và ASR/OCR. Không dùng phép đo mẫu làm điều kiện bật phát hành thật.

## Vee V2 · Bàn phím và phục hồi thao tác

Nhánh `fix/frontend-007-vee-keyboard` từ `develop` tại `8c7ae82`. Đã kiểm phần giao diện của Agent 004 T004-2 và Frontend 007 SC-03/04 với hai hồ sơ mẫu. Dùng Tab, phím mũi tên, Space và Enter ở 360 px và desktop. Tái hiện ba lỗi focus khi gửi gián đoạn, hủy sửa hoặc đọc thẻ chậm. Bản sửa chuyển focus đến nút thử lại hoặc tải trạng thái, đưa focus vào nhóm đáp án khi sửa và trả về nút Sửa khi hủy. Thao tác ghi được ưu tiên hơn lượt đọc nền.

| Thao tác | Gián đoạn đã kiểm | Trạng thái sau thử lại |
|---|---|---|
| Bỏ qua Q14 | Trước khi máy chủ ghi | Đóng câu, giữ số câu đã phát, không lưu lựa chọn |
| Sửa Q11 | Sau khi máy chủ ghi | Lưu lựa chọn mới, K39 về K35, P1 giữ 79% |
| Rút Q15 | Trước khi máy chủ ghi | Xóa dữ kiện Q15 khỏi hướng dẫn, giữ câu Q07 độc lập |
| Dừng hỏi | Sau khi máy chủ ghi | Hiện đã dừng, không mở thêm câu chủ động |
| Chốt | Sau khi máy chủ ghi | Hiện đã chốt và đọc lại đúng sau khi tải trang |

[Bộ kiểm Chromium](../../frontend/tests/vee-v2.mjs) dùng PostgreSQL thử và chạy với cả KB mô phỏng lẫn KB có quyền. Năm thao tác dùng cùng nội dung và khóa chống trùng khi thử lại. Đã kiểm focus, nhãn nút và liên kết mô tả lỗi qua giao diện. Lượt này nghiệm thu lỗi giao diện và cây trợ năng. Phần đọc toàn bộ lựa chọn qua trình đọc màn hình và phép đo trên tập độc lập còn mở.

## Vee V2 · Khôi phục thao tác sau gián đoạn mạng

Nhánh `fix/frontend-007-vee-recovery` từ `develop` tại `7e7a942`. Đã kiểm các luồng [Frontend 007, SC-02 đến SC-05](../../specs/frontend/007-vee-v2-session/spec.md#tiêu-chí-nghiệm-thu) trên hồ sơ mẫu. Khi mất mạng lúc gửi Q15 rồi quay lại tab, giữ yêu cầu trong bộ nhớ trang, kiểm lại quyền và cho thử lại với cùng dữ liệu và khóa chống trùng. Phần kỹ thuật vẫn xem được khi Vee gián đoạn. Khi máy chủ từ chối quyền, bỏ thao tác đang chờ và ẩn hồ sơ.

Đối chiếu ở 360 px và desktop bằng Chromium. Ca 01 lưu đúng một Q15, chuyển K35 → K39 → K35 khi trả lời rồi rút Q11, giữ P1 79% và đọc lại sau chốt. Ca 03 hiện PAUSE với 0 câu hỏi chủ động. [Kiểm thử trình duyệt](../../frontend/tests/vee-v2.mjs) bao gồm mất kết nối trước khi ghi và mất phản hồi sau khi ghi.

Tiếp theo, nghiệm thu Question Bank 004 trên bàn phím và trình đọc màn hình thực tế, rồi lập bảng đối chiếu nguồn, quyền, bản phát hành và thu hồi cho từng nhóm KB trong 005. Tách kết quả mẫu với nhóm phát hành. Phần tự diễn giải khi KB thiếu thẻ thuộc OR-T1–T4 và FX-T1–T3, đang chờ duyệt thiết kế sau bản Shadow và pilot đã duyệt.

## 23/12/2026 · Vee Shadow đã bật trên localhost

Nhánh `docs/agent-001-shadow-local`, mã chạy từ develop `a377441`. [Biên bản m18 và hai phiên chốt](../../reports/vee-shadow-local-m18.md). Đã kiểm sao lưu, nâng public của vetra_test và vetra từ m15 lên m18 và so lại 73 bảng cũ. Trang mẫu https://localhost:8443/#mau dùng V2, TEST_R8, Shadow và fixture. Cờ chỉ đặt cho tiến trình. Nếu khởi động lại, đặt thêm VETRA_WEB_ORIGIN=https://localhost:8443 và VETRA_VEE_V2_SAMPLE_KB=1 cùng [cờ mẫu và Shadow](../../backend/app/vee/README.md#risk-policy-v10-trên-localhost), chạy backend.serve từ bản đã build. Kiểm cổng trước khi chạy. Hai hồ sơ có hạn lưu đến 30/12/2026. Giữ đánh giá độc lập và ML/DL ở mốc sau.

## 23/12/2026 · Vee M001-04 sau tối ưu

`fix/agent-001-risk-p95` từ `feature/agent-001-risk-shadow` (7e6a672), đích tích hợp `develop`. [Kết quả và cách kiểm](../../reports/vee-risk-p95.md) · [Phiếu 007](../../reports/vee-risk-p95-scorecard.json) · [Số đo từng cặp](../../reports/vee-risk-p95.csv). Cổng phục hồi vẫn riêng, xác thực và xử lý Vee dùng chung giao dịch. Từ ba lần lấy kết nối xuống hai trước khi trả lời. Kiểm lại quyền riêng trong tác vụ nền.

Cả hai cấu hình đạt ngưỡng M001-04 trên 160 cặp mỗi nhóm. P95 mở mới −1,74%, dùng pool +1,09%. RP01–36 đạt, P95 bộ tính trong tác vụ nền 0,022 ms, 189 bài hồi quy đạt. Không nâng public schema, mặc định tắt Shadow. Chưa chạy đánh giá độc lập hay thay đổi ML/DL. Chưa đo tải nhiều người hoặc kho ngoài tiến trình.

## 23/12/2026 · Vee Shadow v1.0 · OR-A26

Nhánh `feature/agent-001-risk-shadow` từ `docs/agent-orchestrator-review` tại e39f876. [Biên bản](../../reports/vee-risk-shadow.md) · [Phiếu 007](../../reports/vee-risk-scorecard.json) · [Cách chạy trên mẫu](../../backend/app/vee/README.md#risk-policy-v10-trên-localhost). Không merge develop. Cờ mặc định tắt. Chỉ thử m18 bằng schema riêng của pytest, không nâng public schema.

RP đạt 34 ca HTTP có nhãn mẫu và 2 ca hợp đồng. H01–H12 kiểm ở lõi và API. P95 tính điểm trong tác vụ là 0,020 ms trên 57 lần. P95 đến PAUSE trong 100 cặp dùng pool đạt trần, nhóm 40 cặp NullPool vượt trần. Kiểm thêm độ trễ trước khi mở rộng. M001-06–08 chờ đánh giá độc lập. Không đổi ML/DL, EXPLAIN hoặc triển khai AUTO_MISS.

## 23/12/2026 · Risk Policy v1.0 đã duyệt công thức

Tiếp tục docs/agent-orchestrator-review từ 03da21d. [Risk Score 70/30](../../specs/agent/001-agent-orchestration/risk-score.md) và [Orchestrator](../../specs/agent/001-agent-orchestration/orchestrator.md) đã ghi chế độ Shadow, nhãn mức do 003 chọn và tám chỉ số M001-05–12. Chờ xem bản đặc tả trước khi nối vào ứng dụng. Chưa merge develop.

Kiểm tài liệu đạt 36 ca RP, 14 luật, 6 điểm biên, 11 đối chứng âm và dải B0–B3. Bộ tổng hợp đạt 46 cặp schema, 1.471 dòng và 73 mã chỉ số. Đối chiếu 12 đáp án H và liên kết, kiểm 42 tệp gốc, compileall training và build frontend đạt. Kiểm tích hợp H01–12, độ trễ và đánh giá độc lập vẫn chờ.

## 23/12/2026 · Đối chiếu FIN19 và thang hậu quả của Vetra

Tiếp tục docs/agent-orchestrator-review từ 4736492. [Đề xuất hậu quả](../../specs/agent/001-agent-orchestration/risk-score.md) dẫn mã FIN19 d6c4926f, bổ sung H01–H12 cho OR-A26. Chờ duyệt thử ngoại tuyến. Kiểm tĩnh tham chiếu FIN19, 12 ca mới, 24 ca cũ, 14 luật, 45 cặp schema cùng 1.427 dòng, 42 tệp gốc, compileall và build frontend đạt. Chưa có kết quả thử điểm trên dữ liệu thật hoặc thẩm định trọng số cho Vetra.

## 23/12/2026 · Orchestrator và EXPLAIN lần 3 chờ duyệt

Nhánh docs/agent-orchestrator-review tiếp tục sau 7af583c. [Orchestrator](../../specs/agent/001-agent-orchestration/orchestrator.md), [EXPLAIN có căn cứ](../../specs/agent/006-agent-response-templates/explain.md), [24 ca theo nhóm](../../specs/agent/001-agent-orchestration/scenarios.md) và [nghiên cứu điểm cảnh báo](../../specs/agent/001-agent-orchestration/risk-score.md). Đề xuất thử FLEX_V1 bằng phản hồi dựng sẵn. Chờ duyệt trước OR-T1–4, FX-T1–3 và tích hợp develop.

Đã kiểm tĩnh 45 cặp schema và 1.427 dòng hiện hành. Đối chiếu 24 ví dụ với bảng 14 luật, 8 khối JSON, 17 yêu cầu mới, 7 nhóm việc và 28 nhóm nghiệm thu. Kiểm 42 tệp gốc, compileall và build frontend đạt. Chưa chạy nghiệm thu phiên bản mới, thử mô hình thật hoặc hiệu chuẩn điểm hành vi.

## 23/12/2026 · Agent 001 · Orchestrator lần 2 chờ duyệt

Tiếp tục nhánh docs/agent-orchestrator-review từ 3b3f261. [Đề xuất mới](../../specs/agent/001-agent-orchestration/orchestrator.md) xét tự động ngay khi đủ căn cứ trước khi chốt. [Hợp đồng và 22 ca](../../specs/agent/001-agent-orchestration/contracts/orchestrator-local.md) có đối chứng K35 và kho thiếu thẻ. Kiểm tĩnh đạt 45 cặp schema, 1.427 dòng mẫu, bốn khối JSON minh họa và liên kết từ 10 yêu cầu đến 22 ca. Kiểm 42 tệp gốc, compileall training và build frontend đạt. Chờ chủ dự án duyệt trước OR-T1–T4 và tích hợp develop. Các ca OR-A chưa chạy trên ứng dụng.

## 22/12/2026 · Agent 001 · Đặc tả Orchestrator cần duyệt

Nhánh docs/agent-orchestrator-review dựa trên biên bản EXPLAIN e6a5d7b. [Đặc tả Orchestrator](../../specs/agent/001-agent-orchestration/orchestrator.md) có OR-01–10, ví dụ người dùng và bốn nhóm việc. [Hợp đồng và ma trận](../../specs/agent/001-agent-orchestration/contracts/orchestrator-local.md) ghi 12 ca cần chạy sau khi duyệt. Phần mới là tài liệu đề xuất. Tiếp tục một Vee với fixture local.

## 22/12/2026 · Agent 001 và 006 · Nghiệm thu EXPLAIN local

Nhánh test/agent-explain-acceptance từ develop c88ce06. Đã đối chiếu EX-01 đến EX-14. Bộ tổng hợp có 48 ca đạt trên hai lượt, Chromium đạt bốn ca. Ở cùng fixture, P95 phản hồi hành động VERIFY là 229,529 ms với V2 và 229,252 ms khi bật EXPLAIN. P95 backend hoàn tất EXPLAIN là 2.710,393 ms. HINT trước khi chốt, MFI-01, SKIP cấp luồng và hạn mức tiền thật được ghi phạm vi hợp đồng. [Biên bản và cách chạy](../../reports/vee-explain-acceptance.md).

## 22/12/2026 · Agent 001 và 006 · EXPLAIN trên localhost

Nhánh feature/agent-001-006-explain-local từ bản duyệt edf22ac và preview KB địa phương ab8da45. Preview https://localhost:8446/#mau dùng schema thử m17. Fixture 01 + Thanh toán + Q10 CONFIRMED mở nhánh EXPLAIN khi chốt lần đầu. Chromium đã kiểm thành công, sai căn cứ, timeout và thu hồi sau chốt, giữ R06 và P1 79%. [Bằng chứng và cách đo](../../reports/vee-explain-local.md).

## 22/12/2026 · Agent 001 và 006 · Dự thảo EXPLAIN

Nhánh docs/agent-vee-explain từ develop 7d0f6dc. Đã viết [phiếu duyệt EXPLAIN](../../specs/agent/review-explain.md), với cổng ở lần chốt đầu, lời dẫn V2 hiện trước, mã câu kèm căn cứ và 14 nhóm nghiệm thu. Phạm vi đề xuất chỉ giả lập local, còn chờ duyệt trước khi triển khai. Đánh giá độc lập và ML/DL theo mốc riêng.

## 22/12/2026 · Agent 005 · Chạy thử local với link đối chiếu

Nhánh feature/agent-005-local-references từ develop 7d0f6dc. Local dùng lời hướng dẫn Vetra viết và link HTTPS ghi sẵn trong TEST_R8. Preview ở https://localhost:8443/ dùng m15. Q15 → K35, Q11 → K39, 6/6 link đúng. 18 ca hồi quy đạt. Thu hồi thử trên schema riêng làm ẩn thẻ và link, giữ R08 và P1 mẫu 79%. [Đặc tả và nghiệm thu](../../specs/agent/005-agent-knowledge-base/sample-integration.md).

## 22/12/2026 · Agent 005 · Phát hành nhóm thẻ có quyền

Nhóm đầu K35/K39 dùng luồng editor → reviewer → publisher với m16, biên nhận từng nguồn và pin theo phiên. Ca API và trình duyệt kiểm Q15, Q11, quyền theo hồ sơ, thu hồi trên phiên đã chốt và quay lui. Quyền thật cần đối chiếu chứng từ cho D02, D03, US02 và US06 rồi phê duyệt bằng tài khoản đúng vai trò. Cờ mặc định tắt. [Hợp đồng và bộ kiểm](../../specs/agent/005-agent-knowledge-base/authorized-release.md).

## 22/12/2026 · Vee V2 · Tự bổ sung và sửa dữ kiện

Nhánh `feature/agent-vee-local-session-and-evaluation` từ develop `4a7e1f6`. Vee cho tự mở Q07 và Q11, sửa lựa chọn của lần phát đã lưu, rút dữ kiện phụ thuộc và giữ P1. Q07 hướng dẫn theo nguồn còn truy cập được. Q11 gắn thao tác và cập nhật lời dẫn/thẻ sau khi thực hiện. Ví dụ Q15 Có dùng K35, Q11 xác nhận đã chia sẻ chuyển K39, sửa lại tiến độ về chưa bắt đầu khôi phục K35. Tự mở hai câu này không tính thêm vào ngân sách.

[Bằng chứng đối chứng](../../specs/agent/007-agent-evaluation/local-regression.md) ghi 100 ca chính sách, 33 ca hỏi và 20 cặp tri thức. QB-B, chấm mù thật và số đo thực nghiệm vẫn mở. [Phiếu cần duyệt](https://github.com/LeGiaHung29805/VetraDeepfake/blob/docs/agent-vee-next-review/specs/agent/review-next.md) tách ba quyết định về phát hành tri thức, EXPLAIN và đội đánh giá. Phạm vi lượt này giữ ML/DL và luồng phân tích thật.

## 22/12/2026 · Agent 005 · K35 trên preview Vee V2

Nhánh `feature/agent-005-vee-sample-kb` từ develop `93d64b3`. Preview chạy tại https://localhost:8443/ với cả hai cờ V2 và KB mẫu. Tạo hồ sơ mẫu mới, Q15 Có → R08 VERIFY + K35 v1 TEST_R8. Sau chốt và tải lại, P1 dựng còn 0,79 và thẻ hiện dưới nhãn tri thức mô phỏng. Dùng hồ sơ mới để thử vì phiên cũ giữ bộ ghim ban đầu. Tài khoản, mã hồ sơ và ảnh nằm ngoài repo.

[Hợp đồng và cách thu hồi](../../specs/agent/005-agent-knowledge-base/sample-integration.md). Không thêm migration. Kiểm quyền chủ hồ sơ, khác tổ chức, phạm vi fixture và thu hồi thẻ, nguồn, release trên schema test. Sau thu hồi, đọc lại và gửi lại lệnh đều bỏ thẻ, giữ nguyên quyết định, P1 và số lần hỏi. Phát hành thẻ thật và các mô-đun ML/DL ở phạm vi riêng.

## 22/12/2026 · Preview Vee v2 chạy trên localhost

Chạy cây develop `062656c` ở https://localhost:8443/ với `VETRA_VEE_V2_SAMPLES=1`. Đã sao lưu hai schema public ngoài Git, kiểm TOC và đọc lại dump, nâng `vetra_test` rồi `vetra` m14 → m15. Hồ sơ và P1 cũ khớp trước và sau. App đọc/thêm phiên, không cập nhật P1. Giữ cụm PostgreSQL và TLS dùng chung với môi trường mẫu.

Với tài khoản demo riêng, tải video mẫu 01, chọn chia sẻ màn hình, trả lời Q15 bằng YES, nhận R08 VERIFY và chốt. Đăng nhập lại thấy FINALIZED tại phiên bản 2, một câu đã hỏi và P1 minh họa 0,79. GET không đăng nhập trả 401. Liên kết hồ sơ, tài khoản demo và ảnh kiểm thử ở ngoài Git.

Vee đã qua tích hợp cục bộ và nghiệm thu trọn luồng mẫu. ASR/OCR thật, phát hành tri thức, cổng EXPLAIN và đánh giá độc lập vẫn theo tasks Agent 001–007. [Cách bật thử](../../backend/RUNBOOK.md#frontend-007--bật-thử-phiên-vee-trên-hồ-sơ-mẫu).

## 22/12/2026 · Frontend 007 · Phiên Vee v2 trên hồ sơ mẫu

Chủ dự án đã duyệt `b9b45d3`. Triển khai ở `feature/frontend-007-vee-v2-session` từ develop `7e9ed1f`. [Spec](../../specs/frontend/007-vee-v2-session/spec.md) · [Bật thử](../../backend/RUNBOOK.md#frontend-007--bật-thử-phiên-vee-trên-hồ-sơ-mẫu). Dùng `VETRA_VEE_V2_SAMPLES=1` và schema m15 để mở V2 cho hồ sơ mẫu. Cấu hình mặc định tắt. Hồ sơ có phiên xác minh cũ vẫn dùng giao thức cũ. Tắt thử nghiệm vẫn giữ P1 và dữ liệu V2.

Lượt hồi quy đạt 73/73 bài kiểm backend, hợp đồng và trình duyệt, 23/23 bài kiểm frontend, build, 42 checksum và kiểm tĩnh specs Agent. Bằng chứng Chromium trong `artifacts/frontend-007/`. Đã kiểm luồng mở phiên, lựa chọn Q15, retry khi server đã lưu, hai tab, kết quả kỹ thuật, mất quyền và ca hồi quy cả sáu clip ở giao thức cũ. Kiểm bàn phím, focus và cây trợ năng Chromium trên khung 360px và desktop. Video thật, kiểm bằng trình đọc màn hình độc lập và mở rộng release V2 cần đánh giá riêng.

## 22/12/2026 · Tích hợp Agent 001 và quy ước nhánh

Đích `develop` từ `72ba63d`. Nguồn Agent 001 `feature/agent-001-vee-session-api@aa1b4c4` và quy trình `docs/repo-branch-workflow@9dc0386`. Cây tích hợp mã `0b29db5` kiểm 102/102 trên PostgreSQL test và hợp đồng, 7/7 ca script nhánh, 42 checksum, bộ kiểm specs và frontend build đạt. [Danh sách đổi tên](../branch-map.md) · [Quyền tích hợp](../../CONTRIBUTING.md#duyệt-và-tích-hợp).

Frontend 007 được đề xuất ở nhánh `docs/frontend-007-vee-v2-session` riêng, chờ chủ dự án duyệt trước khi nối API. Migration m15 mới chạy trên schema test. GRAY seed 44 còn theo dõi trên nhánh training đang mở, chưa có nghiệm thu đạt chỉ tiêu để tích hợp.

## 21/12/2026 · Agent 001 · API phiên và kết quả phân tích

Nhánh `feature/001-vee-session-api` từ `feature/vee44-implementation` tại `d96bd55`. [Hợp đồng API](../../specs/agent/001-agent-orchestration/contracts/session-api.md) · [Các ca kiểm thật trên PostgreSQL](../../backend/tests/test_vee_session_api.py). Migration m15 lưu phiên theo hồ sơ và phiên bản. Lệnh dùng khóa chống lặp, giữ nguyên ngân sách khi tải lại hoặc sửa và xác thực chủ hồ sơ ở mỗi lượt. P1 đọc qua snapshot của job, có trạng thái chờ/thiếu và giữ kết quả qua các lần chốt, mở lại, rút lựa chọn.

102 bài kiểm HTTP, PostgreSQL, lõi Vee và hợp đồng đạt trong 159,83 giây. Đã đối chiếu OpenAPI và giữ toàn bộ đường dẫn, schema hiện hữu. Ruff, bộ kiểm specs và kiểm checksum 42 tài liệu gốc đều đạt. Mới chạy migration trong schema test riêng. Khi nối frontend, dùng đường `/web/api/v1/deepfake/vee/v2/sessions/{request_id}` cùng cookie của người dùng. Chuẩn bị contract adapter ASR/OCR và KB có quyền trước khi mở rộng nội dung tự động. Các cổng EXPLAIN và chỉ số thực nghiệm còn mở.

## 21/12/2026 · Lõi triển khai Vee R8

Nhánh `feature/vee44-implementation` xuất phát từ develop `72ba63d`. Snapshot specs Agent theo bản đã duyệt `db815e4`. [Cách chạy và bảng tiến độ](../../backend/app/vee/README.md). Luồng cục bộ chiếu quan sát đã gắn nhãn, chạy 14 luật theo từng việc, chọn câu có điều kiện, giữ ngân sách và dựng lời dẫn. Ca SCREEN với Q15 YES chạy từ INSUFFICIENT sang VERIFY và minh họa K35 trên TEST_R8. 42 bài kiểm lõi đạt, bao phủ 33 ca phạm vi, 100 dòng kiểm cảnh báo nhầm và bỏ sót, cùng 20 cặp R7/R8. Chạy chung với bộ kiểm hợp đồng đạt 50/50.

Tiếp theo triển khai API phiên có hợp đồng riêng, lưu dữ kiện và P1, xác thực chủ hồ sơ, kiểm idempotency và quyền KB, rồi nối giao diện. Tập đánh giá độc lập, quyền phát hành thẻ và adapter ASR/OCR cần bằng chứng riêng.

## 21/12/2026 · Merge bàn giao backend010 vào develop
+
+Theo yêu cầu merge feature/backend-010-local-database-handoff/d162cdb vào develop/2c64218. [Biên bản](../../reports/merge-backend-010-handoff-develop.md). Chỉ11 tệp Markdown, không xung đột; index bằng nguồn trước thêm biên bản. Kiểm links/placeholder/42 checksum/diff; không chạy lại pytest/build vì mã ứng dụng/frontend/migration/contracts không đổi.297/297 và19/19 vẫn là bằng chứng lượt mã trước.
+
+Chỉ push develop, verify remote và detached nhả nhánh theo Agent.md worktree §5; main giữ nguyên, giữ nhánh nguồn và cây E đang có thay đổi. Lượt này không DDL/DML, đổi preview, CA, agent/training hoặc mở mô hình/upload. T013/bàn giao local m14 đã vào develop; các task mô hình/media vẫn chờ giai đoạn sau. Trạng thái database/backup/preview chi tiết nằm trong mục bàn giao trước và báo cáo, không apply migration lại.
+
+## 21/12/2026 · Backend bàn giao, local database m14

Đã merge/push fix/backend-010-worker-ui-review/9592390 vào develop/2c64218 theo yêu cầu, main165d326 giữ nguyên. [Biên bản merge](../../reports/merge-backend-010-worker-develop.md).297/297 backend/contracts đạt729,82s trên cây merge,19/19 frontend/build2,88s/Ruff/42 checksum/diff qua; không cộng71 ca review cũ hoặc nhận đã chạy lại UI.

Theo người dùng làm rõ: chỉ hoàn thiện backend, chưa agent/mô hình. Nhánh feature/backend-010-local-database-handoff từ develop/2c64218 chốt T013/báo cáo và đồng bộ tài liệu. [Bàn giao backend](../../reports/backend-010-backend-handoff.md) có IN01–07, môi trường, quyết định phạm vi và các task tương lai. T013 xong đầu ra báo cáo;010 T003/T005/T006/T009/T012 và các ca mô hình/media tương ứng vẫn mở, không bật research/upload/promote. Không thay/chạy agent/training.

Hai public schema vetra/vetra_test đã nâng m13/72→m14/73, READY. Backup custom/TOC560 mục mỗi DB, đọc toàn archive và rehearsal schema-only riêng trước nâng; không sao dữ liệu cá nhân sang test, không restore live/downgrade.71 bảng nghiệp vụ mỗi DB được so mọi cột cũ/count/hash, không đổi: vetra3 hồ sơ/3 P1, vetra_test0/0. ACL snapshot app SELECT/không INSERT, worker INSERT/không UPDATE, purge DELETE qua. Ready trước503 SCHEMA_UPGRADE_REQUIRED, sau401 khi thiếu phiên, không bỏ auth. Backup/verification ngoài Git: %LOCALAPPDATA%/VetraDeepfake/postgres/backups/m14-20261221T104838Z-7225411c/. Helper/proof ở artifacts/010-worker-merge trong worktree backend-010-develop-merge; không chạy lại apply trên m14. Namespace rehearsal đã dọn, dump giữ lại.

Preview5195/API8467 trong worktree backend-010-worker-recovery giữ8 P1/8 snapshot riêng, không reseed hoặc mở browser lại trong lượt này. API PID38568/session43396, Vite PID14212/session17159; kiểm listener/cmdline trước dừng. Owner review-010-worker/only-a-test-password. Chứng chỉ/cấu hình dev giữ nguyên, không CA/install.

Commit/push nhánh bàn giao riêng theo Agent.md worktree §5, verify remote rồi detached nhả nhánh; chờ review, không merge feature mới vào develop/main. Mã ứng dụng feature bằng develop/2c64218, chỉ tài liệu/task thay đổi; database local đã đồng bộ bằng migration đã duyệt. Giữ cây E trên feature/003-six-phase-training cùng mọi thay đổi dở, chỉ thêm bàn giao/kinh nghiệm.

## 21/12/2026 · Merge010 US3 và review vào develop

Merge no-ff fix/backend-010-worker-ui-review/9592390 (gồm bd11455) vào develop/1a766e5 theo yêu cầu. [Biên bản](../../reports/merge-backend-010-worker-develop.md). Không xung đột, index bằng nguồn trước thêm biên bản;297/297 backend/contracts đạt729.82s,19/19 frontend, build/typecheck2,88s/Ruff/42 checksum/diff qua. Không chạy lại UI; dùng bằng chứng review nguồn cùng mã. Chỉ push develop, verify remote và detached nhả branch; main165d326 giữ nguyên, giữ nhánh nguồn/cây E.

Người dùng làm rõ chỉ hoàn thiện backend, chưa agent/mô hình. Bước tiếp theo đồng bộ public local m13→m14 sau backup/rehearsal và pytest kết thúc; chốt T013 báo cáo, để các ca mô hình thật chờ giai đoạn sau. Bước merge chưa DDL/DML public hoặc đổi preview5195/API8467. Backup chỉ đọc ngoài Git tại local postgres/backups/m14-*; helper artifacts/010-worker-merge/local_m14.py trong worktree merge, không chạy rehearsal/apply khi pytest chưa kết thúc. Preview vẫn từ worktree backend-010-worker-recovery/9592390, cùng mã sản phẩm.

## 21/12/2026 · Review010 US3 trực tiếp trong Codex

Nhánh fix/backend-010-worker-ui-review từ feature/backend-010-worker-recovery/bd11455. [Biên bản](../../reports/backend-010-worker-ui-review.md). CUA iab đã nối được; tab cũ trắng vì frontend/API dừng. Resume đúng schema m14 cũ, không reseed/public DDL/CA/install, không Chrome cá nhân hoặc agent/training. Đã thao tác Fusion M3/M4 đã lưu, B1/B2/NONE, refresh/offline/chuyển hồ sơ, ngắt API/worker RUNNING, phục hồi cùng mã và dashboard/trace/bộ nhớ.

Sửa hai lỗi: workspace giữ item hồ sơ trước khi route đổi, nay item chỉ khớp requestId hiện tại nên cả UI/poll/lệnh đều không dùng ca cũ; NONE non-fixture đã đo nhưng bỏ monitoring_channels, nay ghi false/false cho hai kênh. Ca TDD NONE thất bại trước sửa, bốn mode đạt sau. Không backfill ca cũ; lọc hai ca mới từ17:10 để thấy1/2 kênh dùng được/0 chưa quan sát. Không đổi hợp đồng, schema hoặc Fusion math.

71/71 backend/contracts đạt191,17s, gồm worker/comparison/signals/monitoring/lifecycle/load1/2/4 và contracts;19/19 frontend, build/typecheck2,99s, Ruff/Prettier/42 checksum/diff qua.41 bước HTTPS trên8 ca đạt, Decimal60/404/405/401/0 P1 thay đổi. Sáu snapshot trước review giữ nguyên byte. Ca ngắt thực phục hồi generation2/attempt2, đúng1 P1/1 snapshot/2 predictions/1 COMPLETED; tổng8 P1/8 snapshot,0 attempt. Cohort2 mới có1 retry, peak37,21MiB JOB_COMMIT, P95 total42.466ms gồm thời gian cố ý ngắt, không phải ML/A20/SLO. Public vetra/vetra_test vẫn m13/72. T012/T013 thật và001 T003 giữ mở gói/quyền/native/tham chiếu; 002/005 vẫn giới hạn.

Preview https://localhost:5195/, owner review-010-worker/only-a-test-password; giữ tab owner ở Fusion ca đã phục hồi và tab operator lọc hai ca mới. API PID38568/session43396, Vite PID14212/session17159; kiểm listener/cmdline trước dừng. Worktree backend-010-worker-recovery, helper artifacts/010-us3/serve_worker_ui_review.py resume private-fixture.json; private-ui-controls.json đã về{} và worker chạy bình thường. private-ui-recovery/none.json giữ hai mã mới; metadata/tài khoản operator/TOTP ignored. Không reseed hoặc sửa P1 cũ để review lại.

Commit/push đúng nhánh sửa, xác minh remote và detached nhả nhánh theo Agent.md worktree §5; giữ local/remote để người dùng review, không merge develop/main. Giữ cây E trên feature/003-six-phase-training và mọi thay đổi dở; chỉ thêm bàn giao/kinh nghiệm. Tiếp theo người dùng review bản sửa; suy luận thật vẫn cần gói và native adapter được duyệt, không suy nghiệm thu từ UI TEST_ONLY.

## 21/12/2026 · Backend/010 US3 · Worker và phục hồi

Đã merge/push fix/backend-010-signal-ui-review/262a14a vào develop/1a766e5 theo yêu cầu; main165d326 giữ nguyên. Tiếp tục trên feature/backend-010-worker-recovery từ develop, [biên bản US3](../../reports/backend-010-us3.md). T010/T011 có mã và TESTED_SYNTHETIC Windows CPU float32/một worker: runtime do backend đăng ký, heartbeat/generation, ghi predictions/P1/snapshot/state/outbox nguyên tử, dọn scratch/crash/reaper, comparison khóa trước và frontend đọc Fusion đã lưu/008 đúng nguồn và loại bộ nhớ. Không có native adapter mặc định, không sửa/chạy agent/training hoặc mở research/upload.

Migration m14 thêm inference_results và generation guard: 73 bảng trên schema thử. Kiểm lại hai public vetra/vetra_test vẫn m13/72, không migrate public. API mới trả503/SCHEMA_UPGRADE_REQUIRED nếu schema cũ; nâng public cần quy trình backup/restore009 riêng. P1 cũ không backfill metadata. T012/T013 và001 T003 giữ mở phần thật; thiếu report/gói/quyền/native transform/tham chiếu. 002 UNSUPPORTED_PIN và005 NO_MANIFEST cho gói mới còn BLOCKED riêng.

Lượt rộng296/296 đạt683,08s; sau sửa đọc đỉnh bộ nhớ cuối, kiểm lại worker/comparison/signals/giám sát/contracts50/50 đạt118,96s, không cộng các ca trùng. Frontend19/19, build/typecheck/Ruff/Prettier/42 checksum/diff qua.32 bước HTTPS cuối Vite→API đạt trên6 hồ sơ worker TEST_ONLY, M3/M4 Decimal60, bốn mode, quyền404 và0 P1 thay đổi;6 snapshot/0 attempt. P95 tổng6.987ms/n6 chỉ đo orchestration dựng, không phải ML/A20.

Preview https://localhost:5195/ và /staff/#van-hanh, API8467; owner review-010-worker/only-a-test-password. API PID21692/session8917; Vite PID17936/session26378. Kiểm listener/cmdline trước dừng. Helper/metadata/tài khoản operator/TOTP ở artifacts/010-us3 ignored trong worktree backend-010-worker-recovery; resume private-fixture.json giữ schema hiện tại, bản trước refresh được lưu riêng. Chứng chỉ localhost sẵn có/kiểm trust và hostname, không CA/install; không dùng127.0.0.1 làm origin vì SAN không khớp. Preview5194 cũ giữ nguyên.

getBrowser(iab) vẫn Local browser access is unavailable for this chat; inventory browsers rỗng, open_in_codex queued. UI trực quan US3 còn BLOCKED, không nhận HTTP là review DOM/ảnh/focus và không mở Chrome cá nhân. Tiếp theo nối browser, review Chi tiết kỹ thuật/Fusion và dashboard; nhận gói duyệt để hoàn thiện native và nghiệm thu thật. Commit/push đúng nhánh US3, xác minh remote rồi detached nhả nhánh theo Agent.md của worktree §5; để người dùng review, không merge US3 vào develop/main. Giữ cây E và mọi thay đổi dở của người dùng.

## 21/12/2026 · Merge010 US2 và sửa UI vào develop

Merge no-ff fix/backend-010-signal-ui-review/262a14a vào develop/a7eb0d4 theo yêu cầu; gồm US2/fdf2007. [Biên bản](../../reports/merge-backend-010-signals-develop.md). Không xung đột, mã sản phẩm bằng cây nguồn.112/112 backend/contracts đạt111,69s;16/16 frontend, build/typecheck/42 checksum/diff qua. Chỉ push develop/đối chiếu remote và detached nhả branch, main165d326 giữ nguyên. Không migration/public DML/agent/training/CA hoặc đổi preview5194. Yêu cầu còn lại: làm tiếp specs010 US3 trên feature mới từ develop sau merge; gói/loader thật vẫn BLOCKED. Giữ cây E đang có thay đổi.

## 21/12/2026 · Review010 US2 trực tiếp trong Codex

Nhánh `fix/backend-010-signal-ui-review` từ feature/backend-010-channels-fusion-results/fdf2007; [biên bản](../../reports/backend-010-signal-ui-review.md). Browser iab đã nối được. Tab cũ trắng do Vite dừng, khởi động lại frontend5194/API8466 và resume đúng schema thử cũ, không DDL/reseed cũ hoặc CA/install. Tab lỗi cũ kẹt trang nội bộ nên dùng tab mới cùng browser Codex, không Chrome cá nhân.

Đã sửa hai lỗi: ServiceCase thiếu nút Tùy chọn hồ sơ khi chưa có ctx/hết hạn; Verification diễn giải UNSUPPORTED_PIN thành xung đột dữ liệu. Nay vẫn đọc được Chi tiết kỹ thuật khi 002 chưa hỗ trợ, thông báo rõ nguyên nhân và chỗ xem kết quả. Chỉ hai tệp UI; không sửa agent/training/backend/API/schema hoặc bật model/upload thật.

Đã thao tác UI B1/B2/B3/NONE, NOT_RECORDED, q0%, thiếu/giới hạn từng kênh, nhãn ILLUSTRATIVE/TEST_ONLY, Fusion metadata chưa lưu; tắt API→lỗi→resume/thử lại; logout/đổi chủ→không thấy hồ sơ cũ; Enter/Escape/focus/modal trong viewport mặc định. Thêm bốn ca render minh họa và một ca numeric compose TEST_ONLY ở schema thử, không native ML.13/13 backend/contracts đạt29,45s;16/16 frontend, build/typecheck/Prettier/42 checksum/diff qua;8 P1 trước/sau không đổi. Không cộng lại112 ca lượt triển khai hoặc nhận là nghiệm thu mô hình thật.

Preview https://localhost:5194/ giữ tab mới ở Chi tiết kỹ thuật TEST_ONLY. Owner review-010-us2/only-a-test-password. API PID25688/exec1957, Vite PID1656/exec74189; kiểm listener/cmdline trước dừng. artifacts/010-us2/serve_resume.py và private-ui-cases.json/log/helper ignored; không sửa preview5193. Phần UI nay đã review, T006/T009 thật vẫn BLOCKED gói/quyền/tham chiếu; metadata Fusion ghi một lần thuộc T010. Push/đối chiếu remote/detached nhả nhánh theo Agent.md của worktree §5, không merge develop/main, giữ cây E của người dùng.

## 21/12/2026 · Backend/010 US2 · Kênh, Fusion và kết quả

Nhánh `feature/backend-010-channels-fusion-results` từ develop/a7eb0d4. [Biên bản](../../reports/backend-010-us2.md). Đã có channels binding theo hash trọng số/transform/quality/class/device/dtype, chuẩn hóa/gộp và lỗi tách thiếu tín hiệu; fusion M3/M4/T/bốn mode; compose/wire Technical v4.4, context ràng buộc request/digest/duration/bundle/hash, resolve bằng chứng trong DB; API owner GETsignals và frontend Chi tiết kỹ thuật. Không thêm migration/bảng, vẫn m13/72; không sửa agent/training, không cài thư viện model hoặc nạp checkpoint.

T007/T008 có mã và TESTED_SYNTHETIC, đánh dấu xong phần thuật toán/ánh xạ. T006 chỉ cổng native adapter/chuẩn hóa, chưa transform/loader thật; T009 có IN03–05 dựng, chưa clip/gói thật; giữ hai task mở. Reports/fusion-evaluation.md vẫn thiếu. 002 với inference-test UNSUPPORTED_PIN, 005 NO_MANIFEST: đã kiểm và ghi BLOCKED riêng; T010–T013 chưa triển khai. Runtime/private upload và promotion vẫn đóng.

112/112 backend/contracts đạt117,53s; frontend signals4/4, status4/4, API errors8/8, build/typecheck/Ruff/Prettier/42 checksum/diff qua. Có Decimal60 số/tolerance1e-5 khóa trước, threshold≥/không làm tròn, class/sign/weights-binding, lỗi memory/device/timeout, bốn mode, schema Technical/Assessment, hai chủ cùng byte, ID bằng chứng thật bị tráo, P1 bất biến qua chốt/mở sửa. Lượt108/108 và các lượt hẹp có trùng, không cộng số.

Preview mới https://localhost:5194/ (API8466), schema UUID thử/kho TEST_ONLY riêng tại worktree backend-010-channels-fusion; helper/evidence ignored artifacts/010-us2. Owner review-010-us2/only-a-test-password; các tài khoản/schema/TOTP/case IDs trong private-*.json. API PID26284/exec93015; Vite PID25536/exec13674, kiểm listener/cmdline trước dừng.25 bước HTTPS thật system trust qua Vite: readsignals, same-key same-id, 01=.79,08 ABSTAIN/null, cùng byte khác chủ đọc chéo404, client score400/POSTsignals405, xóa404/logout401, không giả q/Fusion khi chưa lưu. Đây là fixture, không phải chạy model thật. Preview5193 cũ giữ nguyên.

Open_in_codex queued, sau kernel reset getBrowser(iab) vẫn unavailable; chưa review DOM/ảnh/focus/modal mới, không Chrome cá nhân. Cần browser bridge hoạt động để review UI; cần gói duyệt/native adapter/clip tham chiếu để đóng T006/T009 thật. Kết thúc push/đối chiếu remote/detached nhả branch theo Agent.md §5, không merge develop/main; giữ cây E đang có thay đổi người dùng.

## 21/12/2026 · Merge010 vào develop theo yêu cầu

Merge no-ff `fix/backend-010-local-review`/bb1d84b vào develop574729c trong worktree backend-010-develop-merge; gồm nền010/4ccb533 và sửa gửi mẫu88c17ec. [Biên bản](../../reports/merge-backend-010-develop.md). Không xung đột; mã sản phẩm khớp cây nguồn, chỉ thêm biên bản và hai tệp bàn giao/kinh nghiệm. Kiểm trên cây merge65/65 backend/contracts trong77,37s; frontend thông báo4/4, API errors8/8, config local4/4, build/typecheck/Ruff/42 checksum/diff qua.

Chỉ push develop và đối chiếu remote, detached worktree merge để nhả nhánh theo Agent.md §5. Main165d326 giữ nguyên, không xóa nguồn. Không chạy migration/đổi public data/agent/training hoặc khởi động lại preview trong lượt merge. Cây E: giữ nhánh và thay đổi người dùng. Preview5193/API8465 vẫn từ worktree backend-010-bundle-readiness tại bb1d84b (cùng mã sản phẩm), API20524/exec14015, Vite3488/exec38247; kiểm listener trước thao tác sau. UI trực tiếp vẫn BLOCKED vì browser chat unavailable; 010 T003/T005 phần gói thật còn chờ báo cáo/quyền/loader, không coi merge là nghiệm thu thật.

## 21/12/2026 · Review010 · Kho, quyền và gửi mẫu

Nhánh `fix/backend-010-local-review` từ `feature/backend-010-model-bundle-gates`/4ccb533. [Biên bản](../../reports/backend-010-local-review.md). Tái hiện hai lỗi kho làm gói đã đăng ký bị báo MISSING; sửa giữ REGISTERED + mã lỗi, bỏ probe sâu khi kho chưa dùng được. Frontend operator giải thích lỗi kho/quyền/hết hạn theo allowlist, không hiện giá trị lạ; owner giữ thông báo mẫu. Không đổi API/schema/agent/training hoặc bật inference/private upload.

65/65 backend/contracts đạt101,71s (6 mới,36 bundle,15 lifecycle,8 contracts); frontend thông báo4/4, API errors8/8, build/typecheck/Ruff/Prettier/42 checksum qua.28 bước HTTPS thật qua Vite kiểm owner/operator tách realm, revoke role chặn403 ngay trong phiên, gói revoke/expired INVALID, kho lỗi giữ REGISTERED, mẫu01 COMPLETED/retry cùng mã, mẫu08 ABSTAIN khi kho inference lỗi, logout401. Chỉ schema/kho TEST_ONLY; đã khôi phục nguyên byte catalog/kho, thêm grant mới trả lại đúng role operator. Không public DDL/DML/migration/CA/install.

CUA vẫn Local browser access is unavailable for this chat dù ambient xác nhận tab5193 mở; đã khởi tạo lại handle/getBrowser/getTab/listBrowsers và thử lại sau “Tiếp tục”. Chưa thao tác UI hoặc xem DOM/ảnh/focus/bố cục; không Chrome cá nhân, không thay CUA bằng runner khác. Cần nối lại kênh điều khiển browser của chat để review trực quan, không coi HTTP là UI.

Preview vẫn https://localhost:5193/ và /staff/#van-hanh. API8465 đã resume đúng schema thử m13, helper artifacts/010-review/serve_resume.py, PID20524/exec14015; Vite PID3488/exec38247. Metadata/tài khoản/TOTP ở private-fixture.json ignored; owner review-010/only-a-test-password. Kiểm listener/cmdline trước dừng. Kết thúc push/đối chiếu remote/detached worktree Codex để nhả nhánh theo Agent.md §5, không merge develop/main, giữ cây E đang có thay đổi người dùng.

## 21/12/2026 · Backend/010 US1 · Cổng gói và pin

Nhánh `feature/backend-010-model-bundle-gates` từ `fix/backend-001-codex-live-review`/88c17ec, giữ UI gửi mẫu mới nhất; chưa merge develop/main. [Biên bản](../../reports/backend-010-us1.md). Đã có config/kho riêng, sidecar/hash/dấu duyệt ngoài gói, registry CAS, pin request/bundle/hash/env/nguồn bất biến, m13/lease budget, readiness owner/operator và frontend. T001 audit thiếu reports/fusion-evaluation.md; T002/T004 kiểm dựng đạt. T003/T005 có cổng kiểm và IN01–02 TESTED_SYNTHETIC, giữ mở loader/probe/gói thật. T006–T013 chưa làm; không đổi agent/training hoặc mở private upload/models/promote.

Kiểm rộng225 đạt/2 lỗi/9 browser opt-in bỏ qua trong589,34s; sửa fixture DB06 và inventory hai route. Kiểm lại58 backend (36 ca010) đạt, contracts8/8 đạt8,66s ở tiến trình mới.232 ca riêng biệt đạt qua các lượt, không phải một lượt232/232. Build/typecheck, API frontend8/8, config local4/4, Ruff/Prettier/42 checksum/diff qua.16 bước HTTPS Vite→API gồm login/ready/gửi mẫu/retry cùng mã/COMPLETED/logout/operator VERIFIED nhưng runtime/private=false. CUA iab lại unavailable, browsers rỗng; open_in_codex queued, chưa kiểm UI trực quan, không Chrome cá nhân.

Đã dump/kiểm TOC551 mục mỗi DB trước nâng hai public schema m13/72 bảng/READY; vetra giữ3 hồ sơ/3 P1, vetra_test giữ0/0. Backup ngoài Git tại `%LOCALAPPDATA%/VetraDeepfake/postgres/backups/m13-20261221T035740Z/`, SHA trong biên bản. Không restore. Preview https://localhost:5193/ và /staff/#van-hanh qua API8465 ở worktree backend-010-bundle-readiness; schema thử riêng, helper/metadata ignored artifacts/010-review. Owner review-010/only-a-test-password; operator/TOTP chỉ file private-fixture.json. API exec49649/PID36360, Vite exec38247/PID3488; kiểm listener/cmdline trước dừng, giữ preview cũ khác cổng.

Kết thúc commit/push đúng phạm vi, xác minh remote và detached worktree Codex nhả nhánh theo Agent.md §5; chờ review, không merge. Cây E: có training người dùng đang dở, chỉ thêm bàn giao/kinh nghiệm, không switch/stash/reset/stage cây đó. Tiếp theo nối lại tab Codex kiểm bố cục/focus, nhận gói duyệt để đóng phần thật T003/T005 và tiếp tục T006 khi được yêu cầu.

## 20/12/2026 · Đã review001 trực tiếp trong Codex

Nhánh `fix/backend-001-codex-live-review` từ develop574729c, [báo cáo](../../reports/backend-001-codex-live-review.md). Browser iab đã nối được sau restart. Bật lại Postgres/API/Vite cũ trên schema thử, tạo tab mới cùng browser để thoát trang preview lỗi cũ; không Chrome cá nhân/CA/migration public. Đã thao tác UI gửi01, giữ02 để03 bị429/countdown, lỗi giữ qua30giây,503→retry, Escape busy/idle, hai lần dừng API sau commit202 và retry đúng mã, đóng/mở lại modal vẫn cùng mã, polling giữ ca và tự phục hồi.0 hồ sơ thừa do retry,1 P1;08 ABSTAIN/14 COMPLETED. Adapter frontend mới chỉ tại POST phân biệt chưa rõ tiếp nhận, giữ key/Retry-After hoặc chờ5giây; nút lỗi đổi Đóng thông báo để không hiểu nhầm đã hủy job. Không đổi backend/DB/agent/training.

Frontend8/8, build/typecheck/Prettier/42 checksum/checkdiff và contracts8/8 trong11,61s đạt. Dữ liệu tổng hợp/chỉ viewport mặc định; không tuyên bố inference thật hoặc key bền sau reload. T008–T009 còn BLOCKED010/bundle/kho media thật. Tab Codex live giữ ở hồ sơ14 đã phục hồi. API PID25020/exec30256, Vite exec83928, helper artifacts/001-review/serve_resume.py và toàn bộ metadata ngoài Git, controls fault tắt/drain bật/hold0. Push nhánh rồi detached để nhả nhánh, chờ review, chưa merge develop/main. Giữ cây E: có training đang dở.


## 20/12/2026 · Merge001 vào develop

Theo yêu cầu merge fix/backend-001-sample-retry-review/a67a1a2 (gồm feature001/27f516a) lên develop529fe4c. Merge sạch, mã sản phẩm bằng nguồn; chỉ thêm bốn tệp biên bản/bàn giao. [Báo cáo](../../reports/merge-backend-001-develop.md). Kiểm cây merge26/26 backend/contracts trong63,41s, API frontend4/4, build/typecheck, Ruff/42 checksum/git diff checks đạt. Ba lần đo tải1/2/4 nguồn không chạy lại. Không thay agent/training/migration/DB public/cây E: đang có thay đổi dở. Chỉ push develop, xác minh remote và detached worktree backend-001-develop-merge để nhả nhánh; main165d326 giữ nguyên.

Preview5192/API8464 đã khởi động lại, dùng lại đúng schema thử cũ m12; API kiểm metadata bằng migrate role, không cấp quyền app mới. HTTP Vite→API kiểm ready/429/503/Retry-After/pollABSTAIN và mất body202→retry giữ mã đạt. Nguồn source001 a67a1a2 có mã sản phẩm bằng develop merge. API exec92748/PID22652, Vite exec95137/PID13064, cert cũ/không CA. Helper resume/control tại artifacts/001-review ngoài Git, fault tắt/drain bật; giữ preview để review.

Công cụ Codex getTab iab vẫn báo Local browser access is unavailable for this chat cả trước/sau restart; open_in_codex chỉ queued. UI trực tiếp còn BLOCKED, không mở Chrome cá nhân. T008–T009 nghiệm thu inference thật vẫn BLOCKED010/bundle/kho riêng, không đóng bằng mẫu. Bước sau: khôi phục kết nối browser rồi review focus/Escape/countdown và thử lại; không cần merge main.


## 20/12/2026 · Rà gửi mẫu001 · UI còn BLOCKED

Nhánh `fix/backend-001-sample-retry-review` từ feature001/27f516a. [Báo cáo](../../reports/backend-001-retry-review.md). Sửa focus/timer refresh ngắt command/xóa lỗi modal; Escape phải theo busy như nút hủy. Chỉ hai tệp frontend, không đổi agent/training/backend/DB/CA. API errors4/4, build/typecheck/Prettier/42 checksum đạt. HTTP thật Vite5192→API8464 kiểm ready/429/503/Retry-After/retry/pollABSTAIN; đóng body202 rồi retry cùng key vẫn đúng mã Location cũ.

Người dùng yêu cầu review trong Codex, đã open_in_codex queued rồi CUA getState/createBrowserTab đều báo Local browser access is unavailable for this chat/browsers rỗng. Người dùng đã mở tab và yêu cầu thử lại; inventory vẫn lỗi. Không mở Chrome cá nhân. Focus/Escape/countdown UI chưa được kiểm trực tiếp; không tuyên bố hoàn tất review giao diện. Preview/helper/schema tạm ở artifacts/001-review từ lượt trước, fault tắt/drain bật, Vite HMR có sửa mới. Push nhánh rồi detached để nhả nhánh, chờ review; chưa merge develop/main. Đừng đổi cây E: đang có ghi chú/branch-map dở.


## 20/12/2026 · Backend/001 T008–T009

Nhánh review `feature/backend-001-readiness-load-control` từ develop `529fe4c`. [Báo cáo](../../reports/backend-001-readiness-load.md), [A20 đã lược](../../reports/backend-001-load.json). Đã triển khai Runtime/readiness/probe container và I/O workspace, cấu hình queue/1–2–4 worker/Retry-After, heartbeat riêng, telemetry008 đúng số worker, nối frontend giữ intent và poll qua sự cố. Chế độ real503, không chạy mẫu thay inference; không mở upload riêng, không thêm migration/bảng, không sửa agent/training. T008–T009 giữ mở nghiệm thu thật vì010 T005/IN07 và bundle được duyệt còn thiếu.

Đo12 yêu cầu/cấu hình:1/2/4 worker đều12 hoàn tất,0 lỗi/timeout/missing; P95 total19673/12043/8015ms, budget mẫu60000ms khai báo trước. Kiểm queue cạnh tranh2 nhận/6 bị429; đóng kết nối DB riêng ởready/INSERT trả503, rollback và phục hồi job đang chờ. Load6/6, hồi quy20/20, pool/decoder3/3, monitoring/kho/contracts14/14, API frontend4/4 và build/typecheck/Ruff/Prettier/42 checksum đạt; có ca trùng, không cộng thành lượt tổng. Sau sửa scope HTTP,1/1 ca rejection4 worker và12/12 monitoring/contracts kiểm lại đạt.

Vite5192/API8464 là schema thử riêng tại worktree `C:/Users/Acer/.codex/worktrees/backend-001-readiness-load/VetraDeepfake`; chỉ tài khoản mẫu `review-001`/`only-a-test-password`. Chứng chỉ sẵn có, không cài CA. Kiểm HTTP đủ hai tiến trình (ready/429/503/Retry-After/idempotency/ABSTAIN); UI trực tiếp BLOCKED vì cua_repl báo browser unavailable, inventory không có browser, không mở Chrome cá nhân. API fixture helper và controls nằm ignored `artifacts/001-review`; fault tắt, drain bật. Khi dừng helper, dọn đúng schema ghi trong private-fixture.json, không chạm public.

Kết thúc push nhánh, xác minh remote và detached HEAD worktree Codex để nhả nhánh; chờ người dùng review, không merge develop/main. Giữ nguyên cây E: của người dùng đang ở feature/agent-002-specs và các ghi chú chưa commit.


**20/12/2026 · Merge 006 vào develop theo yêu cầu** · Ghép fix/backend-006-local-search-review `1a3da93` (gồm feature006/8598cde) lên develop `35e4bdd` trong worktree backend-006-develop-merge. [Biên bản](../../reports/merge-backend-006-develop.md). Merge không xung đột, mã bằng nguồn đã review; chỉ thêm bàn giao/báo cáo. Kiểm lại8/8 contracts trong22,38s, frontend typecheck/build và42 checksum qua; pytest chỉ cảnh báo cache filesystem, không lỗi test. Giữ bằng chứng CUA43 ca, sửa refresh404/retry/quota và hồi quy21+2 từ nhánh nguồn. Không chạy migration hoặc đổi dịch vụ/preview, không delta agent/training. Push develop và đối chiếu SHA origin, detached HEAD nhả nhánh sau bàn giao. Main165d326 giữ nguyên; không xóa nhánh nguồn và không chuyển cây E đang có thay đổi.

**20/12/2026 · Review 006 trong Codex, đã sửa** · Nhánh `fix/backend-006-local-search-review` từ8598cde, worktree backend-006-local-search-review. [Báo cáo](../../reports/backend-006-local-review.md). Đã thao tác thật bằng CUA/iab, không mở Chrome cá nhân: 43 mã không trùng qua20+20+3, tìm mã/chủ, lọc trạng thái/giờ, Escape giữ trang, tải JSON thực9 trường/P1=0,79 rev3 và null. Tái hiện/sửa3 vấn đề: chi tiết404 làm mất cả danh sách; quota12 chặn đổi lọc quá sớm; Làm mới thử bộ lọc cũ và báo rỗng khi lỗi. Cho32 tập nhỏ nhưng tổng120.000 thành viên giữ ngân sách cũ, advisory lock/rollback/Retry-After vẫn kiểm. CUA kiểm13 tìm liên tiếp, quota thực vẫn chặn đúng, thử lại đúng mã, hết hạn bỏ dữ liệu cũ, role bị rút về login0 dialog/0 hàng; đã cấp grant mới cho fixture để tiếp tục review. Backend/contracts21/21 trong106,92s;2 ca cạnh tranh count/members qua8,94s (có trùng), build/typecheck qua. Preview5191/API8463 (exec70254/96855; PID4996/25364) từ schema vetra_test UUID riêng có metadata/OTP tại artifacts/backend-006-review ngoài Git; giữ dịch vụ cho người dùng xem, kiểm PID hiện tại trước dừng. Fixture đầu đã dọn khi restart, không chạm public data, DB schema vẫn m12/72; không agent/training/CA. Push, nhả nhánh theo ủy quyền; chưa merge develop/main.

**20/12/2026 · Backend/006 US2 hoàn tất trên mẫu** · Nhánh `feature/backend-006-case-search-export` từ develop35e4bdd, worktree backend-006-case-search-export. [Báo cáo](../../reports/backend-006-pagination.md), [hợp đồng/giới hạn](../../specs/backend/006-case-investigation/integration.md). T004–T006 đã đóng: tập ID PostgreSQL ngắn hạn, keyset ổn định khi chèn trùng mốc/backdate, cursor ràng buộc grant/bộ lọc/tài khoản và giữ kín ID, recheck xóa/đổi chủ, xuất chín trường kể cả vai trò kép; frontend giữ trang/bộ lọc và xử lý hết hạn/quyền. Lượt rộng184 đạt/1 lỗi schema/2 bỏ qua; sửa trùng tên Summary bằng CaseExportSummary rồi kiểm lại24/24 trong264,92s, gồm hai bài Vite/API tách cổng và toàn bộ contracts. Tổng187 ca riêng biệt đạt qua các lượt, không phải một lần187/187. Build/npm test/4 cấu hình/Ruff/Prettier/42 checksum qua. Đã sao lưu rồi nâng vetra/vetra_test lên m12, mỗi bên72 bảng/READY; không restore. Preview mới https://localhost:5190/staff/#van-hanh qua API8462 từ cây này, exec85939/89501; 5180/8452 cũ giữ nguyên. Smoke TLS mặc định200/200/auth401, không JS error/tràn ngang360/1440; Codex mở URL trả queued. Không thay agent/training. Push nhánh theo ủy quyền, detached HEAD nhả nhánh sau bàn giao; chờ review, chưa merge develop/main. Kiểm listener hiện tại trước thao tác dịch vụ. Việc backend001–009 còn7 task mở (001T003/T008/T009,002T008,005T005/T006/T008); 010 vẫn chờ gói duyệt.

**20/12/2026 · Merge 009 vào develop theo yêu cầu** · Ghép fix/backend-009-local-retention-review 7df9840 (gồm nền f6c5757) lên develop 3a06f67 trong worktree backend-009-develop-merge. [Báo cáo](../../reports/merge-backend-009-develop.md). Giữ User/STAFF, trợ giúp và Vee mới; đặt hạn lưu của hồ sơ đã xử lý trong Tùy chọn hồ sơ để giữ nút chốt ở 320×640. Sửa lifecycle UI mở phiên/chốt khi StrictMode hoặc refresh metadata, thêm kiểm focus trong finalize. 32 đạt/1 lỗi ở lượt đầu; hai ca UI kiểm lại 2/2 đạt sau sửa, tổng 33 ca riêng biệt, build/npm test/4 cấu hình HTTPS/Ruff/Prettier/42 checksum qua. PostgreSQL bị ngắt đã khởi động lại đúng cụm sẵn có và tự phục hồi WAL, vetra/vetra_test READY; không restore hoặc migrate public. Preview 5180/8452 đã khôi phục từ cây merge, cổng cũ khác không dùng làm bằng chứng. Push develop, xác minh SHA và detached HEAD để nhả nhánh. Không merge main, không có delta training/specs-agent so với develop trước merge.

**Develop · Đã hợp nhất luồng Vee bước 2–4** · Fast-forward nhánh `fix/frontend-vee-user-flow` tại `b09d5d0`. Kiểm lại 155 bài backend, hợp đồng và trình duyệt HTTPS trên PostgreSQL thử nghiệm. Frontend build, `npm test`, 4 bài cấu hình Vite HTTPS và 42 tệp tham chiếu đều đạt. Kiểm bản [frontend từ develop](https://localhost:5176/#mau) qua API 8448. Ảnh luồng Vee ở `artifacts/vee-integration` trong worktree `C:/Users/Acer/.codex/worktrees/vee-develop-verified/VetraDeepfake`. [Đối chiếu HAX](../../reports/hax.md). Tiếp tục dùng video mẫu trong lúc chờ tích hợp suy luận.

**User · Rà lại bước 2–4 với Vee** · Nhánh `fix/frontend-vee-user-flow` từ develop `b18e0e7`. [Đối chiếu HAX](../../reports/hax.md). Giữ video cùng câu hỏi, đưa dữ kiện xác nhận và khuyến cáo lên đầu, mở giải thích và quyền theo nhu cầu. Chromium kiểm năm kích thước khung với sáu ca HTTPS. Bản review chạy [frontend 5175](https://localhost:5175/) qua API 8447. Worktree `C:/Users/Acer/.codex/worktrees/vee-user-review/VetraDeepfake` có ảnh kiểm trong `artifacts/vee-integration`. Chờ review nhánh. Chưa đánh giá mức hiểu với người dùng thật.

**User và STAFF · HAX** · Chuyển lối vào nội bộ sang `/staff/`. User có trợ giúp, cài đặt hỏi thêm và hoạt họa. [Bảng đối chiếu 18 HAX](../../reports/hax.md). Đã ghép nhánh HTTPS và hai nhánh M1 cùng commit. Khi hợp nhất M1, chỉ đưa mã, đặc tả và báo cáo training, giữ các thay đổi ứng dụng mới hơn. Build, npm test, 4 kiểm thử cấu hình Vite, 27 ca HTTPS/API/cấu hình và 12 ca CPU M1 đều đạt. User chạy tại https://localhost:5174/ qua API 8446. Chưa đánh giá với người dùng thật.

**19/12/2026 · Review local 009** · Nhánh `fix/backend-009-local-retention-review` từ f6c5757, cùng worktree backend-009-completion. [Bàn giao](../../reports/backend-009-local-review.md). Frontend https://localhost:5180/#mau (PID19816, exec24819), API https://localhost:8452 (PID33536, exec40060), đều loopback/chứng chỉ sẵn có. Sửa danh sách/phân trang biên nhận và lựa chọn khi làm mới; Windows backend.dev dùng cùng Selector runner với test split, không che lỗi TLS. Bộ liên quan14/14, profile/split15/15, live headless đến VERIFIED, build/npm test/Ruff/Prettier/42 checksum qua. Codex đã có tab5180; công cụ điều khiển tab không kết nối, E2E dùng context headless riêng; dừng thao tác Chrome cá nhân theo yêu cầu. Chỉ ghi/xóa fixture do lượt kiểm tạo và logout sau kiểm. m11/70 bảng, không migration mới. Giữ dịch vụ chạy cho người dùng; chỉ dừng/restart PID sau khi đối chiếu listener/cmdline hiện tại, không dùng PID cũ mù quáng. Commit/push và detached HEAD theo Agent.md, không merge develop/main. Không sửa agent/training.

**19/12/2026 · Backend/009 T021–T024** · Nhánh `feature/backend-009-api-retention-recovery` từ `44a368c`, worktree `C:/Users/Acer/.codex/worktrees/backend-009-completion/VetraDeepfake`. [Thiết kế](../../specs/backend/009-backend-foundation/integration.md) · [Bàn giao/kiểm thử/cách chạy](../../reports/backend-009-completion.md). API/web OpenAPI riêng, frontend notice/hạn/receipt, m11/policy head/recovery gate, backfill theo lô và diễn tập full pg_dump/restore với sổ ngoài dump + filesystem thật. 176 passed/1 setup error do DDL song song; kiểm lại ca đó và bản sổ tệp riêng 2/2 đạt (177 ca riêng biệt), 7 luồng HTTPS, build/npm test/Ruff/Prettier/42 checksum qua. Hai DB local m11/70 bảng, đã dump trước nâng, P1 không đổi. 26/26 thao tác có HTTP/schema, models/promote chỉ nhánh đóng 503; operations/001 vẫn có điều kiện riêng. Auto-review từ chối Start-Process preview mới 5175/8447, lý do blocked by policy; chưa có dịch vụ mới tại các cổng đó, không dùng các cổng/worktree cũ làm preview nhánh này. Chờ người dùng review, không merge develop/main. Không sửa agent/training. Commit/push rồi detached HEAD theo ủy quyền Agent.md để nhả nhánh. Không chạy DDL test/Alembic đồng thời, kể cả schema UUID riêng.

**19/12/2026 · Vite/API HTTPS local riêng** · Nhánh `feature/backend-vite-https-dev` từ develop `5e65888`, worktree `C:/Users/Acer/.codex/worktrees/vite-https-dev/VetraDeepfake`. [Cách chạy](../../backend/DEV-HTTPS.md) · [Bằng chứng](../../reports/dev-vite-https.md). Vite `https://localhost:5173/#tri-thuc`, API `https://localhost:8445`, chỉ loopback; dùng lại chứng chỉ sẵn có, không cài CA. Kiểm ba tài khoản, bảo vệ phiên và luồng quản trị đầy đủ trên schema thử. Chờ người dùng review, không merge develop/main. Không sửa agent/training, dữ liệu tri thức hoặc runner production. Giữ tiến trình cũ 8443/8444.

**Agent 001 · Vee 36 và trạng thái thực tế đã tích hợp** · Ghép `d6644d1` và `0f49193` lên nền backend/RAG `ece698b`. Cả 141 bài backend, hợp đồng và HTTPS đều đạt. Frontend build, npm test, Ruff, định dạng các tệp giải xung đột và 42 tệp tham chiếu đều qua. Phát hiện bản tri thức mới theo đầu phát hành của tổ chức, giữ phiên bản ghim và ẩn câu hỏi dùng thẻ đã thu hồi. Trạng thái Vee chỉ thêm ở giao diện web. Kiểm bằng dữ liệu thử nghiệm.

**Tích hợp backend và RAG vào develop** · Đã xác minh 135 bài backend và hợp đồng, sáu luồng HTTPS, frontend build và npm test, Ruff và 42 tệp tham chiếu. Chuỗi commit gồm chuyên viên kiểm tra `0d8d389`, giám sát `7a5b6a5`, phát hành tri thức `c79042c` và quản trị tri thức `91dba9c`. Cả năm nhánh đã có trên GitHub, xem [bảng tra nhánh](../branch-map.md). Nhánh chứng chỉ `742ca0d` là tổ tiên của develop và phương án sửa đã hủy. Các worktree nguồn giữ thay đổi local và theo dõi bản đã xuất bản. Các phép thử dùng PostgreSQL thử nghiệm và nguồn tri thức tổng hợp.

**19/12/2026 · Tích hợp Agent specs và bàn giao nhánh Git** · Người dùng yêu cầu merge specs vào develop, push nhánh mới và nhả nhánh sau mỗi lượt. Nhánh `feature/agent-specs-handoff` chứa specs `5d769d0` và quy tắc mới trong Agent.md, CONTRIBUTING.md, skill vetra-feature-branch. [Báo cáo](../../reports/agent-git-handoff.md) ghi 12 tệp trùng phần specs, 417 đường dẫn giao với checkout toàn nhánh và bản sao lưu 439 tệp. Cây review riêng ở ổ E giữ nhánh specs trống. Kiểm SHA remote và detached HEAD khi bàn giao. Giữ nguyên công việc ở cây E gốc, chỉ cập nhật Agent.md theo yêu cầu. Specs vẫn chờ duyệt thiết kế.

**19/12/2026 · Agent 001–007 · Dự thảo chờ duyệt** · Nhánh `feature/002-agent-specs` từ `742ca0d`, worktree `C:/Users/Acer/.codex/worktrees/002-agent-specs/VetraDeepfake`. [Hồ sơ duyệt](../../specs/agent/README.md) · [48 tình huống](../../specs/agent/examples.md) · [Chỉ số](../../specs/agent/metrics.md) · [Biên bản và lệnh kiểm](../../specs/agent/review.md). Đã đồng bộ 001 và soạn 002–007. Spec Kit `check-prerequisites.ps1 -RequireSpec -RequireTasks -IncludeTasks -Json` nhận 7/7 mốc. Python và jsonschema kiểm 12 cặp schema và mẫu, 220 dòng, 24 biến thể sai, 512 tổ hợp logic và 48 ca mã dựng. 94 task vẫn mở. Chưa triển khai, chưa đo sản phẩm, chưa có nhãn độc lập, chưa phát hành nguồn. Người dùng đã cho phép commit cục bộ tài liệu. Worktree Codex chuyển sang detached HEAD để nhả nhánh cho người dùng checkout. Không push hoặc merge. Tiếp theo chờ duyệt nghĩa FIRST, dừng mọi PAUSE ở bộ mới, quyền K05 và giao thức đo. Khi được yêu cầu triển khai, khóa 002 và 007 trước, ưu tiên 001 US1–US2, 003, 004 và mẫu nền 006. Không động vào training hoặc mã sản phẩm trong lượt này.

**19/12/2026 · Git · Đã push Vee và merge vào develop** · Theo yêu cầu người dùng, nhánh 001-vee-integration đã được push tại 1e36535, gồm mã tích hợp Vee 8bd4b05 và quy tắc Git. Đã merge và push develop tại 0a8fc41. main giữ nguyên 165d326. Nhánh mới dùng feature/ cho tính năng hoặc bổ sung chức năng, fix/ cho sửa lỗi; Agent.md, CONTRIBUTING và skill cùng script đã đồng bộ. Năm kiểm thử Git, Ruff, build frontend và 42 tệp gốc đều qua. [CI của merge](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/50349390575). Worktree tích hợp hiện ở develop tại C:/Users/Acer/.codex/worktrees/develop-integration/VetraDeepfake. Thư mục gốc E:/NCKH 2026-2027/VetraDeepfake giữ nguyên nhánh và mã đang sửa, chỉ đồng bộ quy tắc Git và bàn giao. Chưa được phép merge main; cần người dùng review và đồng ý rõ ràng. Agent và training không thay đổi.

**19/12/2026 · Vee ghép backend · Chờ review** · Nhánh 001-vee-integration từ develop 150726a, worktree C:/Users/Acer/.codex/worktrees/develop-integration/VetraDeepfake. [Phạm vi](../../specs/frontend/001-frontend-experience/integration.md) · [Bằng chứng](../../reports/vee-integration.md). Khung Vee mới trên HTTPS dùng tài khoản và lịch sử máy chủ, câu hỏi có ID và version, đề xuất–xác nhận, chốt–mở sửa, quyền, phản hồi và bản rút gọn. Hai bài HTTPS qua trong 123,79 giây, npm test, build, Ruff, Prettier và diff --check qua. Đã kiểm lịch sử 13 hồ sơ. Đã mở hồ sơ mẫu trong trình duyệt để người dùng xem. Còn giữ đường Vite ngoại tuyến. Suy luận thật, agent và training không thay đổi. Chưa commit, push hoặc merge.

**18/12/2026 · Rà soát frontend sau tích hợp develop** · [Báo cáo](../../reports/frontend-backend-audit.md) xác nhận frontend Vee mới chưa nối toàn bộ backend. Bản HTTPS vẫn có ServerCases/Verification riêng, AccountPage/Review dùng dữ liệu tab. Chromium tái hiện tài khoản tách, Vee chốt không gửi API và hướng dẫn hiện trước bước công bố. Bộ câu hỏi ca 01 có callback trong frontend nhưng FIRST trên backend. Chưa sửa mã sản phẩm hoặc task, chưa commit hoặc push. Tiếp theo đồng bộ frontend/001 T005, T011, T015, T020, T027 với phiên và dữ liệu máy chủ trước khi coi UI mới đã tích hợp. Agent và training không thay đổi.

**18/12/2026 · Tích hợp Git theo yêu cầu người dùng** · Đã push 22 nhánh ban đầu và tạo develop từ snapshot 415 tệp thay đổi của thư mục chung. Tất cả nhánh cũ cùng ở 165d326 và đều là tổ tiên của develop, main giữ nguyên. Mã đã lưu tại cf56e78, sửa đóng gói baseline tại f73aaad. [Danh sách và kiểm chứng](../../reports/git-develop-integration.md). Backend 88/88 gồm HTTPS, bộ CPU 30 ca được kiểm thành công, build, npm test, Ruff và 42 checksum gốc qua. CI GitHub sau sửa checksum xanh. Worktree develop ở C:/Users/Acer/.codex/worktrees/develop-integration/VetraDeepfake. Thư mục gốc E:/NCKH 2026-2027/VetraDeepfake giữ nguyên thay đổi chưa commit và index để các phiên khác tiếp tục. Các yêu cầu chờ review trước đó đã được tích hợp vào develop theo chỉ định lần này. Chưa merge vào main.

**18/12/2026 · M1A T010 · Đã đo nhóm tần số** · Nhánh `003-m1-frequency`, gốc `165d326`. [Báo cáo](../../reports/m1-frequency-44.md) và [lệnh tái lập](../../training/AP-RUNS.md). Ba job riêng tư `vetra-ap-fft44`, `vetra-ap-dct44`, `vetra-ap-haar44` v1 COMPLETE, không cần gửi lại. Đã kiểm năm phiên seed 44 và 357 epoch trong `artifacts/ap-runs/frequency44/verified.json`, 26 kiểm thử CPU qua. E03 dẫn đầu tạm thời với 125 TP và 51 FP. Tiếp tục [T008–T010](../../specs/training/models/M1/experiments/M1A/tasks.md) cho E05–E07, rồi chọn hai nhóm cho E08. Còn thử thuật toán và xác nhận ứng viên cuối với đối chứng trên seed 44, 45, 46. Chưa khóa M1 hoặc chấm test. Giữ nguyên thay đổi của các phiên khác. Chưa commit hay merge.

**18/12/2026 · backend/006 và frontend/004 · Chờ review** · Nhánh `006-case-investigation`, gốc `165d326`. [T001–T003](../../specs/backend/006-case-investigation/tasks.md) gồm bốn API chỉ đọc, lọc, truy vết và xuất chín trường trong tổ chức. [88/88 ca qua](../../reports/acceptance.md), build, npm test, Ruff và Prettier qua. [Giao diện](https://127.0.0.1:8443/#van-hanh) yêu cầu operator và TOTP, chưa có tài khoản vận hành trên cụm phát triển. Xem [runbook](../../backend/RUNBOOK.md) và ảnh mẫu cục bộ trong `artifacts/review-006/`. Giữ m06. T004–T006 hoãn cùng cursor theo snapshot và kiểm xuất mở rộng. Không sửa agent và training. Cây làm việc còn thay đổi của nhiều lượt, chưa commit hoặc merge. Chờ người dùng review và đồng ý rõ ràng trước khi merge vào main.

**18/12/2026 · training/003 T011–T012 · Dừng sớm** · Nhánh `003-early-stopping`, tiếp nối công việc `003-m1-experiments`, cùng gốc `165d326`. [Kết quả M1 seed 44](../../reports/m1-comparison.md) và [quy trình mới](../../training/AP-RUNS.md). Hai run riêng tư `vetra-ap-rgb44` và `vetra-ap-srm44` v1 COMPLETE. Không gửi lại. Đã kiểm 141 epoch, 23 kiểm thử CPU qua. E01 dừng 79, E04 dừng 62. Chưa chọn M1, chưa train M2 bằng lịch mới, chưa chuyển Fusion. E02, E03, E03-W đã đo ở đợt sau. Còn các biến thể optimizer/loss và cặp E-A/E-B ở hai LR. Chỉ dùng seed 44 đã chạy lại nếu cùng mã, dữ liệu và giao thức. Các phiên khác thay đổi nhánh trong cùng thư mục, kiểm tra Git trước khi sửa. Chưa commit.

**18/12/2026 · backend/005 · Chờ review** · Nhánh `005-media-evidence`, gốc `165d326`. [T001–T004 và T007](../../specs/backend/005-media-evidence/tasks.md) đã kiểm trên mẫu. [83/83 ca](../../reports/acceptance.md) gồm HTTPS, PostgreSQL, kiểm phiên bản cũ, sáu mẫu, từ chối đổi hash và ID. Build, npm test, Ruff qua. [Chạy tại máy](https://127.0.0.1:8443/) theo [runbook](../../backend/RUNBOOK.md). Giữ m06, chưa thay schema. Dùng lượt mẫu mới để kiểm tua. T005–T006 chờ quyết định lưu media và T008 chờ 010 T008. Không sửa agent hoặc training. Cây làm việc chung còn thay đổi từ các lượt trước. Chưa commit hay merge, cần người dùng review và đồng ý rõ ràng trước khi merge vào main.

**18/12/2026 · backend/002 T007 · Chờ review** · Nhánh `002-otp-exception`, gốc `165d326`. [64 ca qua](../../reports/acceptance.md) gồm PostgreSQL và Chromium. [Thử mẫu 03](https://127.0.0.1:8443/) theo [runbook](../../backend/RUNBOOK.md). Cảnh báo OTP xuất hiện trước khi mở phiên. AUTH trực tiếp có từ đầu giữ PAUSE và 0 câu. Khi có muộn, giữ số câu đã phát và đóng câu chờ. [T008](../../specs/backend/002-verification-policy/tasks.md) chờ 005 T004, 010 T009 và bộ trích được duyệt. Không sửa agent hay training. Chưa commit hoặc merge, chờ người dùng review và đồng ý trước khi merge vào main.

**18/12/2026 · agent/001 · Bản nháp chờ duyệt** · Nhánh `001-agent-orchestration` từ `165d326`. [Ba quyết định phạm vi](../../specs/agent/README.md) · [Đặc tả Vee](../../specs/agent/001-agent-orchestration/spec.md) · [Ca kiểm](../../specs/agent/001-agent-orchestration/quickstart.md). Spec Kit đã nhận đủ tài liệu, kiểm liên kết và ánh xạ 11 yêu cầu, 7 tiêu chí, 16 ca dự kiến, 22 task còn mở. Chưa triển khai hoặc chạy AG01–16. Sau duyệt, bắt đầu [T001–T002](../../specs/agent/001-agent-orchestration/tasks.md) bằng cách kiểm lại ngoại lệ OTP của 002 T007 và khóa bộ thử. Nhiều phiên cùng đổi nhánh trong thư mục này. Kiểm nhánh và đặt SPECIFY_FEATURE_DIRECTORY theo đường dẫn agent trước khi tiếp tục. Chưa commit hay merge.

**18/12/2026 · backend/002 · Chờ người dùng review** · Nhánh `002-verification-policy`, gốc `165d326`. [Hồ sơ máy chủ](https://127.0.0.1:8443/) · [Cách chạy](../../backend/RUNBOOK.md) · [Hợp đồng và điểm mở rộng](../../specs/backend/002-verification-policy/integration.md) · [Nghiệm thu](../../reports/acceptance.md). Đã nối phiên, lịch sử quyết định, phản hồi và quyền góp mã với frontend trên PostgreSQL m06. Chỉ dùng nguồn minh họa, không gọi mô hình sinh văn bản. 58/58 ca pytest qua, gồm kiểm trình duyệt HTTPS. npm run build, npm test và Ruff đều qua. Phần tích hợp nguồn thực chờ 005 và gói đã kiểm. Không sửa agent hoặc training. Quy tắc [vetra-feature-branch](../../.agents/skills/vetra-feature-branch/SKILL.md) yêu cầu người dùng review và đồng ý rõ ràng trước khi merge vào main. Chưa commit. Nhiều thay đổi từ các mốc trước còn nằm trong cùng thư mục. Soát phạm vi từng tệp trước khi chuẩn bị commit.

**18/12/2026 · backend/001, 004 T003, frontend/005 T003** · Nhánh `001-analysis-api`, gốc `165d326`. [45 ca qua](../../reports/acceptance.md) gồm Chromium và PostgreSQL. [Ứng dụng](https://127.0.0.1:8443/) dùng HTTPS tự ký. Kiểm cổng và [hướng dẫn](../../backend/RUNBOOK.md) trước khi chạy lại. Đã ghi gói fixture, giữ migration m06. [001 T003](../../specs/backend/001-analysis-api/tasks.md) chờ gói suy luận đã kiểm. Chỉ nhận sáu video mẫu. Không mở upload riêng hoặc xử lý dữ liệu thật. Có [skill tạo nhánh](../../.agents/skills/vetra-feature-branch/SKILL.md) cho mỗi yêu cầu phát triển mới. Nhiều phiên đã đổi nhánh trong cùng thư mục, kiểm git status và nhánh trước khi ghi. Chưa commit.

**18/12/2026 · training/003 · Gộp nhóm thử nghiệm theo kênh** · Nhánh `003-single-channel-training`, HEAD `165d326`. [Mục lục](../../specs/training/README.md) có năm mô hình M0–M4. Mở [M1](../../specs/training/models/M1/plan.md) hoặc [M2](../../specs/training/models/M2/plan.md), sau đó vào `experiments/<mã nhóm>` để tra chi tiết. Mã CLI, artifact và trạng thái cũ giữ nguyên. Tiếp theo [002 T003](../../specs/training/002-media-branches/tasks.md) kiểm điểm đóng băng, [M1 T001](../../specs/training/models/M1/tasks.md) và [M2 T001](../../specs/training/models/M2/tasks.md) kiểm tập so sánh. Biến thể bổ sung trong kế hoạch là đề xuất. Chưa chạy job hoặc chọn cấu hình mới.

**18/12/2026 · training/002–004 · Chọn M1, M2 và train lại Fusion** · [Kiến trúc mục tiêu](../../specs/training/README.md) và [tiêu chí chọn](../../specs/training/model-selection.md) đã cập nhật. Giữ V1/V2 làm đối chứng. Chưa khóa cặp mới, chưa triển khai OOF hay chạy job. Tiếp theo kiểm cache và xuất điểm ở [002 T003](../../specs/training/002-media-branches/tasks.md), thực hiện [003 T005–T010](../../specs/training/003-single-channel-training/tasks.md), rồi [004 T004–T009](../../specs/training/004-fusion-evaluation/tasks.md). Các nhánh cùng HEAD `165d326`, đã trở về `003-single-channel-training`.

**18/12/2026 · training/003 · M0 và kế hoạch M1** · Nhánh `003-single-channel-training`, HEAD `165d326`. Đã bổ sung [M0](../../specs/training/models/M0/spec.md) và [kiểm lại V1](../../reports/m0-metadata.md). [Ma trận M1](../../specs/training/m1-comparison.md) tách ba phương pháp khỏi tên kiến trúc. Tiếp theo [T005](../../specs/training/003-single-channel-training/tasks.md) kiểm nguồn trọng số Xception, EfficientNet-B0 và ResNet18 trước khi ghép cặp. M1C vẫn dùng nhánh `003-media-branches` khi triển khai. Screen02 là thử nghiệm SmallCNN riêng. Chưa chạy ma trận, không gửi job mới.

**18/12/2026 · training/003 · M1A screen01** · Nhánh `003-single-channel-training`, HEAD `165d326`. [Kaggle v1](https://www.kaggle.com/code/legiahung2908/vetra-m1a-screen01) COMPLETE. [Báo cáo và lệnh](../../reports/m1a-screen01.md) · [Checklist](../../specs/training/models/M1/experiments/M1A/tasks.md). T003, T005, T006 xong. E01, E02 cùng 5 epoch và seed 44. Giữ V1. Không gửi lại screen01. Tiếp theo T007 với `python training/package_cached_train.py M1A screen02 --screen E03 E03-W E04` sau khi kiểm job, tài nguyên và cache. Lệnh chỉ đóng gói. So với E01 đã lưu trong `artifacts/m1a-experiments/screen01-v1/M1A`. Chưa dùng calibration hay test cho vòng sàng lọc.

**18/12/2026 · training/003 · M1A** · Nhánh `003-single-channel-training`, HEAD `165d326`. [Kế hoạch đặc trưng và thuật toán](../../specs/training/models/M1/experiments/M1A/plan.md) giữ V1 làm đối chứng. Đã kiểm Spec Kit, 71 liên kết và số liệu validation. [Công việc tiếp theo](../../specs/training/models/M1/experiments/M1A/tasks.md) gồm T003 kiểm hash sai và T005–T006 khóa đối chứng, tách train và validation khỏi các tập giữ riêng. Chưa triển khai hay chạy các thử nghiệm mới.

**18/12/2026 · M1A chạy riêng** · Giữ [split 44](../../reports/data-split.md) và cache 2 FPS khi so với V1. Đã [đếm nhãn hình sau lọc](../rut_kinh_nghiem/README.md) trên 13.810 clip. Khi thử cấu hình mới, chọn bằng validation và giữ nguyên test chính thức.

**18/12/2026 · tài liệu training/002–004** · Nhánh `003-single-channel-training`, HEAD `165d326`. [Mục lục theo mô hình](../../specs/training/README.md) dẫn tới tám bộ đặc tả, kế hoạch và công việc trong `specs/training/models/`. Đã kiểm Spec Kit cho 12 thư mục và 379 liên kết cục bộ. Khi tiếp tục, chọn nhánh theo bảng bên dưới và đọc checklist của mô hình cùng task gốc. M2A V2 vẫn còn dở, M2A-VI chờ quyền và bộ đọc audio. Lần cập nhật này chỉ sửa tài liệu.

**18/12/2026 · training/003 · so sánh nhánh hình trên validation** · [Kết quả M1A, M1B, M1C](../rut_kinh_nghiem/README.md). V1 vẫn dẫn đầu trong các cấu hình có số đo. Chưa có phép so sánh optimizer trên cùng M1A. Chưa gửi job mới.

**18/12/2026 · training/003 T003–T004 · rà M1A** · Nhánh `003-single-channel-training`, HEAD `165d326`. V1 và V2 đều có checkpoint khớp SHA-256 và probe OK. [Đối chiếu hai ngưỡng V1](../rut_kinh_nghiem/README.md) từ điểm đã lưu. Giữ V1 làm đối chứng. Khi nghiệm thu T004, kiểm riêng bằng chứng từ chối checkpoint sai hash cho M1A. Không chạy lại train.

**18/12/2026 · 009-backend-foundation · backend/009 + 004** · [Hướng dẫn](../../backend/RUNBOOK.md) · [Nghiệm thu](../../reports/backend-009-004.md). Đã triển khai PostgreSQL 15.14 riêng tại 127.0.0.1 cổng 55439, vetra và vetra_test cùng m06. Kiểm HTTPS 8443, 9 đường dẫn và 36 test qua. Kiểm cổng trước khi chạy lại. Chưa có tài khoản mẫu trong DB phát triển. Tiếp theo backend/001 với worker dựng, sau đó [004 T003](../../specs/backend/004-identity-consent/tasks.md) nối frontend/005. Chưa nhận media thật, chưa chốt TTL. Không thao tác agent hay training.

**18/12/2026 · training/003 · M1**. Đã đo [M1A V1](https://www.kaggle.com/code/legiahung2908/vetra-m1a-v1-alerts) và [M1B](https://www.kaggle.com/code/legiahung2908/vetra-cached-m1b-imagenet01). Giữ M1A V1 làm đối chứng. Tái dùng artifacts/m1a-measured/m1a_scores.json và m1a_alerts.json, không cần chạy lại. Xem [nhật ký](../rut_kinh_nghiem/README.md).

**18/12/2026 · Kaggle V1/V2 phiên bản 1 đã hết thời gian.** Đã tải output còn lại vào artifacts/vetra-result-1 và kiểm hash của manifest, scores.csv và các checkpoint có báo cáo. V1, Fusion V2 và M1A V2 đã xong. M2A V2 dừng sau epoch 4, có best.pt tạm nhưng thiếu train_report.json. Nếu tiếp tục chỉ chạy riêng M2A cân lớp theo [cache](cache-kaggle.md). Không gửi lại toàn bộ job. Xem [so sánh Fusion](../rut_kinh_nghiem/README.md).

18/12/2026 · Backend · Nhánh `009-backend-foundation` từ main 165d326. Đã cập nhật [001–008 và nền 009](../../specs/backend/README.md), [mô hình PostgreSQL](../../specs/backend/009-backend-foundation/data-model.md) và [ngữ cảnh ba tầng](../../specs/backend/009-backend-foundation/contracts/context.md). Chạy check-prerequisites.ps1 -RequireSpec -RequireTasks -Json qua 9 mốc. Kiểm 25 quan hệ ENG03, 26 thao tác OpenAPI, 366 liên kết tại thời điểm kiểm và JSON Schema context với 3 mẫu đúng, 12 mẫu sai. Tiếp theo [009 T001–T005](../../specs/backend/009-backend-foundation/tasks.md) và phần danh tính 004, sau đó nhận việc 001 bằng mẫu. Chưa tạo CSDL, chạy 40 ca dịch vụ, triển khai agent hoặc thay đổi train. Cần chốt hạn lưu trước khi nhận tệp thật. Các thay đổi frontend và training có sẵn vẫn nằm trong working tree.

18/12/2026 · Frontend 001 · Bước 3 và 4 dùng chung khung video và Vee với bước 2. Mức rủi ro và nút thao tác nằm ngoài phần cuộn. Đã kiểm bố cục ở 8 kích thước màn hình. Tiếp theo kiểm trên thiết bị thật.

18/12/2026 · Frontend 001 · Vee căn giữa, tăng kích thước theo màn hình. Các bước hỏi và xác nhận dùng chung khung khi có hội thoại. Đã kiểm 8 kích thước và bộ test frontend. Tiếp theo kiểm bàn phím ảo trên thiết bị thật.

18/12/2026 · Frontend 001 · Bước 2 giữ video, câu hỏi và ô nhập trong cùng màn hình. Lý do và tùy chọn mở qua hộp thoại. Build và npm test qua. Tiếp theo kiểm thử bàn phím ảo trên thiết bị thật.

Frontend 001 · Bước 2 ghép video và quyền riêng tư bên trái, chat và giải thích bên phải. Sáu câu hỏi có lý do riêng. Đã kiểm Chromium với dữ liệu mẫu. Tiếp theo thử khả năng tìm lại bằng chứng khi đang trả lời trên điện thoại.

Frontend 001 · Bước 2 ưu tiên chat 56%, câu hỏi 19–22 px, nhập nhiều dòng với Shift + Enter. Đã thử hội thoại mẫu trên Chromium. Tiếp theo thử với người dùng thật.

Frontend 001 · Bước 2 đặt video và bằng chứng bên trái, chat Vee bên phải. Quyền riêng tư và giải thích ở hàng dưới. Từ 880 px trở xuống chuyển sang một cột. Đã kiểm 360–1440 px bằng dữ liệu mẫu.

Frontend 001 · Đã bỏ ba dòng chữ cạnh Vee, giữ 10 trạng thái và nút dừng. Kiểm khung chat trống chữ, căn giữa ở 360, 768 và 1440 px. Tiếp theo thử với người dùng.

**001-frontend-experience · [Vee tròn](../../specs/frontend/001-frontend-experience/context-chat.md)** · Chân dung SVG 10 trạng thái, chuyển động lặp, có tạm dừng và giảm chuyển động. Build và npm test qua. Tiếp theo thử cảm nhận với người dùng thật. Không thay đổi train.

**001-frontend-experience · Vee** · [Giao diện hội thoại](../../specs/frontend/001-frontend-experience/context-chat.md). Đã thay Mầm bằng Vee, mở rộng chat và cập nhật slogan. Build và npm test qua. Tiếp theo thử mức hiểu bằng chứng với người dùng. Không can thiệp train.

**Trước khi chạy lại training/002–004**, kiểm [cache Kaggle riêng tư](cache-kaggle.md) và [nhật ký](../rut_kinh_nghiem/README.md). Không push lại job đang chạy hoặc tạo lại phần đã hoàn tất.

**001-frontend-experience · frontend/002–006** · [Giao diện](../../specs/frontend/README.md) · [Backend 004–008](../../specs/backend/contracts-v2.md) · [19 ca hợp đồng chưa chạy](../../specs/backend/contract-tests.md). Bản mẫu chỉ duy trì trong tab, có năm clip giọng dựng và một ca thiếu kênh. Từ #admin chọn Kiểm tra hồ sơ cho luồng chuyên viên. Tiếp theo triển khai backend/004 và kiểm quyền máy chủ trước khi mở media thật. Không thay đổi train.

**17/12/2026 · 001-frontend-experience** · [Tài khoản và giám sát](../../specs/frontend/001-frontend-experience/accounts-monitoring.md). Đã thử 5 tài khoản mẫu, 18 hồ sơ, đăng ký, tách dữ liệu, giám sát và cảnh báo. [Nghiệm thu](../../reports/acceptance.md). Build và npm test qua. Tiếp theo kiểm phân quyền thật backend/003, telemetry operations/001, khảo sát SC03 và SC06. Không thao tác train.

**17/12/2026 · 001-frontend-experience** · [Tổng quan, 13 vị trí quan sát, âm thanh và Mầm](../../specs/frontend/001-frontend-experience/admin-evidence.md). [Kết quả](../../reports/acceptance.md) và [HAX](../../reports/hax.md). Build và npm test qua. Tiếp theo kiểm thiết bị thật, trình đọc màn hình, thử hiểu lý do và xác thực quyền khi có backend. Không thay đổi job train.

**17/12/2026 · 001-frontend-experience** · [Phân tích tám vùng mặt và bảy mục quản trị](../../specs/frontend/001-frontend-experience/admin-evidence.md). [Build và kiểm thử](../../reports/acceptance.md) qua. Admin trên dev trong bộ nhớ, ca 10/14 dùng chung trạng thái với User. Tiếp theo nối quyền backend/003, operations/001, kiểm trình đọc màn hình và chỉ dựng bản đồ mới khi có bằng chứng khớp video. Không đổi phiên train.

**17/12/2026 · frontend/001 · Mầm** · 001-frontend-experience. [Thiết kế bốn bước](../../specs/frontend/001-frontend-experience/context-chat.md) và [kết quả](../../reports/acceptance.md). npm run build và npm test qua. US3–US4 sử dụng video dựng và luật minh họa. Tiếp theo kiểm khả năng hiểu và đối chiếu chính sách trước khi nối backend/002. Không thay đổi job train.

**17/12/2026 · frontend/001 · User và Admin** · Nhánh 001-frontend-experience. Xem [18 ca HAX](../../reports/hax.md). Build và npm test qua sau khi tách #admin trên Vite dev. Mở trong cùng tab để thử R1 → R2 → thu hồi rồi chọn Về Vệt. Đã có bản mẫu một phần T016–T019, T023 và T026. Tiếp theo kiểm trình đọc màn hình và tích hợp quyền dịch vụ trước khi dùng dữ liệu thật. Không đổi phiên train.

**17/12/2026 · Frontend** · Nhánh `001-frontend-experience` từ main `165d326`. Đã viết [frontend/001](../../specs/frontend/001-frontend-experience/spec.md) và [27 task](../../specs/frontend/001-frontend-experience/tasks.md). Spec Kit kiểm tra đủ spec và tasks. Đã dựng T001–T004, T006–T008, T012–T014. [Build và kiểm thử](../../reports/acceptance.md) qua trên bản cục bộ. Tiếp theo có thể làm T016–T019 với mẫu. Chờ dịch vụ cho T005, T009–T011 và phần còn lại T015. Khi tiếp tục train kiểm tra git status và nhánh 003-media-branches trước. Không thay đổi job.

**Cấu trúc specs 17/12/2026** · [11 mốc theo 5 mảng](../../specs/README.md) đã qua kiểm tra Spec Kit. [Training](../../specs/training/README.md) tách trích xuất và train đơn kênh. Tên nhánh train giữ nguyên theo bảng dưới. Khi chuyển mốc, chọn đường dẫn mới theo [hướng dẫn](../../CONTRIBUTING.md).

Trước khi train, đọc [mục tiêu V1–V3](metrics.md). Ghi phiên bản mục tiêu và hash manifest vào nhật ký run.

**Bàn giao 17/12/2026 · [Kaggle V1/V2](https://www.kaggle.com/code/legiahung2908/vetra-lavdf-v1-v2).** Đọc kết quả mới nhất ở cuối trang và [nhật ký](../rut_kinh_nghiem/README.md) trước khi làm. Không push lại khi job còn chạy. Xem [split](../../reports/data-split.md). SEA-Spoof đã gửi email và form, chờ tác giả duyệt và xác nhận Kaggle riêng tư. Không gửi trùng.

Job Kaggle phiên bản 1 dùng [run_v12.py](../../training/run_v12.py) đóng gói bởi [kaggle_v12.py](../../training/kaggle_v12.py). Kiểm tra hoặc thu hồi output bằng `python training/collect_v12.py 1` trong môi trường đã xác thực Kaggle, thêm `--wait` để đợi. Kiểm tra tiến trình hiện hữu trước. Không lưu key trong mã. CSV tại data/private/lavdf-dev44 là bản metadata, không kèm clip.

## Cần bao nhiêu dataset?

Theo [sổ dữ liệu](../../data/DATASETS.md), **1 bộ đủ cho vòng đầu, 2 bộ dùng để train nếu làm cả tiếng Việt, 2 bộ khác chỉ để test**. Balanced và bản đầy đủ là hai phiên bản LAV-DF. Chạy riêng và tạo manifest mới khi đổi phiên bản.

| Thứ tự và nhánh Git | Căn cứ | Sản phẩm |
|---|---|---|
| 1. `002-data-protocol` | [training/001 T001–T003](../../specs/training/001-data-protocol/tasks.md) | Inventory, manifest và báo cáo split LAV-DF |
| 2. `003-media-branches` | [training/002 T001–T003](../../specs/training/002-media-branches/tasks.md) | Cache, điểm M1C Xception và M2B AASIST-L đóng băng |
| 3. `003-single-channel-training` | [training/003 T003–T010](../../specs/training/003-single-channel-training/tasks.md) | M0 kiểm tra lệch nguồn, chọn một M1 và một M2 trên validation |
| 4. `004-fusion-evaluation` | [training/004 T001–T009](../../specs/training/004-fusion-evaluation/tasks.md) | Đối chứng V1/V2, tạo điểm ngoài fold, train lại M3 và M4 rồi kiểm định |
| 5. `003-sea-spoof-vi` | Mở rộng training/003 | SEA-Spoof vi → biến thể M2A tiếng Việt |
| 6. `004-mozaic` | Mở rộng training/004 | MOZAIC → đánh giá chéo bộ hình và tiếng |
| 7. `004-radar-vi` | Mở rộng training/004 | RADAR 2026 VI → so sánh hai bản M2A |
| Song song · `001-frontend-experience` | [frontend/001](../../specs/frontend/001-frontend-experience/plan.md) | Giao diện cục bộ, ca mẫu và tích hợp backend, frontend/002 và operations/001 |
| Backend · `009-backend-foundation` | [backend/009 T001–T020](../../specs/backend/009-backend-foundation/tasks.md) | Nền dữ liệu, phiên, quyền, chống trùng và xóa. Làm danh tính 004 trước luồng nhận việc 001. |

Các bước 5–7 theo kế hoạch dữ liệu. Bổ sung tiêu chí và task vào spec liên quan khi triển khai phần mở rộng. Bước 6 có thể chạy sau bước 4 độc lập với bước 5.


## 1. Khóa split

- Đọc [kiểm định](../../data/LAV-DF-KAGGLE-AUDIT.md). Đối chiếu 18.212 clip trước lọc gồm 10.626 train, 4.134 dev và 3.452 test. Lập [inventory](../../training/inventory.example.csv) trong data/private. Ghi quyền theo nguồn và lý do loại riêng. Lấy `modify_video → y_v`, `modify_audio → y_a` từ metadata.json. Dùng original hoặc file của clip gốc làm khóa nguồn. Gom cả các nguồn nối qua người chung vào cùng group_id.
- Giữ test công bố, đổi dev thành validation, lấy calibration từ train theo nhóm với seed 44. Cần chuyển metadata thành [manifest](../../training/manifest.example.csv) giữ split này. Lệnh split.py trong [runbook](../../specs/research-runbook.md) chỉ dùng khi tự chia mới. Ghi sai khác với training/001/T002 và cập nhật spec khi áp dụng cách giữ split công bố.
- Khi còn chỉnh cấu hình, dành thêm nhóm từ train làm test tạm, loại test công bố khỏi manifest thử. Khi đã chốt, thay test tạm bằng test chính thức, giữ nguyên ba tập kia và chạy lại các bước 2–4 trong thư mục mới. Ghi rõ phiên bản trong báo cáo.
- Header `clip_id,path,group_id,split,y_v,y_a`. Path tương đối bên trong thư mục CSV. Kiểm file trùng byte và giao người, nguồn, nhóm giữa mọi cặp split. Thiếu mã người thì chưa nghiệm thu độc lập danh tính. Ghi hash, seed, số người, nguồn, nhóm, clip và bốn ô V0A0/V1A0/V0A1/V1A1 theo split vào reports/data-split.md. Chỉ cân lớp ở train.

## 2. Kiểm môi trường và trích xuất

PowerShell từ gốc repo trong môi trường Python có [dependencies](../../training/requirements.txt). Dùng thư mục run mới. Các khối sau dùng chung biến trong một phiên.

```powershell
$r = 'artifacts/lavdf-v1-dev-01'
$m = 'data/private/manifest.csv'
Get-FileHash $m -Algorithm SHA256
ffmpeg -version
ffprobe -version
python -c "import torch,torchvision,cv2,sklearn; print(torch.__version__,torch.cuda.is_available())"
python training/assets.py --dir artifacts/models
python training/pipeline.py analyze --models artifacts/models --clip tests/fixtures/example/probe.mp4 --fps 2 --batch 1 --out "$r/probe"
python training/pipeline.py extract --manifest $m --models artifacts/models --out "$r/cache" --fps 2 --batch 1
```

Kiểm digest trọng số, hash và thời lượng probe, số cửa sổ và mốc thời gian trong clip.json. Đối chiếu index.json và scores.csv với manifest. Đếm clip dùng được theo từng kênh và đủ đôi, lý do mất kênh và số lớp còn lại theo split. Dừng nếu thiếu lớp cho đích học.

## 3. Train đơn kênh

M0 dùng metadata với nhãn OR để phát hiện lệch nguồn. M1A/M1B học y_v, M2A học y_a. Chọn checkpoint theo AP validation. Chạy M1B cuối nếu đủ tài nguyên và có trọng số ImageNet.

```powershell
python training/train.py --cache "$r/cache" --model M0 --out "$r/M0"
python training/train.py --cache "$r/cache" --model M1A --epochs 25 --patience 5 --batch 2 --accumulate 4 --seed 44 --out "$r/M1A"
python training/train.py --cache "$r/cache" --model M2A --epochs 25 --patience 5 --batch 2 --accumulate 4 --seed 44 --out "$r/M2A"
python training/train.py --cache "$r/cache" --model M1B --epochs 10 --tune 5 --patience 5 --batch 2 --accumulate 4 --seed 44 --out "$r/M1B"
python training/predict.py --run "$r/M1A" --clip tests/fixtures/example/probe.mp4 --fps 2 --out "$r/m1a_probe.json"
```

M0 lưu tham số JSON. Với từng CNN, so SHA-256 best.pt với train_report.json, lặp predict với run tương ứng trên clip ngoài train. Kiểm từ chối hash sai trên bản sao. Probe chỉ kiểm nạp lại.

## 4. Fit và kiểm định Fusion

Với cặp mới, làm theo [kế hoạch 004](../../specs/training/004-fusion-evaluation/plan.md) sau khi 003 bàn giao `selection.json`. Cần tách bước fit khỏi đọc test và kiểm phiên bản hai nhánh khi suy luận.

### Lệnh hiện có cho đối chứng V1/V2 trên tập phát triển

Từ V1, kiểm tra [FPR ≤ 2%](metrics.md) trong fusion_alerts của paired_test.json. Ngưỡng 0,5 dưới đây chỉ dùng đối chứng.

Một lần fit học cả M3/M4 từ điểm M1C/M2B với nhãn OR. M4 dùng thêm q_v, q_a. Chọn theo validation, học nhiệt độ trên calibration, khóa ngưỡng 0,5 trước test.

```powershell
python training/pipeline.py fit --cache "$r/cache" --out "$r/fusion"
python training/evaluate.py --cache "$r/cache" --report "$r/fusion/fusion_report.json" --out "$r/paired_test.json"
```

Kiểm pipeline_id và hash manifest. Ghi reports/fusion-evaluation.md cho M1C, M2B, mean, soft_or, M3, M4 trên cùng clip. Báo coverage, lỗi bốn ô, macro-F1, Brier, AP, ROC-AUC, EER khi tính được. Bootstrap M4−M3 theo group_id. Bỏ khoảng 95% nếu synthetic hoặc dưới 10 nhóm test và ghi lý do.

**Kaggle** dùng [notebook](../../training/ENG03_Kaggle_v4.4.ipynb) và hướng dẫn trong [DATASETS](../../data/DATASETS.md). Trỏ MANIFEST tới CSV đã kiểm, bật USE_PRETRAINED, RUN_TRAINING, RUN_FUSION, đặt NAMES=['M0','M1A','M2A'], FPS=2. Kiểm tra dung lượng và lưu đầu ra riêng trước khi hết phiên.

## 5–7. Mở rộng và kiểm tra ngoài

5. Xin quyền SEA-Spoof, lọc vi, giữ test riêng và chia theo người/nguồn. Cần viết bộ đọc audio rời, kiểm nhãn và dùng 16 kHz, Log-Mel 64 dải như M2A. Train run riêng, giữ nguyên bản gốc. Muốn fine-tune từ M2A cần bổ sung nạp checkpoint vào train.py.
6. Khóa model, tiền xử lý và ngưỡng. Kiểm trùng người/nguồn MOZAIC với LAV-DF, ánh xạ hai nhãn, trích cùng cấu hình và chấm bốn ô bằng report đã khóa. Kiểm tra hỗ trợ đánh giá khác manifest trước khi chạy. Không fit lại trên MOZAIC.
7. Bổ sung suy luận audio rời, kiểm trùng với nguồn train và chấm hai M2A trên cùng 13.438 câu eval RADAR VI theo sổ dữ liệu. Ghi số bị loại và lý do. Không chọn ngưỡng trên RADAR.

## Cuối mỗi phiên

Cập nhật dòng bàn giao đầu trang. Ghi ngày, nhánh/commit, task, dataset, hash manifest, seed, FPS, lệnh, đường dẫn report, kết quả kiểm, điểm bị chặn và bước tiếp theo. Ghi bài học vào [nhật ký](../rut_kinh_nghiem/README.md).
