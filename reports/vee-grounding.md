# Vee V2 · Kiểm ngữ cảnh, truy hồi và các đường dự phòng

**Đợt 28–29/12/2026, DEV_ONLY.** Giữ M2 cho bước xem trước. Người dùng vẫn xác nhận trước khi thay đổi hồ sơ. [Phép thử xếp hạng](../scripts/vee_context/grounding/audit.py) chỉ đọc kho bài tập và biên nhận đã khóa. Không bật sinh trong hồ sơ, không đổi P1, Rule, PAUSE, nội dung 005 hoặc quyền nguồn. Có **0 lượt gửi mới** và không phát lại các phiên AI.

## Lời thuật yêu cầu và câu hỏi tiếp

[Đầu đọc tiếng Việt](../backend/app/vee/followup.py) phân biệt kênh truyền đạt với hành động của người dùng. Ví dụ “Khi đăng ký họ nói cháu phải đọc mã bảo mật” chỉ đề xuất Q01 READ. Không kết luận đã tiết lộ mã hoặc đã gọi lại. Kiểm cả người được nhờ, loại mã và các vế khác. [Phản ví dụ](../backend/tests/test_vee_followup_requests.py) gồm người thân, mã bưu gửi, hai hành động, câu trích và mã nhạy cảm.

Hai tập do AI soạn và gắn nhãn tại máy. Trước khi chấm đã khóa riêng đầu vào và nhãn, so chuẩn hóa và gần trùng ở mức 0,90 với 2.573 và 2.696 mục tương ứng. Có một người soạn, các câu trong nhóm có liên quan. Tập sau gồm câu khác, chưa đủ điều kiện HOLDOUT của 007.

| Phép đo | Trước thay đổi | Ở lần mở nhãn | Sau khi sửa từ lỗi đã thấy |
|---|---:|---:|---:|
| 48 câu dùng tìm lỗi | 31/48 với M2 đời đầu | 34/48 ở `1846825` | 48/48 |
| 24 câu mới sau khi sửa nhóm 48 | 18/24 ở `1846825` | **22/24** với bản sửa đầu | 24/24 |
| 36 lượt Lite cũ phối hợp M2 | 34/36 | Đã mở từ trước | 35/36 |

Trong 24 câu mới, lần đầu sửa đúng 4, mất đúng 0. Câu hỏi tiếp 4/6 ở cả hai bản, yêu cầu đọc hoặc gửi mã 4/8 → 8/8, 10/10 đối chứng đạt. P95 phần đọc 0,350 → 0,428 ms. Hai lỗi là lời nhờ nhắc cách làm và câu hỏi mở đầu bằng “Theo bạn thì…”. Chỉ tính 24/24 là hồi quy. Với 40 câu ở [báo cáo cũ](vee-followup-dev.md), 40/40 kết quả giữ nguyên.

[Quyết định dự phòng trong phòng thử](../scripts/vee_context/followup/methods.py) giữ câu hỏi ngoài phạm vi ở chế độ chỉ đọc khi Lite suy ra giả định. Một ca còn sai khi Lite hiểu lời thuật yêu cầu là trích dẫn. Giữ từ chối của Lite, không nâng bất đồng thành đề xuất ghi. Kết quả 35/36 dùng biên nhận cũ, không phải lần gọi Lite mới.

## So truy hồi cùng 62 vector Gemini Embedding 2

Chỉ 8/24 lượt được tra. Có 6 lượt một nguồn, 2 lượt cần hai nguồn, tổng 10 nguồn. 16 lượt khác dừng trước truy hồi, gồm 4 lượt MISS riêng của G4b. Không dùng 16 lượt này để suy ra khả năng từ chối của mô hình. Bảng ghi số lượt chọn đủ và đúng nguồn sau đóng gói trên 8 lượt của Q1 có ngữ cảnh. K0 là cả thẻ, K1 lấy điểm đoạn con cao nhất, K2 thêm điều kiện vào đoạn con. Dấu trống do phương pháp chỉ hỗ trợ K0.

| Cách chọn | K0 | K1 | K2 |
|---|---:|---:|---:|
| R1 · V1 cục bộ | 7 | — | — |
| R2 · BM25 | 6 | 6 | 5 |
| R3 · Dense | 7 | 8 | 8 |
| R4 · Hybrid RRF theo ngưỡng cũ | 2 | 2 | 2 |
| R5 · Hybrid có trọng số | 7 | — | — |
| Đồng thuận BM25, Dense và RRF theo tập nguồn | **8** | **8** | 7 |

[Ngưỡng cũ](vee-context-v2.md) lấy độ chênh của hai hạng đầu. Với bốn câu hiệu chỉnh, mức chênh tối thiểu RRF K0 bằng 2/61, chỉ thuận lợi khi có một ứng viên. [Bản thử](../scripts/vee_context/grounding/consensus.py) yêu cầu khớp đúng tập chủ đề qua ba bảng xếp hạng, không cho hòa ở ranh giới. Vẫn giữ ngưỡng điểm và độ chênh BM25, Dense nhưng so nguồn bắt buộc yếu nhất với nguồn ngoài nhóm mạnh nhất. Kiểm lại thẻ, mục đích, nguồn độc lập, tiến độ, mã và hash của từng ý.

- K0 với Q1 đúng 10/10 nguồn và 8/8 lượt. Khoảng Wilson 95% mô tả cho 8/8 là 67,6–100%. Với Q0 thiếu ngữ cảnh, cùng cách chọn đạt 6/8. Chưa thể coi thuật toán mới tốt hơn Dense trên tập kín.
- Trong 28 phép thử cục bộ sau tra, chặn 10/10 lần bỏ một nguồn, 10/10 lần rút họ nguồn và 8/8 lần đổi dữ kiện. P50/P95 của 80 lần xếp, đóng gói và kiểm tại máy với vector sẵn có là 3,30/4,65 ms. Không gồm chi phí nhúng qua mạng hoặc hiển thị.
- G4a có một biên nhận hợp lệ, kiểm được 2 ý. Trước đây ngưỡng loại lượt này. Với luật mới, 1/8 qua kiểm nội dung và **0/8 kịp 3 giây**. 7 lượt mất phản hồi trong hạn. G4b mất phản hồi cả 4 lượt. P95 lịch sử của riêng lần gọi G4a và G4b lần lượt 10.016 và 10.031 ms. Câu trích cục bộ không được tính thành kết quả Gemini.
- Trong các lượt trên, 62 đầu vào nhúng có 3.866 token, chi phí quy đổi 802 micro-USD. G4a có đúng một lần báo 232 token vào, 84 ra, 489 micro-USD. 11 lần sinh thiếu số liệu. Không suy ra tổng tiền hay quy số lượt thiếu về 0. Chi phí phát sinh thêm của lần phân tích này bằng 0.

## Câu hỏi, quyền nguồn và kho V1

**004 · ENG03 v4.4.** [Bộ kiểm câu hỏi](../scripts/vee_context/test_grounding_regression.py) đối chiếu Q04, Q14, Q15 giữa hai danh mục có cùng 18 câu. Bản ghim có 88 lựa chọn, bản trước có 94. Cả 12 mã cũ không còn tương thích đều bị từ chối. Kết hợp hai kho với bật và tắt gợi ý cho 12 lần hỏi đúng khi thiếu dữ kiện. Giữ im lặng 48/48 lần khi đã có thông tin trực tiếp, phủ định, xác nhận hoặc bác bỏ. Không hỏi lặp 48/48 lần sau Có, Không, Chưa rõ hoặc bỏ qua. Chạy ngay tại engine, không nối bộ sinh. Chưa đánh giá hiểu câu hỏi với người xem.

**005 · T005-R8-2.** Đối chiếu theo ID trong [162 ca](../specs/agent/007-agent-evaluation/samples/card_probes.json). [Bộ chọn](../backend/tests/test_vee_card_probes.py) chạy 126 ca. [Bộ đọc](../backend/tests/test_vee_retrieval.py) chạy 144 ca R8, gồm 18 hết hạn và 18 thiếu quyền ở biên quyền giả lập. Hai bộ trùng 108 mã. Hợp của hai bộ đủ 162/162, gồm 18 ca ghim cũ riêng của R7. Không tính thành 270 phiên. [So 20 cặp](../backend/app/vee/local_evaluation.py) khớp kỳ vọng, 8 → 16 ca có thẻ, 0 đổi hành động. [Rút nguồn trên hai bản phát hành](../backend/tests/test_vee_published_knowledge.py) và kiểm lại biên nhận ở tab cũ dùng HTTP và PostgreSQL cho K35/K39. Không suy ra quyền phát hành 40 thẻ.

Kiểm thêm 18 thẻ dương của K23–K40 bằng [evaluate_support](../backend/app/vee/retrieval.py) trên các nguồn của bản ghim. Từng lần chỉ thay một liên kết thẻ và nguồn. Hết hạn đúng lúc kiểm bị chặn 46/46 lần, mất quyền thử bị chặn 46/46 lần. Bản gốc dùng được trong phạm vi fixture 18/18. Yêu cầu dùng ngoài phạm vi đó bị chặn 18/18 cho mỗi mục đích `local` và `provider`.

**V1 · Kho hướng dẫn độc lập.** Khóa riêng 24 câu tự soạn trên máy, bốn câu cho mỗi nhóm KB1–KB6, đối chiếu gần trùng với 644 câu cũ trước khi đo. HTTP `/ask` chọn đúng 17/17 câu có thẻ kèm hai bước và nguồn. Từ chối đúng 6/7 câu ngoài phạm vi. Câu hỏi đổi ứng dụng xem hóa đơn nhận nhầm thẻ thay đổi thông tin thanh toán. [Bản sửa](../scripts/vee_v1/library.py) loại thẻ này khi thay công cụ hoặc sửa thông tin hiển thị mà thiếu dấu hiệu về thay đổi thanh toán. Không đưa thẻ hạng sau lên thay.

- Hồi quy sau khi xem lỗi giữ 17/17 và từ chối 7/7. Đầu ra cục bộ giữ nguyên trên 644 đầu vào cũ, không mở phiên AI. Giữ nguyên các báo cáo đã khóa.
- [Kiểm thư viện](../scripts/vee_v1/test_library.py) gồm cả trường hợp tài khoản nhận thay đổi và đã lộ mã. Tổng bộ V1 qua 68 bài kiểm và 204 lượt kiểm con. Chromium ở 320, 360, 768 và 1.440 px qua 12 lượt nhập bằng bàn phím, hiển thị đúng thẻ hoặc từ chối, không tràn chữ. Kho hướng dẫn này tách khỏi phiên Vee V2.

## Kiểm Rule, RAG, EXPLAIN và kế toán cơ hội

- [003/004](../scripts/vee_context/test_grounding_regression.py) kiểm 10/10 ca protocol44 trên engine, tách Q14 và Q15, MISMATCH, đối chiếu khi đổi kho và gắn cấu hình AUTO. Ba câu của questions44 được kiểm trực tiếp theo bản. Không dùng phép gắn cấu hình để tính số lượt giao.
- [007](../scripts/vee_context/grounding/opportunities.py) có 33 ca ở mỗi bản, 15/15 phát đúng câu, 18/18 im lặng và 7/7 PAUSE đúng mốc. Hai lỗi cố ý thiếu dự đoán và sai việc đều làm kết quả xuống 32/33, không rút mẫu số. Sáu thay đổi sang K35 trên R8 là kết quả đã biết, ghi POST_HOC. Thiếu bộ kỳ vọng R8 mù nhãn được duyệt riêng. Bản ghi cơ hội chỉ bao phủ việc được chọn của từng ca.
- [D08 và D09](../backend/tests/test_vee_grounding_races.py) qua 5/5 ca HTTP/PostgreSQL. K35 được kiểm lại khi đọc, Q11 DONE đổi sang K39. Sau rút K39 hoặc D02, cả tab cũ, lệnh gửi lại và lần đọc mới đều bỏ thẻ. FLEX nhận một lần, bỏ kết quả nếu PAUSE đến, bị rút khi kiểm hoặc quá hạn ở bước ghi. Không lưu lời bị loại, không giao thêm.
- [OR-A23](../specs/agent/001-agent-orchestration/review-24.md) qua 24 ca, 233 yêu cầu HTTPS loopback. Có 21 ca phiên trọn đường, E2/E4 kiểm luật, C4 chỉ kiểm hợp đồng sau khi xác nhận cổng Q16 đóng. Không ép phát Q16 khi K17 và K22 cùng vắng. Trong 8 lượt thực sự đặt ở phiên thử có 7 READY và F4 FALLBACK, P95 từ đặt tới đóng 47,319 ms. Đây là adapter cục bộ. [OR-A24 và kiểm câu](../backend/tests/test_vee_flex.py) có 16 bản đúng, 16 bản sai và 8 cặp diễn đạt bổ sung, chấm riêng.
- [Scorecard](../scripts/vee_context/grounding/scorecard.py) khóa đủ 73 mã trong một nhóm, cohort và run. Báo cáo riêng của phép thử retrieval có 76 dòng, gồm 4 thành phần MEASURED cho M005-01, 64 NOT_RUN và 8 BLOCKED. Từ chối thiếu mã, trùng khóa, sai manifest, trộn cohort, thiếu lý do hoặc tỷ lệ sai mẫu số. Không chuyển dòng thử sang HOLDOUT. Cần phiếu độc lập, phân xử và đánh giá người dùng.

## P95 PAUSE và AUTO_MISS

Đo tuần tự trên localhost Windows, 3 vòng × 160 cặp sau 5 cặp làm nóng cho mỗi cấu hình, đổi thứ tự hai nhánh. Bảng là thay đổi P95 phản hồi đầu tiên theo %, giới hạn tăng 10% cho **từng lần đo**. M11 bắt đầu từ `1846825` trong khi phát triển, không phải phép đo cách ly của bản cuối. Vòng 2 M11 có lúc trùng với kiểm thử trên schema riêng. AUTO_MISS ghi hash bộ mã trước và sau từng cấu hình.

| So sánh | Kết nối | Vòng 1 | Vòng 2 | Vòng 3 |
|---|---|---:|---:|---:|
| M11 · bật Shadow | mới | −1,547 | −3,371 | −0,026 |
| M11 · bật Shadow | pool | −4,083 | −2,372 | −1,043 |
| M11 · bật ghi nhận khi Shadow đang bật | mới | +2,380 | −3,199 | **+31,538** |
| M11 · bật ghi nhận khi Shadow đang bật | pool | −8,792 | −0,599 | +3,161 |
| AUTO_MISS · OTP | mới | +6,161 | −5,415 | +7,067 |
| AUTO_MISS · OTP | pool | +5,446 | −7,452 | +7,425 |
| AUTO_MISS · AGREEMENT | mới | +1,634 | −2,466 | +0,480 |
| AUTO_MISS · AGREEMENT | pool | −13,199 | −10,356 | −13,530 |

**AUTO_MISS đạt 12/12, M11 đạt 11/12.** P95 tính Shadow lớn nhất ở phép đo AUTO_MISS là 0,029 ms. Ở lần trượt M11, phản hồi tại hạng 152/160 là 130,491 → 171,645 ms. Phần lấy kết nối của chính hai phản hồi này là 55,47 → 135,26 ms, phần còn lại 75,02 → 36,38 ms. Có 8 so với 18 lần lấy kết nối từ 100 ms, vừa vượt điểm cắt 8 mẫu cuối. Trung vị chênh phần ngoài kết nối theo cặp là +0,105 ms. [Ứng dụng](../backend/app/storage/db.py) đã dùng pool. Chưa định danh được thành phần hệ điều hành hoặc DB gây chậm mở kết nối. Không loại mẫu chậm hoặc gộp vòng để tuyên bố đạt.

## Tái lập

Từ thư mục gốc dùng môi trường Python của backend và nhãn thư mục đầu ra mới. Ba dòng đầu dùng được với dữ liệu mẫu trong kho. Hai dòng sau cần quyền tại máy đang giữ biên nhận gốc. Không dùng lệnh gửi, tạo chỉ mục từ xa hay mở lại phiên AI.

```powershell
python -m scripts.vee_context.grounding artifacts/vee-ground/public-check --public-only
python -m pytest scripts/vee_v1 scripts/vee_context/test_grounding_regression.py backend/tests/test_vee_card_probes.py backend/tests/test_vee_retrieval.py backend/tests/test_vee44_core.py -q
python -m backend.app.vee.local_evaluation
python -m scripts.vee_context.grounding artifacts/vee-ground/authorized-check
python -m scripts.vee_context.followup review
```

`opportunities.json` lưu kết quả từng mốc của 33 ca theo hai bản. `summary.json` và `scorecard.json` dành cho phân tích có quyền. Bộ kiểm chính là `python -m pytest scripts/vee_context backend/tests/test_vee_grounding_races.py backend/tests/test_vee_followup_requests.py` với PostgreSQL thử riêng. [Bộ đo M11](../scripts/vee_pause_stability.py) và [AUTO_MISS](../scripts/vee_auto_stability.py) nhận nhãn mới và `--rounds 3`. [Bộ chạy HTTPS](../scripts/vee_or24_loopback.py) nhận thư mục bằng `VETRA_OR24_EVIDENCE`.

| Dấu đối chiếu | SHA-256 |
|---|---|
| Kế hoạch 24 câu V1 | `8e01fea1e596a311279825d1871f2f2e23861093f5f10b5063e3d67032f21c3c` |
| 162 mã điều kiện R8 và ghim cũ | `a68f51211a146a1f3f978916dd97232845ed6c55ab42502cedfd9516d9cdc069` |
| Kế hoạch 48 câu | `49db59ba252e71943bc8119f71da190469b81adb3be8177f20ef59d413486868` |
| Kế hoạch 24 câu | `33e5d2e5432bb40ad47a76fab31f1f196aba80fb96594b83a25a2f3320f612c4` |
| Nhãn cơ hội R7 | `66f01f1049a476c7c3338dc8edd592d988318fc64bcdb68ae48c983ee05905cb` |
| Nhãn hồi quy R8 | `602fe9a1ebd80c43f446277e4089f870fbfcaa82ba3ab13cff028cc40e7ae982` |
| Ngưỡng, mã và biên nhận truy hồi | `1787a78812a08702ad5ea94084176fc0bd17834c8d6c64e3e30bf140bad311de` |
| Dự đoán truy hồi | `6af0c250f10db3f021803ba14169341d9bd2990bfdc5fc2c080fc561bfe6166c` |
| Đối chiếu Lite và M2 | `3e2b7c3a1706d658525f86bd9cbf8df248d41cd832733b74e22d254806cbcca8` |
| Mã đo AUTO_MISS | `42abc67c69a183bb3fc89e440e0b5f28d0f50ab5d4e2c11804bc8ea058ef1ba1` |

Chưa đóng OR-T4 toàn phần. Còn C4 qua HTTP/UI, độ ổn định M11, thời hạn sinh thật, duyệt nguồn, đánh giá độc lập 007, thử trợ năng với người dùng và rà soát CI độc lập. Không đổi chính sách triển khai.
