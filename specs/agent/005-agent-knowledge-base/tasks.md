# 005 · Công việc sau duyệt

**29/12/2026 · T005-4, RAG-T4.** [Kiểm tra chia sẻ màn hình](../../../reports/vee-007-screen.md) trên chín giao diện tổng hợp mới của Q. Dense có đủ nguồn cho 68/72 câu trong top 3 và 72/72 trong top 5. Kiểm bộ mã sau khi chọn, không lấy thêm nguồn để bù ý thiếu. Kho phát hành chỉ có K35 và K39 cho nhánh này. Muốn nối vào hồ sơ cần lấy giai đoạn đã xác nhận từ Q11, xác định đúng ứng dụng, có thẻ được phép cho nội dung hỏi và hỗ trợ tập ứng viên nhỏ. Chưa thay release hay mở quyền gọi provider.

**29/12/2026 · T005-4, RAG-T4.** [Đối chiếu V2, Dense và Flash-Lite](../../../reports/vee-007-evidence.md) trên kho giáo dục tổng hợp. Tập M có 72/72 câu đủ thẻ trong top 5, 70/72 câu trả đúng trọn bộ. Đã tách hạng Dense, đề xuất, chặn, lỗi và dừng trước API. Giữ bộ chọn và điều kiện cấp quyền 005 hiện tại. Cần đánh giá trên tập kín và nguồn được duyệt trước khi xét M005.

**Bổ sung T005-4 và RAG-T4** · [So BM25, Dense, RRF, ba cách chia đoạn và hai kho](../../../reports/vee-v1.md) đã xong trên dữ liệu giáo dục. [Bảng nguồn](../../../reports/vee-v1-sources.csv) chỉ ghi nhận AI rà soát cho bản thử. Chưa thay thế sổ duyệt quyền phát hành hoặc bộ chọn hồ sơ.

**T005-4 và RAG-T4** · [So sánh bốn cách truy hồi](../../../reports/vee-gemini.md) đã chạy trên dữ liệu giáo dục tự soạn. Việc còn thiếu là [đối chứng cùng đầu vào](plan.md#so-sánh-bộ-tìm-nguồn) trên nguồn đủ quyền, có ca gần đúng, nhiều nguồn và VERIFY cần từ chối. Giữ riêng bằng chứng TEST_R8 và 36 ca hợp đồng.

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M005](../metrics.md#m005) · [Đọc 40 thẻ](catalog.md)

- [ ] T005-1 · Chốt sổ nguồn, phạm vi, lịch kiểm và quy trình đồng ý.
- [ ] T005-2 · Thử nhập chênh lệch, trùng, bất đồng, chỉ thị độc và rút quyền.
- [ ] T005-3 · Diễn tập phát hành, đổi bản, xóa cache phụ thuộc và rollback không hồi sinh thẻ.
- [ ] T005-4 · Chạy ca đối chứng trên phiên bản đã ghim, lưu số quan sát, sai lệch và kết luận cho [M005](../metrics.md#m005).

- [x] T005-LOCAL · Kiểm Q15, Q11, link gốc trên TEST_R8 và ẩn cả thẻ lẫn link khi thu hồi trên phiên đã chốt.

Phần mô phỏng đã nối qua [API Vee V2](sample-integration.md). Ca mẫu kiểm Q15, chủ hồ sơ, tách tổ chức, tắt cờ, thu hồi nguồn mẫu, thẻ hoặc release, phát lại lệnh và đọc lại sau khởi động.

[Phát hành có quyền](authorized-release.md) đã có quy trình nhập, duyệt, kích hoạt, ghim, rút và quay lui cho nhóm K35/K39. Bộ kiểm dùng biên nhận giả lập. T005-1 và T005-R8-1 còn phần đối chiếu chứng từ thật và ký duyệt nguồn. T005-3 đã diễn tập nhóm đầu trên schema thử. Đánh giá thực nghiệm M005 tiếp tục theo kế hoạch.

[Biên bản ngữ cảnh và chỉ số](../../../reports/vee-kb-context.md) bổ sung ca đổi bản khi Q11 đang mở, thu hồi ở hai phiên bản, sửa/rút dữ kiện và đối chứng TEST_R7 với TEST_R8. [T005-R8-2 cập nhật 29/12](../../../reports/vee-grounding.md) đã đối chiếu đủ 162 mã, gồm 36 ca quyền và hết hạn ở bộ đọc TEST_R8, kiểm 20 cặp và rút nguồn chéo phiên bản trên nhóm K35/K39. Các phần nghiệm thu phát hành ngoài K35/K39 và các phép đo độc lập tiếp tục mở.

**Thử lỗi** · Nguồn mới, trùng, đổi, từ chối, gián đoạn, thu hồi, nội dung có chỉ thị và phản hồi rút đồng ý.
Kiểm mẫu tài liệu không đóng các task triển khai.

- [ ] ENG03 v4.4 · Kiểm bản nhập thủ công, đồng ý chia sẻ chủ đề, nguồn độc lập và thu hồi trên bản ghim. Mô phỏng K21 trước và sau phát hành. Để tự động hóa thu thập sau thí điểm.

## R8 · Sau khi duyệt thiết kế

- [ ] T005-R8-1 · Đối chiếu từng khẳng định, họ nguồn, phiên bản và quyền. Chặn xuất bản khi còn một bước chưa ký.
- [x] T005-R8-2 · Đối chiếu 162 điều kiện và 20 cặp trên môi trường thử. Kiểm cache và thu hồi chéo phiên bản.
- [ ] T005-R8-3 · Thử rút đồng ý, xóa dữ liệu dẫn xuất, đóng hàng chờ dưới ngưỡng và đo M005-06 đến M005-13.

## Bổ sung D08

[RAG-01 đến RAG-06](retrieval-contract.md) đã được duyệt cùng [OR-T1–OR-T4](../review-rag-llm-ci.md). Dấu hoàn thành dưới đây chỉ áp dụng cho bộ đọc nội bộ trên dữ kiện mô phỏng. [Kết quả theo tầng](retrieval-contract.md#đối-chứng-local-d08) phân biệt kiểm bộ chọn với kiểm qua phiên và giao diện.

- [x] RAG-T1 · OR-T1 · RAG-01 · Khóa nguồn và danh mục thử theo [ReleaseProof.digest, ReleaseProof.lineage](data-model.md#bằng-chứng-tra-cứu). Thử nạp lặp và đọc phiên cũ. OR-A09/10, RG07.
- [x] RAG-T2 · OR-T2 · RAG-02, RAG-03 · Kiểm [LookupProof.scope, LookupProof.audit, LookupProof.complete](data-model.md#bằng-chứng-tra-cứu) và đối chiếu PAUSE, HINT không lặp, thẻ, MISS và lỗi. Buộc chặn NO_CARD thiếu bằng chứng. OR-A01/05/06/13–17, RG01–05.
- [x] RAG-T3 · OR-T3 · RAG-04 · Kiểm [LookupProof.checked_at, LookupProof.reused](data-model.md#bằng-chứng-tra-cứu) khi thay dữ kiện, rút nguồn và đọc tab cũ. OR-A08/09/16/17/19, RG04/06.
- [ ] RAG-T4 · OR-T4 · RAG-05, RAG-06 · Đối chiếu RG01–07, OR-A23/28 và M005-01/03/05 theo bộ nhãn cố định. Tách phần cần thẩm định độc lập.

**Phần còn mở** · RAG-T3 đã kiểm việc dùng lại theo hồ sơ, thay đổi căn cứ và thu hồi tại bộ đọc. Phần tab cũ cần bằng chứng qua trình duyệt. RAG-T4 đã chạy RG01–07 và 144 phép kiểm thẻ TEST_R8. C4 còn chặn tại HTTP/UI. M005-01/03/05 chưa có tập thẩm định độc lập.

[Kiểm RAG-T3 bằng HTTP và PostgreSQL](../../../backend/tests/test_vee_grounding_races.py) · Đối chiếu thời điểm kiểm quyền và việc dùng lại ở K35, sau đổi tiến độ sang K39, khi rút thẻ hoặc nguồn D02, cả tab cũ và lệnh gửi lại. [Kết quả và giới hạn RAG-T4](../../../reports/vee-grounding.md).
