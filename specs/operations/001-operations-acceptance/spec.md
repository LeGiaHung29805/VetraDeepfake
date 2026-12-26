# operations/001 · Diễn tập vận hành và nghiệm thu thí điểm

## Bổ sung D10

[Đã duyệt D10 ngày 27/12/2026](../../agent/review-rag-llm-ci.md) · [CI-01 đến CI-06](vee-ci.md). Kết luận theo phạm vi, commit và tập ca đã duyệt. Thiếu ca, bằng chứng sai bản hoặc môi trường không an toàn phải chặn nghiệm thu. Số đo hiệu năng có đối chứng riêng.

[Giám sát trong 001](../../agent/001-agent-orchestration/implementation-review.md#một-nơi-điều-phối) · CI kiểm bằng chứng của 001 sau chạy. Ghi nhận riêng sai nghiệp vụ và thiếu dữ liệu quan sát. Không điều khiển phiên từ CI hoặc dashboard.

## Phạm vi hiện có

**Kế hoạch thử local đã duyệt** · [OPS-L1–L4 · Tải, lỗi và phục hồi trên localhost](local-review.md). Đã bổ sung [CI D10](vee-ci.md#bằng-chứng-triển-khai). Giữ riêng phần nghiệm thu vận hành.

**Trạng thái** Đã đặc tả · chờ triển khai/nghiệm thu. **Nguồn đối chiếu** 02 PID, 09 MLOps, 10 AgentOps, 11 Testing.

## User story US1 · Ưu tiên P1

Người vận hành có thể giải thích quyết định phát hành bằng số liệu và tái hiện sự cố theo trace.

## Điều kiện bắt đầu

Tích hợp người dùng và quản trị qua bước backend/003, bộ model và release đã ghim. Bàn giao trước bước này: [Duyệt nguồn, xuất bản và thu hồi tri thức](../../backend/003-knowledge-release/tasks.md).

## Yêu cầu chức năng và tiêu chí thành công

| Mã | Hành vi bắt buộc | Ca nghiệm thu độc lập |
|---|---|---|
| FR-01 | Trong backend/ triển khai monitoring/overview, traces và models/promote; ghi model, calibration, policy, release cùng điểm chuyển trạng thái. | SC-01 · Replay cùng snapshot cho cùng quyết định. Trace không ghi nguyên clip, transcript hoặc dữ kiện riêng tư. |
| FR-02 | Tính độ trễ, coverage theo kênh, attempts, explain_calls, lỗi và trùng; ghi mẫu số, cửa sổ quan sát và thiết bị. | SC-02 · Mô phỏng timeout, worker chết, retry và đổi model lỗi. Đối chiếu số liệu với sự kiện và diễn tập rollback. |
| FR-03 | Trong tests/ chạy contract test cho toàn bộ 26 thao tác, luồng 01/02/03/10/14, thiếu kênh, xóa dữ liệu và quyền quản trị. | SC-03 · Ghi expected/actual, phiên bản, dữ liệu, bằng chứng và trạng thái từng ca vào reports/acceptance.md. |
| FR-04 | Đối chiếu G2/G5 với tài liệu 06/11, tách đo thực nghiệm trên dữ liệu độc lập khỏi demo tổng hợp. | SC-04 · Biên bản ghi đạt/chưa đạt theo tiêu chí gốc, giới hạn GPU/Kaggle và quyết định thí điểm của người phụ trách. |

## Trường hợp biên

Khi mất telemetry đánh dấu partial và as_of; khi KB/LLM lỗi vẫn trả kết quả theo luật.

## Đầu ra để chuyển bước

### Module thực hiện

- [backend/app/model_registry](../../../backend/app/model_registry/README.md) — Quản lý gói mô hình.
- [frontend/src/features/admin/models](../../../frontend/src/features/admin/models/README.md) — Quản lý mô hình.
- [backend/app/monitoring](../../../backend/app/monitoring/README.md) — Trace và chỉ số vận hành.
- [frontend/src/features/admin/monitoring](../../../frontend/src/features/admin/monitoring/README.md) — Dashboard và tra trace.

### Điều kiện bàn giao

Biên bản nghiệm thu, báo cáo hồi quy và quy trình rollback. Người nghiệm thu chạy lần lượt các ca SC ở trên và ghi kết quả thực tế vào PR.
