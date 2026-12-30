# Kế hoạch tích hợp ngữ cảnh vào Orchestrator V2

[Phạm vi C01–C05](spec.md) · [Cơ sở lựa chọn](research.md) · [Tiến độ thực hiện](tasks.md) · [Mẫu để đọc](quickstart.md)

**P0 · Nhánh `feature/agent-vee-context-p0`**. [T001–T020](tasks.md) áp dụng cho hồ sơ thử trong 001. C04–C05 đã duyệt cho thử nghiệm riêng, chỉ dùng gói miễn phí đã xác minh. [Xem bằng chứng](../../../../reports/vee-context-v2.md) trước khi cân nhắc thay đổi sản phẩm.

## Summary

Đặt bộ nhớ vào phiên đã có của 001. Từ ảnh dữ kiện đã xác nhận, phân tích câu tiếng Việt thành một đề xuất để chủ hồ sơ kiểm. Sau một lệnh chuẩn, dựng lại dữ kiện còn hiệu lực trước khi áp luật và chọn thẻ. Đo riêng hiểu, ghi nhớ, sửa/rút, truy hồi và căn cứ. Ưu tiên hoàn tất một luồng SCREEN đi xuyên ba phần P0 trước khi mở rộng ra các tình huống còn lại.

```mermaid
flowchart TD
    U[Chủ hồ sơ] --> T1[OR-T1 · Kiểm quyền và phiên]
    T1 --> M[Ảnh hiện hành từ 001 và 002]
    M --> T2[OR-T2 · Luật 003]
    T2 -->|PAUSE| P[Trả cảnh báo ngay và giữ P1]
    T2 -->|Nhánh khác| Q[004 · Hỏi hoặc im lặng]
    Q --> T3[OR-T3 · Kiểm căn cứ và kho 005]
    T3 --> V[Trả V2 theo quyền]
    T3 -->|Đủ mọi điều kiện AUTO_MISS| T4[OR-T4 · Một lượt và kiểm 006]
    T4 -->|Căn cứ còn hiệu lực| V
    M -->|Chủ tự mở| D[Hiểu câu cục bộ và xem trước]
    D -->|Đồng ý| C[Lệnh chuẩn có phiên bản]
    C --> T1
    D -->|Hủy hoặc mơ hồ| N[Không ghi]
    P -->|Yêu cầu sau khi đã thấy cảnh báo| K[Đọc thẻ PAUSE riêng]
```

Sơ đồ thể hiện ranh giới trách nhiệm. Bản xem trước chạy theo yêu cầu riêng của chủ, không đứng trên đường trả PAUSE. Nếu 005 trả HINT, chỉ quay về 004 một lần theo điều kiện hiện hành. Phiên xem trước và bản thử Gemini không có quyền tự đưa sự kiện vào sơ đồ.

## Technical Context

| Thành phần | Lựa chọn |
|---|---|
| Nền | [Backend](../../../../backend/pyproject.toml) Python 3.11–3.13, FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Alembic. [Frontend](../../../../frontend/package.json) React 19, TypeScript, Vite. Thử trên localhost. |
| Lưu trữ | Phiên V2, biên nhận và bộ dữ kiện theo hồ sơ. Chỉ mục theo phiên bản nằm trong ảnh `vee_session_versions`. Không cần migration. Giữ nguyên phiên cũ. |
| Giao tiếp | [API phiên](../contracts/session-api.md) với [phần mở rộng C03](contracts/revision.md). Đã cập nhật bearer, web, máy chủ và kiểu giao diện. |
| Tìm và sinh | Đường nghiệp vụ cục bộ. Phòng thử riêng dùng [hợp đồng Gemini và RAG](contracts/rag-gemini.md) khi đủ quyền, tối đa 12 cặp thăm dò trong lượt đầu. Không cần dịch vụ vector mới. |
| Xác minh | Kiểm đơn vị, hợp đồng, API với DB cô lập, hai tab, trình duyệt và [đánh giá theo cặp](evaluation.md). Tách ca lỗi giả lập, kiểm thực thi, điểm AI thật và đánh giá kín. |
| Hiệu năng | So P95 từng cấu hình với V2 theo [OPS-L2](../../../operations/001-operations-acceptance/local-review.md#ops-l2--đo-thời-gian-và-tải). Mục tiêu hành động đầu tăng không quá 10%, PAUSE không chờ KB/LLM. Thời gian đến giải thích tính cả timeout, P95 ≤3 giây. |

## Constitution Check

| Nguyên tắc [hiến chương](../../../../.specify/memory/constitution.md) | Thiết kế trước triển khai | Bằng chứng cần có sau triển khai |
|---|---|---|
| Quyền dữ liệu | Phân quyền theo hồ sơ, đầu vào thí nghiệm tách biệt, không xuất dữ liệu riêng, thẻ mới vẫn nháp. | Ca sai chủ, hết quyền, xóa, thu hồi sau truy hồi và 0 dữ liệu cấm trong tải tin. |
| P1 độc lập | Đường kỹ thuật và 003 giữ thẩm quyền. Cảnh báo sớm theo giao thức đã duyệt. | So cùng ảnh P1 trước/sau lệnh và quyết định của 003 khi dịch vụ phụ hỏng. |
| Tái lập | Chốt nguồn, manifest, nhãn, bản model, prompt và sổ lượt. | Biên nhận cả lần lỗi và chưa chạy, có thể tổng hợp lại mà không gửi lại. |
| Hợp đồng và quyền hạn | Profile LEGACY giữ nguyên. Phiên mới có cờ và kiểm phiên bản. | Kiểm cả hai OpenAPI, tương thích client, TTL, chống lặp và phân quyền mỗi bước. |
| Nghiệm thu theo bước | Cổng review trước code. Chỉ sau khi ca bắt buộc đạt mới dùng kết quả ở bước sau. | Bằng chứng theo mã yêu cầu, việc và SHA. Sự đồng ý thiết kế không thay bằng chứng chạy. |

Sau thiết kế, cả năm nguyên tắc có đường kiểm. Chưa thể kết luận đạt nghiệm thu thực tế. Không đề nghị ngoại lệ hiến chương.

## Project Structure

### Tài liệu của mốc

- [Dữ liệu C01](data-model.md) và [ngữ nghĩa C02](vietnamese.md) quy định trạng thái và đề xuất.
- [C03](contracts/revision.md) quy định API, giao dịch, xung đột và kết quả muộn. [C04](evaluation.md) quy định nhãn, điểm và tiếp tục. [C05](grounding.md) quy định nguồn, ca thiếu và ý phải chặn.
- [Bản thử](quickstart.md) cho phép chủ dự án đọc luồng và kết quả dự kiến. [Hợp đồng thử model](contracts/rag-gemini.md) tách lưu lượng, quyền và chi phí.

### Vị trí triển khai

| Đường dẫn | Trách nhiệm khi thực hiện |
|---|---|
| `backend/app/vee/session.py`, `service.py`, `context_questions.py` và [context_memory.py](../../../../backend/app/vee/context_memory.py) | Chiếu theo phiên bản và phụ thuộc, kiểm đích, xử lý lệnh một lần. |
| [context_vi.py](../../../../backend/app/vee/context_vi.py) và [context_preview.py](../../../../backend/app/vee/context_preview.py) | Hiểu theo phiên, không ghi thay 001, giữ 002 không gọi sinh. |
| `backend/app/vee/api.py`, `api_models.py`, `specs/backend/009-backend-foundation/contracts/` | Ràng buộc hình dạng, quyền, version và kết quả xem trước. |
| `backend/app/vee/auto_miss.py`, `retrieval.py`, `flex.py` | Kiểm lại điều kiện, thời hạn, nguồn và phiên bản. Giữ ranh giới quyền hiện tại. |
| `frontend/src/features/verification/` | Mục căn cứ, lựa chọn, xác nhận một thay đổi, xử lý cập nhật từ tab khác. |
| `scripts/vee_context/` và `artifacts/vee-context/` | C04–C05. Mã, kiểm thử và corpus giả định trong Git. Đề, nhãn, sổ lượt, vector và biên nhận từng nhánh ngoài Git. Tách khỏi tiến trình phục vụ hồ sơ. |
| `backend/tests/`, `tests/contracts/`, `frontend/tests/` | Ca bất biến và ca lỗi, không dùng mạng nhà cung cấp trong CI. |


## Trình tự triển khai

| Mốc | Phần sẽ làm | Điều kiện đi tiếp |
|---|---|---|
| 0 · Đóng hợp đồng | Khóa hành vi LEGACY, đích câu, dữ liệu được phép, các ràng buộc ảnh và tiêu chí. Viết ca thất bại trước. | Đối chiếu cả trường hợp có và không có cờ mới, không đổi mã quyết định và sổ lượt. |
| 1 · C01 | Bổ sung nguồn và quan hệ ở một phiên SCREEN có Q15, Q11, đọc lại từ phiên. | Đúng chủ, không lẫn việc, P1 và lời gốc đúng sau khi tải lại. |
| 2 · C02 | Gợi ý bằng tiếng Việt với Q15/Q11, sau đó các đích P0. Gắn bộ kiểm đề xuất, không ghi. | Bản nháp không đổi phiên. Không lẫn người, yêu cầu, phủ định và tiến độ ở các ca bắt buộc. |
| 3 · C03 | Sửa, rút, UI xác nhận, vô hiệu kết quả muộn, chạy CT01 rồi toàn bộ nhóm P0 tại máy. | SC-001–004 cùng ca hồi quy quyền và PAUSE đạt. Đây là lát cắt sản phẩm tối thiểu có thể duyệt bằng tay. |
| 4 · C04 | Dùng bộ chấm đã khóa, ghi số đo theo cặp và đối chiếu G1 trên bộ thử mới đủ quyền. | Đủ biên nhận và số liệu kể cả lỗi. Không đòi kết quả độc lập từ 12 cặp dẫn đường. |
| 5 · C05 | Đối chiếu kho, nguồn, K0–K2, Q0–Q2, R0–R6 và các vai trò Gemini có điều kiện. Kiểm hiệu quả từ đầu đến cuối. | Đủ kiểm nguồn, không dùng ý cũ, tách đánh giá cục bộ và LIVE. Chỉ đề nghị thay đổi khi chứng minh được ích lợi. |

Có thể soạn cặp, kiểm quyền và chuẩn bị dữ liệu thử cùng lúc làm P0. Bộ kiểm nguồn hiện hữu luôn bật. Không mở truy cập thật để vượt điều kiện thiếu dữ liệu.

## Tương thích và quay lui

- Triển khai theo hồ sơ mới có cờ tắt mặc định. Nếu reader chưa hiểu profile hoặc thiếu bản ghim, không cho ghi kiểu cũ vào phiên mới. Chặn phần không đọc được, giữ lời cảnh báo độc lập còn hợp lệ. Không đoán cấu hình khi khôi phục.
- Khi ngừng thử, không tạo thêm phiên profile mới và tắt nhận yêu cầu phòng thử. Phiên đã ghim vẫn phải có reader tương thích để chủ đọc, sửa hoặc rút hợp lệ. Không hạ schema khi còn dữ liệu chỉ bản mới đọc được. Duy trì cờ xóa, thu hồi và ngân sách.
- Chỉ mục và cache theo phiên bản. Khi lùi bản kho, phát bằng cơ chế 005, kiểm lại quyền cho bản được chọn và loại dẫn xuất mất hiệu lực. Không gỡ trạng thái thu hồi khi quay lui.
- Nếu một thay đổi chỉ tốt ở bộ tự soạn, giữ kết quả làm bằng chứng phát triển. Việc bật Gemini cho hồ sơ người dùng, phát hành nguồn mới, đổi quy tắc 003 hoặc đổi chỉ số nghiệm thu cần quyết định riêng. Không nằm trong phạm vi triển khai C01–C05.
