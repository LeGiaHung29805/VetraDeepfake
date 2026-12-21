# 002 · 04 · Chia tập, cách ly và khóa phiên bản

> **Sau phần nền · Tài liệu chờ duyệt.** [ML0 của ENG03 v4.4](../spec.md) là phạm vi thực hiện trước. Giữ EE1, kế hoạch dữ liệu và NLP chuyên sâu để duyệt riêng. Các chỉ tiêu quy mô, mô hình và mốc nghiên cứu dưới đây không chặn việc hoàn thành phần nền.

**KLTN · Dự thảo 1 · Chờ duyệt** · [Agent 002](../spec.md)

[Hồ sơ dữ liệu](DATASET_CARD.md) · [Thu thập](DATA_COLLECTION_PROTOCOL.md) · [Gắn nhãn](ANNOTATION_GUIDELINES.md) · **Chia tập** · [Kiểm thiên lệch và rò rỉ](BIAS_LEAKAGE_AUDIT.md) · [Đánh giá độc lập](EVALUATION_PROTOCOL.md)

## Ranh giới sử dụng

| Phân vùng | Mục tiêu | Được dùng | Không được dùng |
|---|---:|---|---|
| TRAIN | 3.300 câu | Huấn luyện, xây ví dụ, từ điển và chỉ mục vector | Báo chất lượng độc lập |
| DEV | 1.100 câu | So phương pháp, phân tích lỗi, chọn cấu hình | Lập chỉ mục đánh giá, báo điểm độc lập |
| CALIBRATION | 1.100 câu | Hiệu chỉnh điểm và ngưỡng sau khi chọn mô hình | Sửa mẫu câu, từ điển, kiến trúc hoặc trọng số nền |
| EE-TEST-01 | 1.100 câu | So sánh cân bằng 55 ô | Tất cả hoạt động phát triển |
| EE-TEST-02 | 300 ca | Đánh giá tình huống khó chưa lộ | Tất cả hoạt động phát triển |
| EE-TEST-03 | 500 video | Kiểm đầu cuối qua ASR, OCR, SYNC và 003 | Tất cả hoạt động phát triển |
| EE-TEST-04 | 200 ca | Kiểm theo nguồn hoặc thời gian sau khóa | Tất cả hoạt động phát triển |

Ba phân vùng đầu chia 60/20/20 trên 5.500 câu. Với mỗi ô event × polarity hướng tới 60/20/20 câu. Bốn EE-TEST là các phân vùng HOLDOUT tách khỏi 5.500 và tách nhóm lẫn nhau. Mẫu EE1 đã đọc nằm phía phát triển hoặc hồi quy công khai. Không đặt lại nhãn cho chúng thành TEST.

## Thuật toán chia có thể tái lập

1. **Lập danh sách trước khi mở nội dung cho nhóm phát triển.** Ghi mã mù, hash tệp, nguồn gốc, người tham gia, đoạn, tác giả, thời điểm, quyền và lịch sử sử dụng. Gán trước nhóm người và họ kịch bản dự kiến cho từng phân vùng. Tách kho đáp án khỏi kho đầu vào. Không để nhãn ở tên tệp.
2. **Nhận diện bản sao.** Kiểm hash tệp và dấu vân tay nội dung. So chuỗi NFC, chữ thường, khoảng trắng chuẩn, bản ẩn số tiền và tên riêng để tìm biến thể thay số. Dùng n-gram, vector, khung đại diện và âm thanh để sàng lọc gần trùng. Không bỏ phủ định khỏi bản chấm. Cặp nghi ngờ cần người xác minh và ghi quyết định theo [quy trình kiểm](BIAS_LEAKAGE_AUDIT.md).
3. **Tạo đồ thị liên hệ.** Mỗi mẫu là một đỉnh. Nối khi trùng người nói đã xác định, video hoặc đoạn cha, chuỗi hội thoại, họ kịch bản cụ thể, vụ việc, bài gốc, bản dịch, bản tổng hợp, ảnh con, bản ghi hay cụm gần trùng đã xác minh. Dùng mọi người nói trong video, không chỉ người đầu. Không nối vì cùng chủ đề PAY, chung từ phổ thông, cùng tên báo hoặc giá trị null. Họ kịch bản chỉ nhóm các biến thể của cùng tình huống gốc.
4. **Lấy thành phần liên thông.** Nếu A và B chung người, B và C chung kịch bản, ba mẫu phải ở một phân vùng. Một nhóm chứa dữ liệu từng dùng cho phát triển không đủ điều kiện HOLDOUT. Nếu thiếu dấu vết quan trọng hoặc xung đột với tập đã khóa, giữ ở cách ly cho tới khi làm rõ. Không cắt nhóm lớn cho vừa hạn ngạch.
5. **Giữ nguyên phân vùng chính thức khi dùng benchmark ngoài.** Tách kết quả công bố gốc với mọi lần chia mới của VETRA. Giữ riêng nguồn và mốc thời gian của EE-TEST-04. Khi các nhóm nguồn có thể trùng dữ liệu tiền huấn luyện chưa công khai, ghi mức độ phơi nhiễm chưa biết và báo riêng dữ liệu mới thu.
6. **Phân bổ nhóm.** Đề xuất seed 2027. Sắp xếp nhóm hiếm và lớn trước, phân vào vùng còn thiếu theo số ô nhãn, kênh và nguồn. Chỉ dùng nhãn để phân tầng ở phía người giữ dữ liệu. [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html) có thể dùng để so trong phần phát triển, không tự bảo đảm đủ các ô đa nhãn. Ghi thuật toán, phiên bản, seed và thứ tự xử lý hòa. Không lựa chọn seed theo điểm mô hình.
7. **Đối chiếu và khóa.** Kiểm giao nhóm giữa mọi cặp phân vùng, kể cả với dữ liệu M1/M2, chỉ mục và tài liệu tham chiếu đã dùng. Ghi bảng mục tiêu, thực đạt, số nhóm và nguyên nhân lệch. Thiếu ô thì thu nhóm mới hoặc trình duyệt thay đổi trước mở tập kiểm. Không lặp một câu nhiều lần để bù. Chỉ tăng cường dữ liệu sau chia, con kế thừa tập cha. Ca thử nhiễu dựng riêng trong vùng kiểm chỉ là phép thử phụ của cùng nhóm.
8. **Bổ sung theo thời gian.** Giữ nguyên nhóm đã khóa. G2 khóa theo từng lô. Khi bổ sung EE-TEST-04, không chia lại ba tập đã niêm phong. Kiểm mẫu mới với toàn bộ lịch sử và kho ví dụ của dự án. Nếu phát hiện liên kết mới làm hai vùng giao nhau thì cách ly, đình chỉ phép đo liên quan và xử lý theo biên bản sự cố. Không âm thầm cập nhật tập đã báo cáo.

## Ví dụ chia

| Mẫu | Quan hệ | Kết quả |
|---|---|---|
| A | P07 nói theo đề T08, video V04 | TRAIN |
| B | Cùng P07, đề T13 | Cùng TRAIN |
| C | P51 diễn đạt lại T13 | Cùng TRAIN do liên hệ bắc cầu |
| D | OCR trên bản nén V04 | Cùng TRAIN |
| E | P22, đề và nguồn mới, chưa lộ | Có thể vào HOLDOUT sau kiểm quyền và trùng |

Nếu tất cả người tham gia nhận cùng một đề T08, quy tắc trên có thể gom toàn bộ vào một nhóm. Phòng ngừa bằng cách cấp họ đề khác nhau cho từng vùng ngay từ khâu tuyển. Đề tương tự về chủ đề nhưng độc lập về vụ việc và cách đặt tình huống cần được ghi căn cứ.

## Hồ sơ bàn giao

| Tệp ở vùng kiểm soát | Nội dung tối thiểu | Quyền đọc |
|---|---|---|
| sources.jsonl | source_id, rights_ref, use_scope, origin_type, collected_at, expires_at | Quản lý quyền và người giữ tập |
| groups.jsonl | sample_id, speaker_ids, parent_ids, family_id, incident_id, near_dup_group, component_id, lý do nối | Người chia và người kiểm |
| splits.jsonl | sample_id, component_id, split, suite, version, input_hash, evidence_ref, use_flags | Người giữ tập. Chỉ cấp phần phát triển cho nhóm mô hình |
| inputs.jsonl | opaque_id, đầu vào hợp lệ, vị trí kênh và thời gian được phép | Bộ dự đoán trên bản xuất đã lọc |
| truth.jsonl | opaque_id, bản chép chuẩn, span, vai, nhãn và quyết định phân xử | A/B/C theo lô, người giữ tập và bộ chấm |
| release.json | manifest_hash, schema_version, rule_version, model_versions, split_seed, cutoff, ngày khóa, người duyệt và trạng thái | Người giữ tập và người nghiệm thu |

Ví dụ bản ghi nội bộ rút gọn, chưa phải dữ liệu thật hay hợp đồng API.

```json
{
  "sample_id": "X9137",
  "component_id": "G085",
  "split": "HOLDOUT",
  "suite": "EE-TEST-03",
  "version": "draft-1",
  "input_hash": null,
  "evidence_ref": "RIGHTS_DEMO",
  "use_flags": {"train": false, "index": false, "tune": false, "evaluate": false}
}
```

Dòng minh họa còn thiếu hash và quyền nên bị chặn. Mặc định từ chối. Chỉ mở evaluate cho lần chạy được duyệt, không chuyển split, IDs nguồn, nhãn chuẩn hay use_flags vào mô hình. Không chép nội dung các phiếu thật vào repo.
