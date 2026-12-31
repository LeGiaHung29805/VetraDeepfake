# Nhật ký kinh nghiệm VetraDeepfake

## 31/12/2026 · Đối soát Agent 007 đợt 2

Trong [bài đo mới](../../reports/vee-007-wave2.md), đặt lại tổng chi chung làm hỏng kiểm thử giới hạn tích lũy. Đã ràng buộc khoản riêng vào đúng ba tập có thứ tự, lịch sử và mức dự phòng. Đổi mã trước phát phải so lại cả nhãn, yêu cầu và các phương án dự phòng. Sau phát chỉ đọc sổ.

Khi nhiều worker cùng chọn việc, kết quả trống với SKIP LOCKED chưa chứng minh hàng đợi đã hết. Sau lần dừng ở 420 mẫu, đã chờ 25 ms giữa hai lần hỏi có hạn, đối soát đủ 5.040 mã khác nhau. Không tải lại hồ sơ. M11 trượt ở ba phép so khi có tải khác trên máy. Giữ cả lần trượt và đo riêng kết nối, SQL cùng phần ghi quan sát trước khi kết luận nguyên nhân. Khi so R0 với R4, dùng cùng bộ lọc đầu vào để tránh tính nhầm thay đổi chính sách thành lợi thế truy hồi.

## 31/12/2026 · Tách nhận đúng câu hỏi khỏi nhớ đúng việc

Trong [Eval V2 đợt 1](../../reports/vee-007-wave1.md), ba cửa sổ cùng nhận đúng 48 lượt công khai. Khi giữ nguyên câu và việc gần nhất, chỉ đổi giá trị của việc cũ, M0 và M1 đề xuất ghi đè cả dữ kiện trùng. Giữ hai cặp này cho hồi quy. Lưu lần SCREEN_GAP trượt riêng dù kiểm lại nhóm 20 ca đã qua. Không suy ra nguyên nhân từ thời lượng của cả bộ.

## 31/12/2026 · Đối chiếu hai nhánh trước khi tích hợp

Bảy tệp xung đột ở phần mở đầu do Eval V2 đã được ghép riêng. Giữ phần phê duyệt của develop, nối với lịch sử của Vee, so lại toàn bộ cây với 70bfa39. Chênh lệch chỉ được nằm trong chín tài liệu.

## 31/12/2026 · Đánh giá Vee theo giai đoạn và theo nguồn

Khi rà [Eval V2](../../specs/agent/007-agent-evaluation/spec.md#eval-v2), đếm lại [FA–FC](https://github.com/LeGiaHung29805/VetraDeepfake/blob/eb4404da874b64e6fd3085559628aa4bd99a466b/reports/vee-001-l11-timeline.csv) theo giai đoạn Q11. Cả hai lỗi rơi vào DONE. Điểm gộp 26/27 cho cả hai tỷ lệ từ chối dễ che 8/9 của nhóm này. Một lỗi bỏ sót trên chín ca đã dưới 90%, một từ chối thừa dù đúng đủ chín cũng chỉ đạt Precision 90%. Theo bản đã duyệt, chấm riêng từng giai đoạn và công bố cỡ mẫu, giữ nguyên RG08 lịch sử.

Khi kiểm [hợp đồng chấm](../../specs/agent/007-agent-evaluation/data-model.md#eval-v2), đối chiếu lớp từ chối với tập mã đã giao. TN về quyết định trả lời vẫn có thể sai nguồn. FALLBACK ở ca cần từ chối vừa là lỗi dịch vụ vừa là FN. Không cộng hai lần vào số hồ sơ. Kết quả sau sửa trên cùng đề xuất chỉ là đối chiếu ngoại tuyến, không tạo thêm quan sát thời gian.

Khi ghép tài liệu, kiểm chênh lệch với nhánh đích trước. Nhánh duyệt có thêm 114 commit tiền đề ngoài phần Eval V2. Tách riêng thay đổi của `eb4404d`, giữ nội dung cũ của `develop` và ghim các liên kết phụ thuộc theo commit. Kiểm số tệp, mục đã duyệt và đường dẫn sau khi xử lý xung đột.

## 30/12/2026 · Tra lịch sử khác yêu cầu mở lại

[FA–FC](../../reports/vee-001-l11-latency.md) có đủ nguồn Dense trong cả 27 câu cần trả lời. Với 27 câu cần từ chối, Gemini trả rỗng đúng chín lần, lớp kiểm tại máy chặn thêm 17 lần. FA03 lọt qua vì thẻ chỉ vị trí khớp đối tượng nhưng không hướng dẫn mở lại. FC01 bị từ chối dù đúng mã vì cụm “tra ở đâu” được nhận khi gợi ý rồi lại bị tính vào tên bài lúc kiểm. Kiểm yêu cầu trên toàn câu, giữ dấu và đối chiếu cùng tiêu đề, đoạn nguồn, giai đoạn và mã đã được chọn. So sánh ngoại tuyến sau khi biết lỗi phải giữ nguyên đề xuất, quyền, dự phòng và tách hẳn khỏi số đo thật.

Giữ hồ sơ đầu trong P95. FA01 hết 2,675 giây ngoài tra cứu khi CPU toàn máy trung bình 98,8%. Tách thời gian kiểm định dạng, worker và mạng, không suy nguyên nhân chỉ từ CPU. Kiểm ba định dạng độc lập, giới hạn luồng giải mã và chỉ dùng lại metadata sau khi xác minh tệp mẫu. Không dùng lại kết quả giải mã hoặc câu trả lời. Sổ giữ chỗ vẫn tính ba lượt 503 và một lượt chưa có biên nhận. Kiểm ngân sách trong unit test bằng dự phòng của chính bộ thử, gồm cả trường hợp thiếu một micro-USD và trường hợp vừa đủ.

“Búp sen dạ xem ở đâu?” mất dấu thành “da xem”. Nếu tách sai tên bài, bộ kiểm hiểu thành “đã xem” và bác nhầm giai đoạn. Chỉ tách từ “xem” khi cả tiêu đề có dấu và phần hỏi vị trí khớp. Kiểm lại nguyên mã được chọn, điểm và quyền. Giữ câu gốc trong bằng chứng. Với câu hỏi mức loa phải đối chiếu cả bài, thời điểm và đoạn trích. Khi thử câu hỏi đảo vị trí, kiểm riêng cả trường hợp thẻ đúng loại nhưng sai bài và trường hợp người hỏi không hề nêu tên bài.

### Đăng xuất khi trang tài khoản còn đọc dữ liệu

Mã `G4_VEE_TIMEOUT_L532` chỉ xác định chỗ tab đầu chờ đăng nhập. Tại máy, khi tab hai nhận lại tiêu điểm giữa lúc nhấn và nhả chuột, lần đọc nền khóa nút và trình duyệt không phát POST. Chưa xác định được chính xác thứ tự sự kiện trên runner. Giữ GET danh sách biên nhận ở trạng thái chờ để kiểm tra. Bản cũ khóa nút, bản sửa cho đăng xuất hủy lượt đọc và bảo vệ lệnh đăng xuất khi đổi trang. Vẫn khóa nút trong lúc ghi hoặc tải lên. Kiểm 204, 401, hai tab ẩn dữ liệu và số lệnh gửi, giữ nguyên thời gian chờ.

## 30/12/2026 · Tách lỗi chọn nguồn, kiểm căn cứ và độ trễ

[L11 trong lô L](../../reports/vee-001-rag-pipeline.md) bị từ chối dù Dense và Flash-Lite đều chọn đúng. Bỏ dấu quá sớm nối đuôi tên bài với cụm hỏi vị trí. Giữ dấu và ranh giới vế, chỉ đọc lại khi xác nhận được tên trong thẻ và câu chỉ hỏi nơi xem tên người mời. Đo lại bộ lọc trên vector cùng đề xuất đã lưu, giữ nguyên sai số chạy thật.

Ở 008 cần ghép hồ sơ, lượt và pha. Đặt chỗ khác gửi thật. Thiếu biên nhận sau khi gửi phải báo thiếu. Khi biên nhận muộn đến, cập nhật số đo một lần và không đưa câu trả lời cũ vào hồ sơ. Đối chiếu 36 lượt tại hồ sơ với 18 lượt lập chỉ mục riêng. Với 18 mẫu, P95 là số lớn nhất. Giữ cả hồ sơ đầu và tách thời gian chờ tra cứu khỏi tổng upload tới chốt.

Khi thêm đường dẫn cho Vee, kiểm cả danh sách API tách khỏi ENG03 v4.4 trong [CT08](../../tests/contracts/test_backend_compatibility.py). [CI lần đầu](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52589133454) còn 15 đường dẫn sau phân nhóm do thiếu `rag-lookup` trong danh sách V2. Tái hiện tại máy và bổ sung đúng POST trong nhóm V2. Giữ nguyên kiểm 14 đường dẫn còn lại, 24 đường dẫn cũ và 26 thao tác cũ. Kiểm thêm kiểu xác thực, header chống trùng, chống giả mạo yêu cầu web và các trường đầu vào, đầu ra trên cả hai API.

## 29/12/2026 · Giữ nguyên đề xuất, phân biệt xem với sửa

[Kiểm chứng M010 và M089](../../reports/vee-007-screen.md). Có đủ nguồn trong top 5 vẫn có thể thiếu một mã khi model chọn. Nếu câu cần người xem và mốc giờ, kiểm đủ hai ý trước khi hiển thị. Đuôi chỉ nơi xem tên có thể thuộc cùng chủ thể. Không bỏ đuôi có yêu cầu mới. Câu sửa giờ cần từ chối dù có thẻ lịch sử. Đối chiếu giai đoạn, sự kiện và cụm có dấu trước khi gộp từ, tránh đọc nhầm “theo dõi” thành thao tác đổi. Trên Q, lọc lại sửa được ba ca mà không đổi đề xuất. Không dùng số sau sửa thay số chạy thật.

Khi 429, chốt cả mã lỗi và lượng phí chưa biết. Đối chiếu biên nhận đầu kỳ trước khi chỉ gửi phần còn thiếu. Tách khởi tạo PostgreSQL cho các bộ kiểm trình duyệt và backend để tránh tranh chấp. Khi kiểm đường nối phải thử câu hỏi tại API hồ sơ. Thẻ an toàn và trace có sẵn vẫn chưa chứng minh hồ sơ gọi được bộ chọn nguồn.

## 29/12/2026 · Vee từ chối nhầm do bỏ dấu quá sớm

[Bằng chứng 007](../../reports/vee-007-evidence.md). Trên U, Dense có đủ nguồn trong top 5 cho 72/72 câu, Flash-Lite đề xuất đúng 71 nhưng chỉ 60 câu được trích đủ. Tám câu trong một nhóm bị nhầm danh từ với lệnh hủy. Phân biệt danh từ và mệnh lệnh ở cả hai bước xét thao tác. Giữ dấu để đọc câu, kiểm tra lần nữa khi câu có cả ý tra lẫn ý sửa. W009 và W110 bỏ qua ý sau liên từ “cùng”. Kiểm tra cả khi “cùng” chỉ một ngữ cảnh chung. Ở X, cần thêm một câu trả đúng để đạt Recall. Kiểm tra đuôi hỏi vị trí, yêu cầu tra thời điểm và chủ thể mới trước khi trích thẻ. Tám lỗi Y đến từ một nhóm khi tên cây bị hiểu nhầm thành từ nối. Kiểm cụm xuất hiện trên nhiều tiêu đề trước khi đếm vế. Trên Z, đã giảm số câu chặn nhầm 28 → 8. Khi có dấu, nhận biết từ chỉ nhận xét khác với giá vé. Khi không dấu, nhận biết động từ mô tả người từng sử dụng nhờ các từ đi cùng. Tách quyền đang xin với quyền đã cấp. Trên M, hai bộ lọc cùng dùng một đề xuất cho từng câu, bản mới đúng thêm 7 và sai thêm 0. Khi lần lượt bỏ từng nhóm nguồn, 9/9 phần còn lại đạt cả hai nhóm ngưỡng. Một đề xuất thiếu thẻ thứ hai và một đuôi hỏi tên bị tính thừa. Báo cả hai chiều và mẫu số. Chỉ một từ chối nhầm nữa với cùng 45 lần đúng sẽ khiến Precision từ chối xuống 93,75%. S077 trả lựa chọn không hợp lệ, S082 qua mốc dự phòng dù HTTP còn kịp. Cả hai tính là lỗi, không gọi bù.

## 29/12/2026 · Đánh giá chọn nguồn tách khỏi diễn đạt

[Agent 007](../../reports/vee-007-paired.md). Giữ dấu khi kiểm “dùng”, “ứng dụng”, “chứ?” rồi kiểm phủ định. Dense tìm đủ top 3 ở 48/48 câu nhưng điều kiện trước sinh bỏ sót 17. G3 chọn đúng 11/12 câu gián tiếp và chọn thừa ở 5/12 câu cần từ chối. Phải đo cả hai. Luồng mạng đầu thử ghi SQLite của luồng chính làm ngắt sau 24 mục K0. Đã tách luồng mạng khỏi ghi sổ, lưu vector ngay theo hash và kiểm lỗi này bằng test. Chặn 24 hash đó khi khóa K2. Cộng chi phí cả phần dừng.

## 29/12/2026 · Độ trễ Gemini và PAUSE

[Đối chiếu các vòng](../../reports/vee-latency.md). Rút gọn đầu vào chưa đủ để giảm P95. Thử cùng câu, kiểm đủ nguồn, bấm giờ đến khi nhận trọn câu và xác nhận trên tập khác. Không tính lượt về V2 là câu Gemini đạt. M11 bản A qua 12/12 vòng chính nhưng trượt một lần ở pool khi đo thêm. Đăng ký ghi PAUSE sau khi gửi thành công thân phản hồi và tạo mã trong tác vụ nền. Bản B qua 18/18. Đo riêng chỉ cho thấy phần thu thập trong lệnh giảm 0,0181 ms ở P95 trên pool. Không gán toàn bộ biến động cho trace. Giữ ca hai tab chờ đăng xuất từng trượt CI để theo dõi.

## 29/12/2026 · Ngữ cảnh, RAG và kiểm EXPLAIN

[Kết quả và cách kiểm](../../reports/vee-grounding.md). Không dùng khoảng cách giữa hai nguồn đều cần cho câu trả lời để loại một câu hỏi nhiều ý. So nguồn yếu nhất trong tập với ứng viên ngoài tập và thử rút từng nguồn. Ở M11 phải tách thời gian lấy kết nối ngay trên phản hồi ở hạng P95. Đếm 8 và 18 lượt chậm cho thấy vì sao P95 nhảy bậc dù trung vị gần như cũ. Khi đọc Q01, giữ rõ ai được yêu cầu và chặn suy diễn mã bưu gửi thành OTP.

Đối chiếu ID trước khi cộng số ca. Hai bộ kiểm thẻ có 108 ca chung nên 126 và 144 ca chỉ bao phủ 162 mã. Với V1, “đổi” trong câu hỏi hóa đơn có thể nói về ứng dụng. Khi siết điều kiện phải giữ cả câu ngắn “Hóa đơn báo đổi tài khoản” và trường hợp đã lộ mã.

## 28/12/2026 · Lời hỏi tiếp và dự phòng M2

[CT07](https://github.com/LeGiaHung29805/VetraDeepfake/actions/runs/52299460902) cho thấy không thể dùng chủ thể đầu câu cho mọi vế. Cần kiểm cả người thực hiện và hành động trước ranh giới vế. Ví dụ “chuyển lời” không chứng minh có chuyển tiền. [Các ca về chủ thể](../../backend/tests/test_vee_followup_clauses.py) kiểm đoạn NFC, lời trích, thiếu đích và nhiều đích. Kiểm riêng hai nhánh CT07 qua API để chắc chỉ bỏ `SECRET_SHARED` sau xác nhận mà vẫn giữ `AUTH` trực tiếp.

Một lời xin hướng dẫn không cần có dấu hỏi hay đích có thể sửa. Khi M2 trả không có đích và từ chối đề xuất chỉ đọc của Lite, người dùng mất một câu đã hiểu đúng. [Đợt dev tiếng Việt](../../reports/vee-followup-dev.md) ghi nhận 4 lượt phục hồi và 2 lượt bị chặn sai. Tách kết quả trước và sau khi chọn, giữ cả lượt mất đúng và so cặp trên phản hồi của cả hai bản. Trên 12 lượt cả hai cùng qua kiểm, mức tăng chỉ còn 1 lượt, trong khi toàn bộ 36 lượt tăng 20.

Thử riêng “chị mình” và “chỉ mình” trên câu NFC lẫn NFD. Khi đối chiếu thao tác, không để Q11 đang chuẩn bị ghi đè thông tin đọc, gửi, tự nhập hoặc phủ nhận yêu cầu. Kiểm tên mô-đun cùng đường dẫn và dấu mã của bản thử. Từng có lượt kiểm phụ trỏ về mã gốc thay vì bản sửa, đã loại lượt đó và kiểm lại đúng nguồn. Khi đã xem lỗi, số đo sau sửa chỉ chứng minh ca hồi quy.

Đếm cả HTTP 503, giữ chỗ khi thiếu token và chỉ đi tiếp từ vị trí chưa từng gửi. Kiểm SHA của đề, nhãn, mã, sổ và điểm trước khi chấm lại ngoại tuyến. Để kiểm sự phụ thuộc ngữ cảnh, dùng thêm hai ảnh chỉ khác giá trị đã xác nhận. Hai câu cùng mong đợi FOLLOW_UP chưa chứng minh bộ đọc phân biệt được hai trạng thái. Chạy test API trên DB thử riêng đã cấp, không để bộ kiểm tự tìm cổng mặc định.

## 28/12/2026 · Đổi model giữa đợt và đo câu nhắc

Khi chuyển model, dấu yêu cầu thay đổi dù câu gốc giữ nguyên. Để ngăn phát lại, kiểm đủ thứ tự các lượt trước, ghép từng mã mới với đúng vị trí chưa gửi, khóa phiên mẹ và đối chiếu số vị trí khác nhau sau khi chấm. [Đợt Lite](../../reports/vee-context-v2.md#flash-lite) có 48 vị trí hiểu, chia 32 và 16. Không so hai model trực tiếp trên hai nhóm khác nhau.

Nếu chỉ lấy bảy phản hồi hợp lệ, Lite đúng 5 còn M2 đúng 1. Tính cả 16 lượt thì còn 5 so với 4. Ba lượt M2 đúng bị bỏ khỏi phép so đầu vì Lite hết giờ hoặc bị loại. Tách lỗi kiểm hợp đồng `UNSUPPORTED` khỏi lý do `UNSUPPORTED` trong phản hồi hợp lệ nhưng hiểu sai. Trong cả hai trường hợp vẫn giữ xác nhận của người dùng.

Một lượt vượt hạn nhận 10 giây nhưng đo thực tế tới 47.235 ms. Lưu giá trị gốc kể cả khi không nhận câu trả lời, tách P95 mọi lần gửi và P95 khi nhận được phản hồi. Nếu có đợt mới, đo riêng thời gian kết nối, byte đầu và đọc hết. Không kết luận thời gian suy luận của model từ đồng hồ ở máy.

## 28/12/2026 · Phân biệt xếp đúng, đủ ý và qua ngưỡng

Ở [C04–C05](../../reports/vee-context-v2.md), lưu đúng sau khi dùng lệnh chuẩn có thể che lỗi hiểu. Tách điểm trước xác nhận, điểm sau lệnh và cả cặp. Một phát ngôn rút dữ kiện không phải xác nhận trạng thái phủ định. Kiểm sai chủ thể trước khi nhận gợi ý. Đối chiếu hành động thực và số câu hỏi với mã dừng ở phòng thử. Ca INSUFFICIENT được gom vào `ambiguous` vẫn có thể không hỏi.

RRF xếp đúng 8/8 sau lọc mà giữ 2/8 vì chênh điểm hiệu chỉnh trên bốn câu dev lớn hơn toàn bộ chênh điểm của các ca nhiều ứng viên. Khi Dense tăng từ 7/8 lên 8/8 với đoạn con, giữ chung ngưỡng K0 xóa mức tăng ấy. Đo hạng thô, hạng sau lọc, ngưỡng, đủ ý và ý ra được theo cùng mẫu số. Không chọn ngưỡng trên tập đã xem.

Khi so Q0 và Q1, giữ nguyên bộ lọc dùng dữ kiện đã xác nhận. Ở K0, BM25 đều đạt 6/8 sau ngưỡng nhưng có hai câu tốt lên và hai câu kém đi. Dùng mã lần chạy và từng cặp để đối chiếu. Chỉ nhìn tổng có thể bỏ qua thay đổi này.

Sai sót ban đầu là trộn tổng đã gửi của thí nghiệm với số lượt theo ngày của dự án. Bộ đếm tại máy đạt 20 khi Studio của dự án đang chọn là 8/20. Chỉ dùng số Studio sau khi khớp đúng hàng và đợi qua độ trễ cập nhật. Khóa một bản đối soát, cộng tất cả lượt sau đó, bảo toàn 81 biên nhận và các khoản giữ. Kiểm cả việc dùng hai khóa chung dự án qua cùng một số đếm.

Với nhà cung cấp, sổ phải giữ trạng thái trước khi gửi, kể cả khi dừng giữa chừng. Đếm cả 503 và timeout vào số lượt đã dùng. Không tự gửi lại khi chưa có biên nhận, giữ dự toán, ghi token chưa biết. Chỉ chấm phản hồi có thật và báo riêng lỗi trên tổng lượt đã gửi. Đối chiếu cùng hash khi chặn mạng. Kiểm cả với biến CI của runner, thử biên đổi ngày theo giờ Thái Bình Dương. Xác định gói bằng cột Billing Tier của đúng khóa. Models API không thay thế bước này.

Trong 32 lượt hiểu đầu, hai lỗi câu nhắc cùng một họ. Giữ hai nhánh khi ước lượng bất định. Đối chiếu quyết định trên đúng tập con nhận được, đồng thời báo tỷ lệ đúng trên mọi lượt đã gửi. Một khoảng ký tự không hợp lệ bị loại trước khi tính điểm ngữ nghĩa. Không suy diễn vị trí thay thế.

Cảnh báo Pydantic khi kiểm sửa đồng thời không tái hiện khi chạy riêng 28 ca. Tách riêng việc dựng FastAPI trên Python 3.12, 16 lần dựng trong hai luồng gây 2 cảnh báo `UnsupportedFieldAttributeWarning`, 32 lần dựng tuần tự không có cảnh báo. Dấu vết dẫn từ `client(env)` qua khâu đăng ký route đến `TypeAdapter` trước khi gửi. Chuẩn bị hai trình khách trước, giữ hai luồng, điểm hẹn, hai lệnh và điều kiện một 200, một 409. Kiểm cả AUTO_MISS và EXPLAIN. Không tắt cảnh báo.

Khi kiểm `test:local-config` trên Windows, Node cần gọi đúng Python của backend để dựng chứng thư thử. Python toàn máy thiếu SQLAlchemy làm cả bốn ca dừng ở khâu chuẩn bị. Đặt `VETRA_TEST_PYTHON` tới trình thông dịch của môi trường backend rồi kiểm lại 4/4.

## 28/12/2026 · Sửa và rút trong cùng hồ sơ

[CT01 và CT11](../../reports/vee-context-p0.md) cho thấy chỉ so luật và thẻ sẽ bỏ sót lỗi. Hai hồ sơ cùng R08 và K35 vẫn phải phân biệt “chưa bắt đầu” với tiến độ đã rút. Gắn căn cứ vào đúng lần phát và nguồn, đóng phần phụ thuộc khi mất nguồn, kiểm sau tải lại, chốt và mở lại. Giữ Q07 nếu người dùng chỉ rút yêu cầu chia sẻ. So phiên bản lệnh kèm căn cứ lần nữa khi P1 đến muộn.

Gợi ý tiếng Việt từng nhận nhầm ý định gọi thành đã xác minh và lần chuyển thất bại thành đã xong. [Ca kiểm bổ sung](../../backend/tests/test_vee_context_language.py) tách ai yêu cầu, ai thực hiện, kết quả và đối tượng của động từ. Khi không phân giải được, cho chọn tay. Áp dụng cùng điều kiện cho lệnh rút. Với P95, tách thời gian trước khi vào Vee và chi phí của bộ nhớ trên chính phản hồi ở hạng 152. Giữ đủ mọi vòng và phân biệt vòng lặp mới với vòng lặp dùng lại.

## 27/12/2026 · Kiểm sau sửa và kiểm lợi ích của truy hồi

Đọc [các điểm tích hợp](../../specs/agent/001-agent-orchestration/context-v2/research.md) cho thấy sửa một câu chủ động có thể gỡ cả đáp án đến sau cùng việc dù chưa xác định quan hệ. Đề nghị [gắn phụ thuộc theo phiên bản](../../specs/agent/001-agent-orchestration/context-v2/data-model.md) và kiểm cả lượt nhắc lại. Câu “chưa bấm chia sẻ” chưa phân biệt đang chuẩn bị với chưa bắt đầu. Rút tiến độ là bỏ lời khai, không phải phủ định.

Trong [bộ giáo dục 44 câu](../../reports/vee-gemini.md), cả 16 câu VERIFY chỉ còn một nguồn hợp lệ sau lọc. [Phép thử đề nghị](../../specs/agent/001-agent-orchestration/context-v2/evaluation.md#candidate-matrix) tách trường hợp một, nhiều, thiếu nguồn và đối chứng tắt truy hồi. Đã kiểm các ví dụ JSON và liên kết trong specs, chưa có số đo mới cho mô hình.

## 27/12/2026 · G4 phải kiểm đúng phản hồi và trạng thái đã hiển thị

`78cde88` có hai tiến trình Node lỗi nhưng báo cáo cũ không ghi dòng. Thử 95 lần trên thành phần React cô lập không tái hiện lỗi, kể cả khi giảm tốc CPU. Sau chỉnh, 24 thao tác thử lại kiểm đúng 48 yêu cầu. Hai lỗi chủ động trong thư mục tạm được phân loại đúng theo dòng và không lộ chuỗi đánh dấu. [Giới hạn bằng chứng](../../specs/agent/review-rag-llm-ci.md#g4-trên-nhánh-hướng-dẫn-v1) vẫn áp dụng. Không dùng phép thử cô lập để đổi kết quả CI hay chấm AI.

## 27/12/2026 · Dùng câu mới để kiểm lỗi tìm hướng dẫn

[Bảng truy hồi](../../reports/vee-v1.md#thuật-toán-và-mẫu-số) cho thấy Dense chọn được đúng mục đầu tiên 102/106 nhưng không tự từ chối 30 câu âm. Giữ nguyên hai bước mỗi tình huống, kiểm mục đích, thời điểm và đối tượng. Tách cùng nick khỏi xác minh độc lập, chuyển kênh khỏi chuyển tiền và giới hạn tệp khỏi hạn mức thanh toán. Dùng 94 câu mới để so kho rồi 100 câu ngắn qua HTTP để kiểm phần sửa. Không chấm đè số cũ. Một nguồn không mở được trên máy thử không tự mất quyền, một đường dẫn thay thế mở được cũng không cấp lại quyền bị rút.

Trong 8 ca nhúng trực tiếp, bước tại máy đúng 8/8, gọi thêm Gemini giữ được 5/8. Ghi riêng lỗi 503, không chọn và đến muộn. [Tách giá và đồng hồ](../../reports/vee-v1.md#token-và-chi-phí-đã-biết) giữa lập chỉ mục, nhúng câu hỏi, chọn đoạn và HTTP để không quy nhầm lợi ích của cache cho LLM.

## 27/12/2026 · Phân biệt truy hồi, câu được nhận và câu kịp thời

[Báo cáo Gemini](../../reports/vee-gemini.md) đối chiếu theo mã câu. Cả 16 VERIFY chỉ có một nguồn hợp lệ từng câu. 13/16 câu qua kiểm ở cả edu02 và edu03 nếu đếm riêng từng lượt, nhưng chỉ 12 câu cùng qua hai lần. Chỉ 5 câu edu03 về kịp trước 3 giây và qua kiểm. Tính lại token từ từng dòng vì tổng cũ của edu02 lẫn phần embedding. Cộng cả truy vấn trước lỗi sinh, chỉ tính chỉ mục chung một lần và để trống phí 503 chưa biết. Ba lỗi UNSUPPORTED đều ở K07, chưa đủ thông tin phân biệt nguyên nhân chi tiết.

Kiểm cấu hình HTTPS của frontend trên Windows cần `VETRA_TEST_PYTHON` trỏ tới Python trong môi trường backend. Python hệ thống thiếu SQLAlchemy làm hỏng bước tạo chứng chỉ thử. Chạy lại bằng môi trường backend đạt 4/4.

[Đối chiếu G4](../../specs/agent/review-rag-llm-ci.md#kết-quả-ci-của-bản-tổng-hợp) theo cùng mã ca từng lượt. Hai biến thể `authorized` và `simulated` đều qua ba lần chạy riêng và một lần chạy chung với Chromium Headless Shell trên Windows. Khi thử riêng nút gửi lại sau ngắt mạng, cả 60 lần ở Chromium và 225 lần ở Headless Shell đều thấy sự kiện gửi ngay sau Enter. Chưa tái hiện lỗi của runner. Không suy nguyên nhân từ thời lượng hay nới timeout khi chưa xác định bước lỗi.

## 27/12/2026 · Vee và dữ liệu gửi nhà cung cấp

Kiểm Q07 độc lập với căn cứ, HINT phải tồn tại trước chốt và PAUSE không phát lại khi chốt. HTTPS đã qua 24 ca theo tầng. CI đầu thiếu VETRA_TEST_KEY trong môi trường cô lập, tạo khóa thử một lần trong runner. TEST_R8 có cờ cấm gửi nhà cung cấp. Chỉ dùng bộ ví dụ độc lập được ghim, khóa truyền qua biến môi trường máy chủ.

## 27/12/2026 · Quyền giao và bằng chứng của Vee

Đối chiếu [thứ tự kiểm của 001](../../specs/agent/001-agent-orchestration/contracts/orchestrator-local.md#thứ-tự-khi-nhiều-điều-kiện-cùng-sai) với [008](../../specs/agent/008-vee-monitoring/data-model.md). DISPATCHED có thể đã ghi trước khi tiến trình gọi bộ giả lập. Không suy số gọi từ mốc này, không phát lại để bù trace thiếu. Đề xuất kiểm OR-A20/27 và M07 với lỗi giữa hai mốc.

Tách hạn chấp nhận kết quả khỏi quyền đọc sau chấp nhận. Tình huống LG06 phải kiểm cả khi nhận và khi ghi. Dùng ca CG08 cố ý đảo nguồn ở đầu ra thử, giữ nguyên chuẩn để phát hiện lỗi. Đây là phương án kiểm sau duyệt, chưa có kết quả chạy mới.

## 26/12/2026 · Ba lỗi dễ bỏ qua khi duyệt Vee

Từ [đối chiếu VinUni với D08–D10](../../specs/agent/review-rag-llm-ci.md), một danh sách rỗng chưa chứng minh thiếu thẻ. Phải so tập khóa dự kiến và đã xét, kiểm quyền lại khi dùng cache. JSON đúng khung vẫn có thể đảo nguồn E1/U1. Giữ nguyên câu D2 và đảo refs để kiểm bộ chấm.

Đã đối chiếu [Project checks](../../.github/workflows/check.yml) với các ca backend, trình duyệt và P95. Build thành công chưa chứng minh có ca Vee chạy. Đề xuất so khóa ca theo commit, thử bỏ ca và tiêm lỗi sai nguồn trên bản cô lập. Chưa chạy các phép thử mới.

## 24/12/2026 · Rà OR-A23 trước khi triển khai

Đối chiếu [điều kiện Q16/Q17/Q19](../../reports/vee-question-card-gates.md) với [24 ca](../../specs/agent/001-agent-orchestration/review-24.md). Kho trống toàn bộ có thể chặn phát Q16 hoặc Q19 trước khi đến MISS. Cần chứng minh lựa chọn khác đổi thẻ, không bỏ qua 004. Giữ E2/E4 ở tầng luật. Kiểm nghĩa D3 theo vai trò có trong nguồn. Các con số 9 lượt, 8 đúng và một bị loại chỉ là kỳ vọng, chưa phải kết quả chạy.

## 24/12/2026 · Phân biệt chờ kết nối và chi phí xử lý PAUSE

Đọc đúng phản hồi hạng 152/160 của từng nhánh. Có lần tổng thời gian lấy kết nối giảm nhưng P95 phản hồi vẫn tăng. Khi bỏ thử từng cặp, hai lượt vượt cũ vẫn vượt trong cả 160 cách. Đếm riêng mỗi lần lấy kết nối, đọc cấu hình và chạy SQL, tách phép chẩn đoán khỏi phép xét đạt. Ghép kiểm tra phục hồi vào giao dịch Vee, giữ kiểm tra trước xác thực, kiểm lỗi commit và dọn giá trị cấu hình trước khi giao việc nền. Xoay thứ tự bốn phép so giữa ba vòng, dùng thư mục mới và giữ cả lần vượt. [Bằng chứng](../../reports/vee-pause-stability.md).

## 24/12/2026 · Đo PAUSE và đọc trace bị cắt

Hai phép P95 dùng kết nối mới vượt 10% ở lượt đầu trên bản hoàn thiện dù số lần lấy kết nối vẫn là hai. Chạy lại từng cấu hình với 5 cặp làm nóng và 160 cặp đảo thứ tự, giữ lại cả lượt vượt và lượt đạt. Không cộng các phân vị hoặc suy nguyên nhân từ chênh lệch P95. Không chạy hai bộ tạo schema cùng lúc. Để kiểm tóm tắt, đặt 201 mốc trước quyết định và so với tóm tắt gốc, sau đó rút quyền thẻ và kiểm mã không còn trong JSON. Chỉ tăng chiều cao lúc chụp sau khi kiểm bố cục ở chiều cao gốc. [Kết quả](../../reports/vee-monitoring.md).


## 24/12/2026 · Ngắt dòng nhãn và giá trị ở dashboard 008

Trang không cuộn ngang vẫn có thể tách một từ hoặc con số khỏi ý nghĩa của nó. Khi tổng hợp nhiều thuộc tính, dùng hàng nhãn và giá trị, cho giá trị xuống dưới nhãn ở màn hình hẹp. Kiểm cả lúc mở chi tiết, kích thước thực của ô lọc, vị trí nhãn và font đã tải. Dùng cùng phép kiểm trên ba cỡ màn hình sau khi sửa CSS chung. Ca Vee dùng kho đã duyệt từng hết thời gian chờ khi tải lại trong lúc build frontend. Chạy lại riêng với bản build giữ nguyên thì đạt. Không build đè thư mục dist trong lúc chạy kiểm HTTPS. Bộ kiểm Node cần VETRA_TEST_PYTHON trỏ vào môi trường backend để có SQLAlchemy. [Ảnh và biên bản](../../reports/vee-monitoring.md).

## 24/12/2026 · Đọc trace Vee mà không làm thay đổi hồ sơ

Một GET phiên của chủ hồ sơ có thể đánh dấu EXPLAIN đã trả hoặc chuyển sang dự phòng. Vì vậy monitoring đọc m17 trực tiếp. Khi rút sau chấp nhận, m17 thay thời điểm hoàn tất. Lưu riêng mốc chấp nhận đã lược trước khi thay thế. Đối soát 10 lượt đọc với bộ đếm, mốc dùng và trạng thái gốc. Tách bản ghi theo revision khỏi lượt chốt theo version. Playwright tìm Chromium 1259 trong khi máy có 1255. Đặt `CHROMIUM_PATH` cho tiến trình kiểm thử, chạy lại cả màn hình cũ và M01 thay vì thay bản trình duyệt của máy. [Biên bản](../../reports/vee-monitoring.md).

## 24/12/2026 · ML0 tiếng Việt

Lượt đầu lệch luật 25/100 trên 007. Tách nhầm “còn” trong “trả phần còn lại”, dùng “không được kiểm tra” để phủ định PAY và thiếu thông tin công bố làm đổi luật. Tách áp lực khỏi phủ định yêu cầu, kiểm câu kề và bổ sung mã nội dung. Chạy lại cùng 100 ca khớp luật, kiểm chéo 45 ca có nhãn vai và phạm vi. Sáu nhãn APP của EE1 khác định nghĩa 003, giữ trong [chẩn đoán](../../reports/vee-ml0-dev.json). Dùng thử đảo cực tính để chắc bộ chấm bắt được sai sót.

PostgreSQL trả `tuple concurrently updated` lúc Alembic chuẩn bị schema cho kiểm thử kho. Ca đó chạy riêng qua, sau đó chạy tuần tự cả nhóm mở rộng 298/298. Tránh chạy đồng thời các lượt dựng quyền trên cùng cụm thử.

## 24/12/2026 · M01 và nguồn đếm của 008

[Đối chiếu một hồ sơ](../../specs/agent/008-vee-monitoring/quickstart.md) bằng GET operator sau khi chốt. 008 đang lấy finalizations và decision_snapshots của luồng cũ. GET bổ sung trả K06 ở v1, GET thường lại hoãn đọc, không thể dựng lịch sử thẻ từ phiên cuối. Tránh gọi explain.project khi đọc dashboard vì có thể ghi used_at hoặc FALLBACK. Khi chạy ba bộ nền, hai ca Shadow lỗi ở Alembic m01 với `tuple concurrently updated`. Chạy riêng hai ca đạt 2/2. Tránh nâng schema thử đồng thời, không sửa migration để xử lý lỗi này.


## 23/12/2026 · OR-A01 sau sửa

Ca mới trên mã cũ dừng ở `PAUSE waited for the card reader`. Dùng sự kiện đồng bộ để phân biệt phản hồi hoàn tất và thời điểm bắt đầu tra kho, tránh ngưỡng mili giây tùy máy. Tách cả việc nạp danh mục mẫu và khóa thu hồi khỏi đường trả cảnh báo. Phiên kho phát hành chỉ ghim ID của bản đã commit. Lần đọc nội dung luôn kiểm lại quyền và thu hồi. Khi cập nhật danh mục mẫu, đối chiếu SAMPLE_DIGEST với TEST_R8 bằng test_pinned_sample_metadata_matches_catalog.

Cảnh báo từ sự kiện OTP của job có thể hiện trước kết quả phiên. [Bài Chromium](../../frontend/tests/vee-v2.mjs) tắt sự kiện trong phản hồi job kiểm soát và đối chiếu chính lời dẫn phiên cùng số câu. Bốn ca local-https lỗi khi gọi Python hệ thống thiếu SQLAlchemy. Đặt thư mục Scripts của môi trường backend lên đầu PATH riêng tiến trình chạy node, kiểm lại 23/23 đạt. [Số đo và các điều kiện](../../reports/vee-early-pause.md).

## 23/12/2026 · Vee · P95 và thời điểm trả PAUSE

Chênh P95 thấp giữa V2 và Shadow có thể che việc cả hai chờ tra kho. Khi thử mẫu 03-voice chỉ upload thì chưa có căn cứ và trả INSUFFICIENT. Ghi căn cứ OTP từ fixture trước khi worker gắn P1, giữ hàm đọc kho bằng sự kiện rồi quan sát HTTP. Hai lần đều chỉ nhận PAUSE sau khi nhả kho. [Ca tái hiện](../../specs/agent/007-agent-evaluation/local-regression.md#pause-kb) dùng schema thử riêng. Không lấy thời gian giữ giả lập làm SLO.

Bộ scopes44 khóa R7. Đổi riêng bản ghim trên bản sao trong bộ nhớ làm sáu thẻ trống chuyển sang K35. Giữ phép thử này riêng với 20 cặp đã có nhãn hai kho. Bốn ca chuyển từ VERIFY sang PAUSE sau trả lời cho thấy phải chấm theo thời điểm đủ căn cứ.

## Vee · Phát lại ngữ cảnh qua phiên

Chỉ dùng đáp án đã gắn nhãn khi phiên phát đúng mã câu hỏi và đúng phạm vi. Ca cố tình đặt sai mã xác nhận bộ đo ghi sai lệch và bỏ trống kết quả cuối. Đếm thẻ chính của 33 ca ngữ cảnh riêng với tất cả thẻ được trả trong 20 cặp KB. Hai lần chạy cùng manifest cho cùng kết quả. [Biên bản](../../reports/vee-007-labeled-context.md).

## Vee · Kiểm chung bộ chọn câu và kho tri thức

Phát lại lõi có bộ chọn thẻ nhưng API từng gọi bộ chọn rỗng ở bước mở phiên và trả lời. Dùng ca HTTP đặt nhãn ở lớp dữ kiện và kiểm quyền lúc mở câu, đọc lại và trả lời. Dùng cùng lần đọc kho trong giao dịch để thử đáp án và dựng phản hồi. Khi thu hồi thẻ làm mất lý do hỏi, giữ số câu đã phát và đóng đường gửi đáp án đến muộn. [Biên bản](../../reports/vee-question-card-gates.md).

## Vee · Đối chiếu ngữ cảnh với bản ghim

Kiểm đổi bản trong lúc Q11 đang mở. Rút nguồn riêng của K35, xác nhận K39 còn hợp lệ, sửa và rút Q11 để phát hiện hồi sinh thẻ cũ, rồi rút nguồn chung trên hồ sơ đã chốt. Đếm precision theo thẻ và recall theo ca đủ điều kiện. Ghi riêng 36 ca quyền mô hình hóa ở hợp đồng vì TEST_R8 cục bộ dùng thẻ dựng và API có quyền hiện chỉ thử nhóm đầu. [Mẫu số và giới hạn](../../reports/vee-kb-context.md).

## Vee · Focus khi sửa và khi thử lại

Thử bằng bàn phím bắt được ba trường hợp focus về đầu trang. Khi hủy sửa, trả focus về nút mở sửa. Khi lệnh thiếu xác nhận, đưa focus tới nút thử lại có liên kết với thông báo lỗi. Khi bản đọc tri thức chậm, giữ điều khiển bàn phím khả dụng và hủy lượt đọc nền nếu người dùng gửi lệnh. Kiểm cả gián đoạn trước khi lưu và mất phản hồi sau khi lưu để xác nhận dùng lại đúng yêu cầu. [Bàn giao và ma trận kiểm](../next_turn/README.md#vee-v2--bàn-phím-và-phục-hồi-thao-tác).

## Vee · Thử lại sau khi quay lại tab

Trên hồ sơ mẫu 01, ngắt một POST Q15 rồi kích hoạt đọc lại khi tab lấy focus. Bản cũ xóa thao tác đang chờ trước khi biết máy chủ đã ghi hay chưa. Bản sửa giữ yêu cầu trong bộ nhớ của trang qua lần kiểm quyền và dùng lại đúng khóa khi người dùng bấm thử lại. Đã kiểm trường hợp mất phản hồi sau khi ghi, số câu trả lời không trùng, và luồng ẩn cả nút thử lại lẫn dữ liệu hồ sơ khi GET báo hết quyền.

## 23/12/2026 · Diễn tập m18

[Chạy thử qua trình duyệt](../../reports/vee-shadow-local-m18.md) cho thấy có thể tạo phiên khi P1 PENDING. Đợi P1 gắn rồi đọc lại cùng hồ sơ, không upload lần nữa. Dùng localhost đúng SAN và chứng chỉ có sẵn cho Node. Tránh đặt tên công cụ Python trùng inspect của thư viện chuẩn. Khi so điểm, dùng current_report theo quyền và revision. Chốt không tạo điểm mới.

## 23/12/2026 · Tách chi phí kết nối khi đo M001-04

Đo riêng tổng thời gian lấy kết nối mỗi POST và phần còn lại trước khi tính P95. Không cộng hoặc trừ trực tiếp các phân vị. Lượt 40 cặp tái hiện mức tăng +24,11%. Sau khi hợp nhất xác thực và xử lý phiên, kiểm đủ 160 cặp mỗi cấu hình và kiểm commit lỗi phải trả 503, cho phép thử lại và không chạy Shadow. [Kết quả](../../reports/vee-risk-p95.md) ghi cả lượt vượt trần và giới hạn suy rộng.

## 23/12/2026 · Đo Shadow khi P1 còn chờ

Giữ mọi hồ sơ OTP ở QUEUED suốt phép đo làm đầy hàng đợi và trả 429. Dọn đúng hồ sơ tổng hợp vừa đo trong schema tạm trước cặp mới. Không tăng sức chứa. TestClient chờ cả tác vụ sau phản hồi, nên ghi mốc gói thân ASGI đầu tiên. [Hai phép đo](../../reports/vee-risk-shadow.md) cho P95 +16,47% khi mỗi lượt mở kết nối mới và −4,87% khi dùng lại kết nối. Giữ cả hai kết quả và tách độ trễ bộ tính khỏi độ trễ API. Chưa đủ căn cứ để gán chênh lệch cho một nguyên nhân.

## 23/12/2026 · Phân biệt điểm nền và điểm đủ thành phần

Khi so B0–B3, phải tính cả mức tối thiểu của loại thao tác. Với 60/40, VERIFY tối đa 70 và PAUSE đủ loại tối thiểu 73⅓. Dùng ngưỡng 70 của v1.0 cho 60/40 sẽ xếp sai một số ca VERIFY. [Bộ kiểm](../../specs/agent/check_risk_policy.py) so các cận bằng số nguyên. Điểm nền thiếu thành phần, khoảng và NA được kiểm riêng. Đối chiếu tài liệu không thay thế đo ứng dụng.

## 23/12/2026 · Điểm hậu quả và mức cảnh báo

Đối chiếu mã và sổ quyết định FIN19 cùng phiên bản. Phân biệt phê duyệt hướng chính sách với cấu hình thực thi. [H04 và H06](../../specs/agent/001-agent-orchestration/risk-score.md#ca-đối-chiếu-cho-or-a26) giúp phát hiện việc dùng nhầm mức tiếp xúc làm mức khẩn. Giữ tiến độ chưa rõ thành khoảng, tránh suy đã thiệt hại chỉ từ Q11.

## 23/12/2026 · Lời diễn giải linh hoạt

Giữ nguyên refs trong ca sai nghĩa để kiểm phần nội dung. Hỏi lại cùng tài khoản khác với xác minh độc lập. So sánh cả câu đúng bị loại và câu sai lọt qua. [Các cặp đối chứng](../../specs/agent/001-agent-orchestration/scenarios.md#đối-chứng-cho-bộ-kiểm-nghĩa) dùng cùng căn cứ cho hai cách viết. Khi kiểm liên kết nội bộ, tính cả neo HTML khai báo trực tiếp như r8 trong metrics.md để tránh báo lỗi nhầm.

## 23/12/2026 · Phân biệt yêu cầu chia sẻ và căn cứ diễn giải

Q15 Có và APP suy ra từ câu này chỉ đóng góp một mệnh đề. [Ca kiểm thiếu K35](../../specs/agent/001-agent-orchestration/contracts/orchestrator-local.md#ca-q15-thiếu-k35) cần thêm một quan sát độc lập có nhãn. Dùng kho hợp lệ thiếu thẻ từ đầu cho ca dương, dùng thu hồi làm đối chứng chặn lượt. Đối chiếu cặp bí danh E1 và U1 giữa JSON yêu cầu và phản hồi trước khi duyệt.

## 22/12/2026 · Agent 001 và 006 · Phép thử phiên hết hạn

Mô phỏng thời điểm vượt hạn tại lớp kiểm quyền thay cho sửa cột lưu trữ được ràng buộc bởi PostgreSQL. Đo gói V2 bằng dấu thời gian ASGI gửi body đầu tiên vì TestClient có thể chờ background task trước khi trả kết quả test. [Biên bản](../../reports/vee-explain-acceptance.md).

## 22/12/2026 · Agent 001 và 006 · Giữ V2 khi EXPLAIN lỗi

Lưu chốt và giữ lượt trước khi giao bộ sinh giả lập. Dựng lại câu từ mã đã duyệt. Đo mất thời gian ở adapter và UI riêng. Preview 8446 dùng schema thử riêng để giữ dữ liệu 8443 và tránh nâng migration của database chính. [Bằng chứng](../../reports/vee-explain-local.md).

## 22/12/2026 · Agent 001 và 006 · Phân biệt MISS, thiếu quyền và lỗi kho

Dự thảo EXPLAIN yêu cầu kết quả tra KB có lý do rõ tại lần chốt. Một trường knowledge rỗng có thể do thiếu điều kiện, lỗi kho hoặc thu hồi nên thiếu căn cứ để đặt lượt. Kiểm nguồn và nghĩa khi nhận kết quả, rồi kiểm lại snapshot và quyền khi trả. Đếm riêng giữ lượt, chuyển giao giả lập, ra mạng và dùng kết quả. [Phiếu duyệt](../../specs/agent/review-explain.md).

## 22/12/2026 · Agent 005 · Link đối chiếu trong demo local

Đưa ID, đơn vị, tên bài và link HTTPS gốc vào phần hiển thị của thẻ mẫu từ chính phiên bản ghim. Cho người dùng tự mở link khi cần. Thu hồi ẩn cùng lúc thẻ và toàn bộ link. Diễn tập riêng để giữ hai thẻ sẵn cho người xem trên localhost. [Hướng dẫn kiểm](../../specs/agent/005-agent-knowledge-base/sample-integration.md).

## 22/12/2026 · Agent 005 · Đọc quyền mỗi lần hiển thị

Snapshot phát hành chỉ ghi một lần. Thu hồi là dữ liệu bổ sung áp dụng khi chiếu thẻ từ snapshot, kể cả replay lệnh. Khóa theo tổ chức đồng bộ ghi thu hồi với đầu phát hành và lượt đọc. Kiểm thử biên nhận trên PostgreSQL dùng schema riêng, tách bằng chứng kỹ thuật khỏi sổ quyền thật. [Quy trình](../../specs/agent/005-agent-knowledge-base/authorized-release.md).

## 22/12/2026 · Vee V2 · Lưu đúng ngữ cảnh sau thao tác

Câu Q11 dùng lần phát riêng, gắn đúng thao tác và ghi tín hiệu hoàn thành cho lời hướng dẫn. Sau khi sửa Q15, dẫn xuất từ Q11 cùng thao tác bị vô hiệu, còn nguồn truy cập từ Q07 được giữ. Chặn PARTIAL do preview chưa xác nhận thao tác có thể chia phần. Ca trình duyệt mô phỏng trạng thái kỹ thuật bằng bản phản hồi đã đọc để tránh fetch lại khi chuyển tab TLS trên Windows. Không gộp benchmark dữ liệu dựng với đánh giá trên tập độc lập.

## 22/12/2026 · Agent 005 · Giữ P1 khi rút thẻ mô phỏng

Ghim hash bộ TEST_R8 ở phiên mới. Thẻ là dữ liệu hiển thị, không lưu trong biên nhận hay tính lại luật theo nó. API chỉ chiếu phần nội dung Vetra biên soạn khi hồ sơ mẫu có quyền và cờ được bật. Namespace thu hồi mẫu theo tổ chức độc lập kho đã phát hành. Đọc danh sách hiện hành mỗi lần trả và kiểm lại khi trang đang hiển thị thẻ. Chạy tuần tự các bộ kiểm cùng PostgreSQL test. Hai lượt chạy bất đồng bộ có thể tranh cập nhật quyền schema public ở migration m01. [Kịch bản kiểm](../../specs/agent/005-agent-knowledge-base/sample-integration.md).

## 22/12/2026 · Mở preview Vee v2 trên m15

Dùng https://localhost:8443/ với chứng chỉ hiện tại và cấu hình Origin cùng hostname. `127.0.0.1` là địa chỉ bind, chứng chỉ local qua kiểm hostname `localhost`. Xác minh TLS, migration, quyền app và P1 trước khi chạy giao diện. Sau khi chốt bằng trình duyệt, đăng nhập lại để kiểm dữ liệu được lưu. Giữ bản ghi tài khoản và ảnh mẫu ngoài repo.

## 22/12/2026 · Frontend 007 · Tách giao thức khi thử Vee v2

Giao diện dùng quyết định giao thức trên kết quả hồ sơ đã xác thực. Cả hai đường tạo phiên khóa cùng hàng hồ sơ để tránh tạo hai giao thức khi hai tab cùng hoạt động. Khi phục hồi sau mất phản hồi, gửi lại đúng mã lệnh và khóa chống lặp. P1 đọc ở vùng kỹ thuật riêng để lỗi phiên không che kết quả đã có. Test Chromium dùng `CHROMIUM_PATH` nếu máy có Chromium khác bản mặc định của Playwright. Kiểm HTTPS từ Node dùng `VETRA_TEST_PYTHON` trỏ vào Python có phụ thuộc backend.

## 22/12/2026 · Tách tên nhánh và quyền tích hợp

Dùng `<type>/<scope>-<description>`. Đối chiếu SHA trước và sau khi chuyển 5 nhánh, giữ các tên GitHub cũ làm đường dẫn tương thích. Cây đang chạy training vẫn dùng nhánh hiện tại. So chỉ tiêu theo từng spec Vetra, đặc biệt giữ đúng split và ngưỡng đã khóa. Chỉ tích hợp phần Agent đã duyệt và quy ước vận hành trong lượt này.

## 21/12/2026 · Agent 001 · Quyền trước biên nhận và P1 đọc riêng

Đặt khóa ghi trên hàng hồ sơ để tuần tự hóa hai tab. Bản ghi phiên và biên nhận cùng transaction. Gửi lại nhận phiên bản từng chấp nhận nhưng nội dung lấy từ trạng thái hiện tại. Thử lỗi sau ghi để xác nhận rollback cả biên nhận. Đọc lại P1 theo request và giữ null khi thiếu, chỉ chấp nhận snapshot khớp bộ ghim. Tên tệp fixture OTP đúng là `03-voice.mp4`; ca thử dùng timeline minh họa chính thống. [Hợp đồng và giới hạn](../../specs/agent/001-agent-orchestration/contracts/session-api.md).

## 21/12/2026 · Chạy lõi Vee trên ca dựng

Bộ kiểm tài liệu thử một số lời dẫn, còn mã chọn SOURCE_CHECK khi nguồn mâu thuẫn theo spec 006. Hai ca INSTALL_SAME_NO và CONFLICT vẫn giữ luật, hành động và thẻ kỳ vọng. Bộ kiểm mã ghi rõ khác biệt lời dẫn. Giữ tách thử quyền mô phỏng và quyền hiển thị sản phẩm. Kiểm phiên bộ nhớ chưa bao phủ ghi đồng thời giữa tab hoặc đọc lại từ PostgreSQL. [Bằng chứng và phần còn mở](../../backend/app/vee/README.md).

## 21/12/2026 · Merge tài liệu bàn giao backend010
+
+Nhánh d162cdb chỉ có11 Markdown, mã ứng dụng bằng develop/2c64218. Chứng minh phạm vi bằng git diff và index bằng cây nguồn; kiểm links/placeholder/42 checksum/diff rồi merge. Không chạy lại297 ca hoặc build cho tài liệu, không ghi kết quả cũ thành mới. Không chạy migration lại khi chỉ merge báo cáo m14 đã áp dụng. Chỉ push develop, xác minh remote và detached nhả branch; giữ nguồn/main/cây người dùng. [Biên bản](../../reports/merge-backend-010-handoff-develop.md).
+
+## 21/12/2026 · Chốt backend trước mô hình và nâng m14 local

Khi người dùng nói chỉ làm backend, không đòi đầu vào mô hình như điều kiện để hoàn tất phần nền. Báo cáo T013 phải ghi đủ ca đã kiểm/ca chờ và quyết định phạm vi; hoàn thành báo cáo không đánh dấu T012 hoặc cấp phép suy luận thật. Để nguyên task tích hợp cho giai đoạn sau, không tạo gói duyệt giả hoặc sửa training/agent. Giữ riêng native/Range/promotion với các phần backend đã kiểm bằng mẫu.

Merge9592390 vào develop phải kiểm index bằng nguồn trước thêm biên bản;297/297 đạt729,82s, không cộng các lượt71/41 cũ. Chỉ push develop theo yêu cầu rồi detached; phần bàn giao mới ở feature riêng. Mã ứng dụng không thay trong nhánh bàn giao nên không chạy lại hồi quy lớn cho sửa tài liệu; post-migration kiểm schema/ACL/row hashes/API auth riêng.

Script rehearsal đầu tiên dừng vì ghi tệp schema SQL ở chế độ text làm đổi newline trên Windows, hash đọc lại không khớp. Chưa có DDL ở thời điểm đó. Archive bản text, xuất lại schema-only bằng bytes và kiểm SHA của đúng bytes trước rewrite namespace. Không thay hash để bỏ qua lỗi, không đổi dump đầy đủ. Sau sửa, pg_restore đọc toàn archive, rehearsal cả hai DB thành công rồi mới apply tuần tự.

Không chạy Alembic/rehearsal khi pytest còn DDL. Copy cấu trúc vào namespace UUID cùng DB, kiểm FK không trỏ sang public và0 hàng dữ liệu; không đưa live rows sang test. Xóa duy nhất namespace đã tạo và còn đúng owner. Backup đầy đủ giữ ngoài Git với ACL chỉ user Windows. Sau nâng so mọi cột cũ trên71 bảng, không backfill điểm hoặc xóa ca cũ.503 thiếu schema thành401 thiếu đăng nhập chỉ chứng minh schema gate đã qua và auth vẫn giữ; không gọi đó là đã sẵn sàng mô hình. [Bằng chứng](../../reports/backend-010-backend-handoff.md).

## 21/12/2026 · Merge010 US3 và phạm vi backend

Merge reviewed9592390 vào develop phải kiểm cây/index bằng nguồn rồi mới thêm biên bản;297/297 trên cây merge đạt729.82s. Không cộng71 ca review vào297, không nhận đã chạy lại browser. Người dùng chưa làm mô hình/agent: chốt báo cáo backend với phụ thuộc tương lai, không hỏi hoặc tự triển khai mô hình để lấp task. T013 yêu cầu báo đủ cả ca còn chặn; hoàn thành báo cáo không đồng nghĩa nghiệm thu suy luận thật.

Mã m14 đã duyệt nhưng public local còn m13 sẽ trảSCHEMA_UPGRADE_REQUIRED. Đồng bộ DB là bước backend riêng sau merge: backup custom/TOC/readback, rehearsal schema-only để không đưa dữ liệu cá nhân sang test, rồi nâng tuần tự và so các cột cũ. Không Alembic/rehearsal trong lúc pytest đang DDL. [Biên bản](../../reports/merge-backend-010-worker-develop.md).

## 21/12/2026 · Review010 US3: route, NONE và crash

Key React theo route không tự xóa item từ hook ở component cha. Khi requestId đổi, item cũ phải bị lọc ngay trong render; chỉ set undefined trong effect vẫn có một frame dùng sai hồ sơ. Đã tái hiện URL M3 nhưng modal/mã/quyền/nút xóa vẫn là B2 khi offline. Dùng storedItem.request_id===requestId cho item của hook giúp phần hiển thị, polling và lệnh cùng tuân theo phạm vi. Kiểm chuyển nhanh online và chuyển khi API dừng; lỗi phải không còn màn hình/thao tác cũ.

Hai kênh đã đo MISSING khác không có quan sát. NONE inference-test/research phải ghi monitoring_channels visual=false/audio=false, còn sync chưa đo giữ thiếu. Ca trước sửa thất bại vì{}, sau sửa đủ bốn mode. Không tự backfill các ca cũ từ P1; lọc thời điểm để đối chiếu riêng hai ca mới có độ phủ1/2 và0 thiếu quan sát.

Ngắt đúng API/worker riêng theo listener+cmdline lúc RUNNING, giữ schema và không reset deadline/generation. UI phải giữ mã, tự poll lại sau restart; DB phải đúng1 P1/snapshot/COMPLETED dù attempt/generation thành2. Dọn scratch và so snapshot cũ trước/sau. Bộ nhớ Job Object/MiB của attempt đã đo khác RSS toàn máy; crash có thể mất số đo attempt cũ. P95 gồm thời gian cố ý giữ/ngắt không dùng làm SLO/benchmark ML.

Kiểm metadata Alembic bằng migrate role riêng; app cố ý không SELECT alembic_version, không cấp thêm quyền để tiện helper. CUA AX gọi summary là button nhưng Playwright role button có thể không khớp HTML summary; xem lại state và dùng text đã thấy. Không lặp click theo index đã biến mất khi UI tự phục hồi. Chỉ dùng CUA cho browser, không dùng runner ngoài để nhận là đã review trong Codex. [Bằng chứng](../../reports/backend-010-worker-ui-review.md).

## 21/12/2026 · Worker010: deadline, bộ nhớ và phạm vi bằng chứng

Heartbeat có thể đi qua deadline giữa kiểm đồng hồ và truy vấn DB. LEASE_LOST sau đó không được làm job treo: TIMEOUT chỉ được chốt lỗi khi worker/generation/pin còn sở hữu dưới khóa, không công bố P1 hoặc ghi đè worker mới. Ca timeout và xóa/rút gói/crash kiểm tiến trình thật. Lỗi bước cuối snapshot phải rollback predictions/P1/state/outbox bằng savepoint, không chỉ bắt exception ngoài transaction.

Đỉnh bộ nhớ Job Object có thể tăng sau lần poll cuối. metrics phải đọc lại peak trước đóng handle/chốt snapshot; ca child hoàn tất không parent poll bắt lỗi dùng số cũ. JOB_COMMIT khác RSS PROCESS_HIGH_WATER; UI/008 phải nêu đúng loại và nguồn inference-test, không gọi là nguồn thực. Giữ event hash cũ khi thêm trường telemetry tùy chọn để redelivery RSS không thành xung đột.

Câu SELECT readiness thêm schema gate làm fault injector khớp chuỗi cũ không chạy; sửa matcher để bài mất DB vẫn thật sự gây lỗi và kiểm503/rollback. Không bỏ ca lỗi vì đổi câu SQL. Sau sửa cuối kiểm lại50/50, tách với lượt rộng296 trước đó, không cộng số trùng. Native adapter/decoder/PTS/crop/resample/GPU và clip tham chiếu chưa có: checksum/schema/math/worker dựng không xác nhận chúng hoặc mở upload.

Kiểm TLS/options trước seed schema thử. Chứng chỉ hiện có khớp localhost, không khớp127.0.0.1; dùng đúng SAN/loopback thay vì cài CA hoặc bỏ kiểm certificate. Startup lỗi đã tự dọn schema thử; archive metadata cũ và tạo thư mục generated UUID mới, không xóa/ghi đè tài sản cũ. Chỉ helper/schema riêng, public m13 không đổi.

CUA từng hoạt động ở lượt trước nhưng lượt US3 getBrowser vẫn unavailable/browsers rỗng; mở tab queued không chứng minh có quyền điều khiển. Không dùng Chrome cá nhân hoặc runner khác để nhận là đã review Codex. Ghi rõ UI mới BLOCKED và giữ preview sống. [Bằng chứng](../../reports/backend-010-us3.md).

**Merge010 US2 · 21/12/2026** · So local/origin nguồn262a14a và đícha7eb0d4 trước merge no-ff/no-commit; đối chiếu index bằng toàn cây nguồn, chỉ thêm ba tệp biên bản/bàn giao. Kiểm112/112 trên cây merge thay vì dùng lại kết quả nguồn, frontend16/16 và build/42 checksum qua. Merge xong mới tạo nhánh feature cho US3; không đưa triển khai tiếp vào commit merge. Không đổi main/cây E/preview hoặc nâng schema trong bước merge. [Biên bản](../../reports/merge-backend-010-signals-develop.md).

**Review010 US2 · 21/12/2026** · Quyền xem P1 đã lưu phải độc lập với mở phiên xác minh: không chỉ đặt nút tùy chọn trong nhánh đã có ctx. UNSUPPORTED_PIN khác xung đột phiên bản; thông báo rõ còn xem chi tiết được, giữ nguyên chặn backend. Đã tái hiện thiếu nút rồi kiểm lại trên gói numeric TEST_ONLY. Tab Codex có thể kết nối nhưng giữ trang lỗi data nội bộ: khởi động đúng dịch vụ, mở tab mới cùng browser khi reload/goto tab cũ bị chặn; không cố lặp hoặc mở Chrome cá nhân. Resume schema cũ thay reseed/DDL, dừng riêng API để kiểm lỗi đọc→retry, giữ P1 snapshot trước/sau. q0% là giá trị ghi nhận, NOT_RECORDED không thành0, thiếu calibration không dựng P1, metadata Fusion chưa lưu không suy ngược g. Giữ rõ ca render minh họa/numeric với suy luận thật. Prettier dùng CLI cache đã có và đúng single-quote/no-semi/print-width100; kiểm mặc định gây cảnh báo toàn tệp dù không lỗi mã. [Biên bản](../../reports/backend-010-signal-ui-review.md).

**010 US2 · 21/12/2026** · Không suy preprocessing/điểm kênh từ tên model hoặc P1 mẫu. Native adapter phải khớp cả hash trọng số, transform/quality/aggregation/class và device/dtype; mặc định không có adapter. Bind request/digest/duration/bundle/hash vào từng kết quả, cùng byte không cho đổi request. Evidence phải resolve ID thật theo R/digest/duration/hạn, không chỉ tin metadata gán lại. Áp T một lần sau Fusion; B1/B2 null, NONE ABSTAIN, lỗi thiết bị/OOM không thành thiếu tín hiệu. Giới hạn iterator/kênh/cửa sổ/tham chiếu trước materialize; schema wire kiểm lại để chặn NaN kể cả sau model_copy. Đừng dùng xai_json chứa Fusion hoặc tính lại g từ P1: khi chưa có bản ghi thì NOT_RECORDED. Kiểm API/formatter là bằng chứng khác UI; browser unavailable nên không nhận đã review trực quan.112 backend/contracts và25 request fixture qua không phải nghiệm thu model/transform thật. Dùng apply_patch theo đúng dòng task hiện hành có cả tham chiếu hợp đồng005; lỗi context phải đọc lại, không ghi đè. Không Alembic song song pytest; seed preview chỉ schema thử sau test hoàn tất, không thay public hoặc cài CA/model.

**Merge010 · 21/12/2026** · Kiểm source local/origin bb1d84b và đích574729c, merge no-ff/no-commit trong worktree riêng. Đối chiếu index với toàn cây nguồn trước thêm docs để chứng minh không có sửa mã ngoài review. Chạy lại65 ca liên quan trên cây merge thay vì chỉ dẫn kết quả nguồn; 65/65 trong77,37s, frontend16/16 và build/42 checksum qua. Sau biên bản chỉ cho phép ba tệp docs lệch nguồn. Push riêng develop/kiểm SHA rồi detached nhả branch; main và nguồn giữ nguyên. Không chạy thêm migration hoặc làm gián đoạn preview đang dùng cùng mã. Giữ phần UI/gói thật BLOCKED riêng khỏi thành công merge.

**Review010 · Kho không đồng nghĩa đăng ký · 21/12/2026** · check_resources trước query pointer làm exception kho trả MISSING giả; hai ca tái hiện FAIL rồi PASS khi tách quan sát metadata và I/O. Kho lỗi giữ REGISTERED, không probe sâu/không VERIFIED; runtime/private luôn false. Operator cần lý do theo allowlist, kiểm cả __proto__/toString/đường dẫn lạ và loại trùng, không echo raw code. Kiểm thu hồi quyền trên cùng cookie, không chỉ đăng nhập mới; restore thử bằng grant mới, không hồi sinh grant đã rút. Fault chỉ trong kho TEST_ONLY đã kiểm absolute path trong workspace, khôi phục trong finally, catalog thay nguyên tử. Resume schema cũ thay reseed/migrate; trước stop phải đối chiếu listener PID/cmdline đúng helper. CUA unavailable tồn tại độc lập với tab đang mở; ghi BLOCKED_UI dù65 test và28 request HTTPS đạt, không mở Chrome cá nhân hoặc suy đã thao tác giao diện.

**010 US1 · 21/12/2026** · Pydantic strict JSON vẫn coi Literal[True]=1 hoặc Literal[1]=true; kiểm kiểu trước chuẩn hóa/hash, có ca từ chối. Kiểm hash rồi so sidecar, thêm semantic mismatch dù hash khớp. FK ghép/trigger giữ pin/hash/nguồn; test A được claim khi pointer B, revoke chặn heartbeat/commit và queue không claim chéo. Worker không có SELECT model_pointers: resolve bản ghim phải query bundle_id. Tách catalog/report khỏi bundle/workspace, cấm junction/reparse/thoát kho; giới hạn32 ca hỏng/poll, hash ngoài khóa hồ sơ. Metadata VERIFIED không phải runtime-ready; RAM/VRAM mới là cấu hình, chờ enforcement T010. Fixture DB06/inventory contract cũ cần cập nhật đúng phạm vi, không sửa baseline ENG03. Pytest đã import module trước sửa có thể chạy code cũ: ghi riêng từng lượt và chạy lại ca lỗi ở tiến trình mới. CUA phiên này unavailable dù phiên trước nối được; thử inventory/getBrowser/create/getTab và open panel queued, chỉ công nhận kiểm HTTP, không nói đã review UI hoặc mở Chrome cá nhân. Sao lưu/kiểm TOC cả hai DB trước m13, không Alembic đồng thời pytest. Tệp bàn giao CRLF cần tìm dòng trống bằng regex thay vì chỉ LF; kiểm bytes hiện hành rồi chèn, giữ mọi nội dung người dùng trước đó.

**001 · Xác nhận UI sau khi nối lại browser** · Lỗi browser unavailable đã hết sau restart; tab cũ giữ trang lỗi/data URL và import/HMR cũ, tạo tab mới cùng browser sau bật dịch vụ để review, không chọn lại browser hoặc sửa policy. Giữ202 sau commit rồi ngắt đúng API fixture mới tái hiện được tình huống server đã nhận nhưng UI chưa biết. Không diễn đạt là chắc chắn thất bại/hủy: chỉ tại POST bọc thành chưa rõ tiếp nhận, giữ key và backoff, nút Đóng thông báo không giả vờ hủy. Mã STORAGE/response5xx có thể không xác nhận được commit dù có code; chỉ giữ các gate đã biết trước tiếp nhận. UI đã kiểm hai lần retry đúng mã, đóng/mở lại,0 hồ sơ thừa,1 P1, polling tự phục hồi;Cần phân biệt bằng chứng từ DOM, phản hồi HTTP và dữ liệu DB. [Báo cáo](../../reports/backend-001-codex-live-review.md).


**Merge001 · Preview dừng khác lỗi mã** · Xác minh listener5192/8464 trước quy lỗi UI; khôi phục trên đúng schema thử cũ, không tự migrate public hoặc khởi tạo lại dữ liệu. App role không đọc alembic_version là đúng phân quyền; kiểm version bằng migrate role riêng, không cấp thêm quyền app. Merge no-ff sạch phải đối chiếu mã với nguồn và kiểm contracts/lifecycle trên cây merge;26/26,API frontend4/4/build/42 checksum đạt. HTTP mất body202 rồi retry cùng key giữ mã không thay chứng cứ UI: getTab iab vẫn browser unavailable sau restart, giữ BLOCKED và không mở Chrome cá nhân. [Biên bản](../../reports/merge-backend-001-develop.md).


**001 · Refresh nền và modal gửi mẫu** · Không dùng focus/pageshow/timer để abort cùng runner với command đang gửi, hoặc xóa lỗi trong hộp retry. Chặn đồng bộ nền khi command còn chạy hoặc hộp gửi còn mở; giải phóng controller đúng epoch, vẫn xử lý BroadcastChannel thu hồi phiên. Dialog cancel/Escape phải cùng quy tắc busy như nút hủy để không làm người dùng tưởng request đã hủy. Lỗi xác định từ mã cần phân biệt với thao tác UI đã kiểm; browser unavailable sau cả lần người dùng mở tab vẫn là BLOCKED, không đổi sang Chrome cá nhân. HTTP mất body202 có thể kiểm bằng đóng response rồi retry cùng key và đối chiếu Location, nhưng không chứng minh focus/Escape/countdown UI đạt. [Báo cáo](../../reports/backend-001-retry-review.md).


**001 · Ready và phép đo phải phân biệt mẫu/thật** · Thư mục probe ghi/đọc/xóa được không đồng nghĩa kho media thật đã có ACL/tenant/quyền theo hồ sơ. Chạy MP4/MOV/WebM tổng hợp qua công cụ thật; chỉ cache thành công theo binary, khóa tránh probe đồng thời. Intent đã tiếp nhận phải được đọc trước gate/capacity để retry không nhân đôi khi môi trường hỏng. Queue dùng advisory lock DB, cấu hình thống nhất giữa API.1/2/4 worker ở đây là luồng trong một process; heartbeat cần ID riêng, toàn bộ HTTP/rejection/worker phải mang cùng metadata008. ContextVar chỉ bọc POST sẽ bỏ sót rejection/finalize nên bọc request. Không suy P95 từ pytest: cùng corpus/gói/lịch gửi, budget khai báo trước, n/missing/error rõ; fixture không nghiệm thu inference thật010.

**001 · Lỗi trong modal và polling** · Lỗi429/503 đặt sau modal bị che; đưa thông báo và countdown Retry-After vào hộp hạn lưu, giữ key cho lần thử lại. Đừng bỏ job đã nhận khi poll lỗi mạng/503: giữ mã, backoff, không POST lại, vẫn dừng ở401/403/404/trạng thái cuối. Proxy có thể trả503 không JSON, cần giữ ApiError.status/header để UI retry;200 không JSON cũng không phải nhận thành công. CUA có thể mất browser dù phiên trước có tab: xác minh inventory, ghi UI BLOCKED, không chuyển sang Chrome cá nhân hoặc tuyên bố HTTP là review UI. [Bằng chứng](../../reports/backend-001-readiness-load.md).


**Merge 006 · Đối chiếu cây đã review** · Fetch cả nguồn/đích/main và kiểm develop là tổ tiên. Merge trong worktree riêng, đối chiếu toàn cây với nguồn trước khi thêm hồ sơ bàn giao để chứng minh không có chỉnh mã ngoài bản đã kiểm. Kiểm hợp đồng/build/checksum đủ cho merge không xung đột, không dùng đó thay cho bằng chứng chức năng CUA đã lưu. Pytest cache ghi lỗi quyền filesystem không đồng nghĩa test thất bại (8/8 qua); không sửa quyền hệ thống hoặc xóa cache để che cảnh báo. Chỉ push develop theo yêu cầu, kiểm SHA remote và main không đổi, nhả nhánh bằng detached HEAD. [Biên bản](../../reports/merge-backend-006-develop.md).

**Review 006 · Phân biệt lỗi của chi tiết và danh sách** · Promise.all không được để404 của ca đang mở loại kết quả danh sách đã kiểm quyền độc lập. Chỉ hạ404 ở nhánh detail, không nuốt401/403/503 hoặc lỗi list. Lưu ý định lọc ngay lúc gửi để retry không dùng query cũ; lỗi tải không đồng nghĩa kết quả rỗng. Quota phải theo cả số tập và lượng thành viên:32 tập nhỏ/tổng120.000 thành viên giữ trần lưu cũ12×10.000; cùng advisory lock chống vượt ngân sách, tính hạn cần giải phóng đủ. Đã tái hiện thật trong Codex bằng fixture schema riêng và tải hai JSON, sau sửa kiểm lại từng tình huống; không thay Chrome hay public data. UI update định kỳ có thể xử lý hết hạn trước lúc bấm Trang sau: quan sát lại thay vì click mù. Kiểm role bị rút cho thấy modal/hàng xóa đúng; chỉ cấp grant mới cho fixture sau khi đã kiểm. [Báo cáo](../../reports/backend-006-local-review.md).

**006 · Snapshot và hợp đồng xuất** · Chốt tập ID bằng một INSERT SELECT có giới hạn, không chỉ so created_at vì ca mới có thể trùng giờ/backdate. Snapshot chỉ giữ mã/chủ/thứ tự; mỗi trang vẫn lọc quyền, xóa/hạn và chủ gốc. Cursor đọc lại trang tránh tạo snapshot mỗi focus; cursor dùng primitive sẵn có để không trả ID nội bộ dạng JSON base64 đọc được. Giữ bounded TTL/cap/khóa theo operator và dùng lại org_history. SELECT FOR SHARE trên metadata yêu cầu quyền UPDATE của PostgreSQL: bỏ khóa không cần thiết, không nới quyền snapshot. Test phải kiểm FK cascade, UNIQUE/hạn, tạo tập cạnh tranh và vai trò kép thực sự được đọc hội thoại.

**006 · JSON đúng chưa đủ chứng minh OpenAPI đúng** · Model Summary trùng schema lịch sử ENG03 làm tham chiếu bản xuất sai dù HTTP trả đúng chín trường. Dùng CaseExportSummary riêng, giữ schema baseline và kiểm JSON thực bằng validator của route. Lượt rộng184/1/2, sửa rồi kiểm lại24/24 với cả hai bài tách cổng; không cộng các lượt trùng thành số ca mới. Chỉ đánh dấu task sau bằng chứng cuối. Không build khi đang format tệp: Vite có thể đọc nội dung giữa lần ghi; chạy tuần tự. Node test cấu hình cần VETRA_TEST_PYTHON trỏ venv, CHROMIUM_PATH trỏ bản1255 có sẵn; không tải browser/dependency. Backup ngoài Git trước nâng m12, kiểm danh mục dump và xác minh hai DB72 bảng/READY; không gọi đó là restore drill. [Báo cáo](../../reports/backend-006-pagination.md).

**Merge 009 · Kiểm tương tác giữa hai UI** · Merge sạch phần lớn tệp không đảm bảo bố cục đúng: hàng hạn lưu thêm vào grid Vee ba hàng đẩy nút chốt khỏi viewport nhỏ. Giữ thông báo trước gửi, đưa chi tiết hạn vào Tùy chọn hồ sơ và kiểm bounding box ở năm viewport. Tự mở phiên ở effect con một lần có thể mất phản hồi do StrictMode; object profile/initial mới cũng làm mất kết quả lệnh đang chạy. Gom khởi tạo với lifecycle bộ đọc, phụ thuộc ID/CSRF ổn định, dùng idempotency sẵn có và không xóa data khi focus giữa lệnh. Kiểm bằng cách giữ finalize, ép refresh profile rồi tiếp tục. Tìm hết marker trước build vì một tệp có thể có nhiều vùng xung đột; Prettier end-of-line auto phù hợp checkout CRLF. pg_ctl start đúng data directory phục hồi crash khác với restore backup; không init lại dữ liệu khi cổng DB tắt. [Bằng chứng](../../reports/merge-backend-009-develop.md).

**Kiểm bản sau khi hợp nhất vào develop** · Fast-forward trong worktree riêng để giữ thư mục làm việc đang dùng. Chạy bản HTTPS từ chính cây mã đã hợp nhất. Giữ kiểm luồng ghi trên schema PostgreSQL thử nghiệm và kiểm bản đang mở bằng các thao tác chỉ đọc. Đối chiếu ảnh bước 2–4 mới tạo với kích thước viewport, thay vì dùng lại ảnh từ nhánh review.

**Vee · Thao tác chính trong khung nhìn** · Sau khi mở tùy chọn bằng chứng, `flex: 1` ở vỏ User đẩy nút **Xem kết quả** khỏi màn hình 1280 × 720. Giữ kích thước khung theo viewport và cho phần nội dung phụ cuộn trong vùng riêng. Dùng Playwright đo tọa độ câu hỏi, video và nút ở từng kích thước, vì kiểm từ khóa có thể vẫn qua khi thành phần nằm dưới màn hình. Ca OTP có thể vào thẳng bước xác nhận. Kịch bản mở hồ sơ cần chờ cả bước hỏi và bước xác nhận.

**Tách User và STAFF** · Điều hướng nội bộ đặt ở cổng nhân sự, quyền STAFF/TOTP giữ ở backend. Dùng liên kết cũ để chuyển tới cổng mới. Bài kiểm thử xác nhận khách và User không có link nội bộ, Escape khôi phục focus, hồ sơ mới nhận đúng MANUAL_ONLY khi tắt hỏi. Chạy build xong rồi mới kiểm Chromium trên bản dist.

**Review 009 · Phải kiểm nhiều biên nhận và runtime thật** · Kiểm một lần xóa/reload chưa phát hiện UI chỉ giữ biên nhận mới nhất. Đã tái hiện 2 biên nhận server/1 mục xem được, thêm danh sách cursor và kiểm 23 mục cùng ID ngoài trang đầu; phân biệt chưa chọn với đã đóng để refresh không bật lại hoặc đổi lựa chọn. Browser fetch dùng Windows trust khác Node request; helper live dùng fetch của browser, sanitize lỗi và kiểm logout204/me401, phiên thử lỗi đã thu hồi. Runtime Windows dev dùng Proactor gây callback reset khi Chromium đóng TLS, trong khi fixture Selector sạch: CLI và fixture nay dùng cùng runner, kiểm cả log và VERIFIED. Không coi test fixture đạt là runtime luôn đúng. Công cụ Codex tab không khả dụng không có nghĩa nên dùng Chrome cá nhân; giữ preview trong Codex, dùng E2E headless tách context theo yêu cầu. [Bằng chứng](../../reports/backend-009-local-review.md).

**009 · Retention, hợp đồng và kiểm thử DDL** · Kiểm fingerprint policy cả trước multipart và trong giao dịch nhận hồ sơ; nếu policy đổi giữa upload phải 409/rollback, retry hồ sơ đã nhận giữ policy/hạn cũ. Receipt theo MAC chủ vẫn đọc được sau xóa, phải tách VERIFIED trực tuyến khỏi hạn backup, đối soát lại orphan ghi muộn. Backfill dùng chỉ mục pending/lô nhỏ/SKIP LOCKED; thiếu chủ thì dừng. Restore phải có sổ mới hơn backup, đúng instance/chữ ký và giữ gate/lease đóng đến đối soát; bài thử ghi sổ thành tệp ngoài dump. Schema UUID riêng vẫn không đủ để chạy Alembic đồng thời: m01 có REVOKE trên public và PostgreSQL báo tuple concurrently updated. Đã kiểm lại test_admission + full restore 2/2 qua; không sửa migration cũ hoặc che lỗi bằng retry toàn bộ. TOTP browser helper đợi biên chu kỳ, không nới server. API/web contracts tách rõ, monitoring 406 phải khai báo. Start-Process preview bị auto-review chặn (blocked by policy); không đổi CA, kill dịch vụ cũ hoặc coi URL cũ là mã mới. [Bằng chứng](../../reports/backend-009-completion.md).

**19/12/2026 · Vite/API riêng và chứng chỉ có sẵn** · Browser Windows/Python và APIRequestContext Playwright/Node có thể dùng trust store khác nhau. Không bỏ kiểm tra TLS để sửa test: dùng fetch trong browser và chứng chỉ tin cậy riêng cho proxy/request Node, vẫn kiểm hostname. Một phiên test lỗi đã thu hồi; tiếp theo dùng finally cleanup và không in ngoại lệ chứa cookie/password. Giữ Origin để CSRF hoạt động; inject dấu hiệu HostedApp chỉ trong mode local-backend. Đồng bộ thứ tự `.env` với Vite, tách cache theo cổng khi chạy song song; DB test tuần tự trên schema tạm. [Bằng chứng](../../reports/dev-vite-https.md).

**Ghép Vee với backend và RAG** · Khi xử lý xung đột, giữ kiểm tra quyền nguồn câu hỏi, telemetry và bước xóa dữ liệu khi đọc phiên lỗi. Một ca schema bắt được trường Vee lọt vào ngữ cảnh chuẩn hóa nội bộ. Đưa trường trình bày ra riêng cho `/web` và chạy lại toàn bộ 141 bài kiểm thử. Kiểm bổ sung việc ghim R1 sau khi phát hành R2 và khi thẻ bị thu hồi.

**Đóng gói nhánh phụ thuộc** · Tạo bốn commit theo thứ tự trên worktree riêng từ develop. Chỉ chuyển các tệp dự án trong phạm vi đã rà và giữ chỉ mục đặc tả Agent. Hai lượt kiểm PostgreSQL song song vướng ở bước chuẩn bị schema. Chạy tuần tự cho kết quả 135 ca backend và sáu luồng HTTPS đều đạt.

## 19/12/2026 · Checkout và nhả nhánh sau push

Phân biệt giao với commit tính năng và giao với toàn bộ chênh lệch hai nhánh. Cây E ở nền 165d326 nên 12 tệp trùng phần specs trở thành 417 đường dẫn có thể chặn checkout. Sao lưu tệp, index/worktree binary diff và SHA-256 ra ngoài Git trước thao tác. Dùng worktree riêng để review. Sau push xác minh remote, chuyển detached HEAD tại commit bàn giao. Không tự stash cây đang được dùng.

## 19/12/2026 · Rà chéo Agent 001–007 trên feature/002-agent-specs

Khi bàn giao nhánh, kiểm tra worktree đang giữ nhánh và trạng thái thư mục đích. Lần này đã đối chiếu SHA-256 của cả 82 tệp trước và sau khi tách HEAD. Chỉ phần đã commit mới đi theo nhánh khi checkout ở nơi khác. Cây E có thay đổi trùng đường dẫn nên giữ nguyên toàn bộ.

Đối chiếu trực tiếp policy-4.4, A07 và ENG03 trước khi đặt nhãn. Không dùng SYNC đơn độc làm sự kiện policy. DUBBED có thể giúp giải thích dù hành động vẫn INSUFFICIENT. Giữ riêng bộ cũ còn câu thứ hai và bộ đề xuất đóng câu khi PAUSE. Alias thủ công K05 chỉ gợi ý, tách kiểm từ điển trích có phiên bản. Schema ban đầu loại nhầm A11Y01, đã sửa mẫu ID và kiểm lại từng tham chiếu. Bổ sung nhánh Q07, Q08, xung đột và phản ví dụ để đi đủ 14 luật, 8 ý hỏi và 6 thẻ ứng viên. [Kiểm tệp và đối chiếu](../../specs/agent/review.md) chỉ xác nhận nhất quán nội bộ. Giữ DEV_ONLY riêng, không dùng 48 ca này để tuyên bố hiệu quả hoặc hết thiên lệch.

## 19/12/2026 · Tiền tố nhánh và tích hợp Vee

Giữ tên nhánh 001-vee-integration theo chỉ định, chỉ áp dụng feature/ và fix/ cho nhánh mới. Script kiểm cả mẫu tên và git check-ref-format, không ghi đè nhánh có sẵn, giữ hậu tố khi trùng và cho chọn --base. Năm kiểm thử dùng repository tạm kiểm hai tiền tố, phiên bản, nhánh gốc, tên trùng, tên sai và bảo toàn main. Ruff yêu cầu subprocess.run khai báo rõ check=False khi đọc returncode. Push nhánh trước, merge vào develop rồi đối chiếu tổ tiên và remote; giữ working tree gốc đang có thay đổi.

## 19/12/2026 · Ghép Vee bằng phiên và ID do backend cấp

Tách HostedApp khỏi DemoApp để bản HTTPS không khởi tạo kho tài khoản mô phỏng. Dùng chung client, workspace và phần điều phối version/idempotency đã kiểm. Trình bày Vee lấy nguyên câu hỏi Session cùng question_id trong Context, giữ ngân hàng câu hỏi đã ghim.

Ảnh kiểm thử phát hiện thanh điều hướng lệch vì class bar nằm sai tầng và tiêu đề mobile chồng vùng thao tác. Dùng lại cấu trúc khung gốc, đưa chi tiết video vào vùng cuộn riêng và giữ nút kết quả ngoài vùng hội thoại. Checkbox quyền đợi xác nhận từ API, nên bài thử cần click rồi đợi version thay đổi. Đăng xuất phải đợi phiên kết thúc trước khi điều hướng lại. Các trạng thái danh sách cần đợi tải xong trước khi kết luận rỗng. [Báo cáo](../../reports/vee-integration.md).

## 18/12/2026 · Frontend mới và màn hình API đang tách

Build và kiểm thử từng giao diện có thể đạt dù điều hướng dùng hai nguồn phiên khác nhau. Rà soát production build trên HTTPS cho thấy AccountPage và Review ở luồng mẫu không ghi vào backend, trong khi ServerCases gọi API riêng. Phải theo dõi request khi chuyển từ màn hình mới sang bước chốt, kiểm auth/me và đọc lại hồ sơ sau tải trang. Đối chiếu ý nghĩa question_id trước khi ghép câu trả lời vì callback và FIRST là hai dữ kiện khác nhau. [Báo cáo và ảnh thử](../../reports/frontend-backend-audit.md).

## 18/12/2026 · Đẩy nhánh và tích hợp develop

22 nhánh ban đầu cùng tại 165d326, trong khi mã mới nằm ở thư mục làm việc chung. Push nhánh đơn thuần sẽ chưa lưu phần này. Đã dùng index tạm để lưu snapshot trên develop, tạo worktree riêng và giữ nguyên index cùng tệp của thư mục gốc. Kiểm merge-base cho tất cả nhánh để xác nhận đã được bao gồm.

CI phát hiện bốn script nghiên cứu khác bản ENG03 gốc. Lấy đúng byte từ 165d326, giữ trong docs/baseline/eng03-v4.4, sửa đường dẫn manifest và giữ nguyên SHA-256. Không thay checksum để chấp nhận mã đã đổi. Cần thuộc tính -text cho các tệp gốc để checkout trên Windows giữ nguyên xuống dòng. scripts/reference.py --assemble và GitHub Actions đều qua.

Kiểm thử phải dùng đúng môi trường. Backend dùng backend/.venv của thư mục gốc và cụm PostgreSQL Vetra đang chạy. Unit test CPU cần các thư viện trong artifacts/m1-vision-deps, artifacts/m1a-cv4, artifacts/m1a-deps trên PYTHONPATH và nguồn Xception ghim cho ca tương ứng. Chỉ các dữ liệu dựng tạm được dùng trong lần kiểm. [Báo cáo](../../reports/git-develop-integration.md).

## 18/12/2026 · M1A T010 · FFT, DCT, Haar trên Kaggle

Ba job riêng tư v1, ba phần `vetra-cache-2fps-0/1/2` v1, Tesla T4, PyTorch 2.11.0+cu130, seed 44. [Bảng đo, chi phí và khoảng 95%](../../reports/m1-frequency-44.md) · [Từng epoch](../../reports/m1-frequency-44-epochs.csv) · [Lệnh kiểm](../../training/AP-RUNS.md).

| Phiên COMPLETE | Tốt nhất / dừng | AP | Recall / FPR | TP / FP | s/epoch trung vị | Đỉnh MiB | Giờ GPU |
|---|---:|---:|---:|---:|---:|---:|---:|
| vetra-ap-fft44 | 52 / 62 | 61,85% | 7,63% / 1,98% | 101 / 52 | 49,3 | 10.704,6 | 0,980 |
| vetra-ap-dct44 | 49 / 59 | 62,75% | 9,44% / 1,95% | 125 / 51 | 63,4 | 591,4 | 1,156 |
| vetra-ap-haar44 | 85 / 95 | 59,80% | 7,78% / 1,95% | 103 / 51 | 46,4 | 11.160,4 | 1,360 |

- Luồng log bị ngắt trong khi Kaggle tiếp tục chạy. Kiểm `kernels status` và `kernels list --mine` trước khi gửi Haar để tránh trùng phiên. Nối lại `kernels logs -f` khi log cũ đứng ở epoch 29. Lấy kết quả v1 sau COMPLETE, dùng lịch trong `report.json` để kiểm lại toàn bộ quyết định.
- DCT giữ cache validation trong RAM máy do đầu ra 64 kênh. So cả thời gian và độ trễ vì đỉnh VRAM riêng lẻ dễ gây hiểu nhầm. Đã đối chiếu ba phép biến đổi với NumPy, SciPy và công thức Haar. Năm checkpoint qua kiểm probe CPU, đủ 3.946 clip mỗi phiên. Tách bảng tổng hợp khỏi logit, trọng số và chỉ mục riêng.

## 18/12/2026 · backend/006 · Đếm hồ sơ và kiểm quyền xuất

- Nối trực tiếp hồ sơ với nhiều lần chốt và nhiều lỗi làm sai số lượt mở. Tính số lần chốt theo request_id trước khi cộng, dùng EXISTS cho timeout. Bài thử một ca có hai lần chốt và một ca có hai lỗi kiểm hai tình huống này độc lập.
- Mã giả danh rút gọn có thể trùng. Chỉ dùng khi hiển thị và lọc. GET chi tiết và xuất phải có case_ref đầy đủ, tổ chức và vai trò do phiên xác định. Dùng trường cho phép trong truy vấn và schema trả về. Chạy [kiểm thử API](../../backend/tests/test_case_investigation.py) trước và sau khi rút quyền.
- TypeScript báo TS2488 và TS2769 khi lặp FormData với cấu hình DOM của dự án. Đã chuyển sang forEach cho bộ lọc, get cho từng trường đăng nhập. Build và [Chromium HTTPS](../../frontend/tests/operator.mjs) qua. Tài khoản, mật khẩu và mã TOTP thử chỉ dùng ở schema tạm, không tạo tài khoản mặc định trên cụm phát triển.

## 18/12/2026 · M1 seed 44 và training/003 FR-08

[So sánh và đường học](../../reports/m1-comparison.md) ghi các job Kaggle riêng tư v1 trên ba cache 2 FPS v1. `vetra-m1a-screen02`, `vetra-m1-efficientnet-pilot01`, `vetra-m1-recipes01` và `vetra-m1a-srm44` COMPLETE theo lịch cũ. Kaggle từ chối phiên thứ ba khi đủ hai GPU, đã đợi phiên cũ hoàn tất rồi mới gửi lại. Kiểm trên Windows thấy hash head khác Linux do phép nhân và cộng làm tròn khác nhau. Đã tái tạo cả hai cách tính từ cùng seed, yêu cầu hash A và B trên cùng máy trùng tuyệt đối. M1B T003 đã chấm lại imagenet01 trên đúng 3.946 mã. Điểm từng clip và trọng số giữ ngoài Git.

Giao thức `vetra.ap-stop.1` chạy mới E01 và E04, không dùng các lượt 1–5 epoch để chọn. [Lịch LR, loss, AP và giây từng epoch](../../reports/m1-ap-44.csv) cho thấy cần tách bộ đếm chững khỏi lưu checkpoint. `python -m unittest discover -s training -p "test_*.py" -v` qua 23 ca, gồm khôi phục CPU và từ chối trạng thái hỏng. `python training/review_ap.py artifacts/ap-runs/rgb44-v1/ap artifacts/ap-runs/srm44-v1/ap --out artifacts/ap-runs/verified-m1-44.json` tái tính kết quả và kiểm probe. E04 có thêm 18 TP, chênh lệch Recall chưa rõ qua bootstrap. Hai phiên dùng khoảng 2,01 giờ GPU cộng dồn. Chưa đủ seed để chọn cấu hình. Các nhánh đổi từ phiên khác, không stage hay commit.

## 18/12/2026 · backend/005 · Mốc theo phiên bản và vòng đời tệp

- Backend từng ghi 0–1 giây trong khi trình phát tự chọn 0–6 hoặc 6–12. Dùng chung [manifest phiên bản 2](../../backend/app/analysis/fixtures.json) theo hash. Giữ đầu vào hash gói mô hình của 001, không sửa bản cũ. Quan sát OTP đã có từ v1 vẫn cảnh báo, thiếu liên kết v2 thì không tua hay báo đoạn.
- Lần chạy Chromium đầu dừng khi chọn tệp sau khi đổi ca. Danh sách có thể cập nhật trước chi tiết. Đóng trình phát cũ ngay khi chọn yêu cầu khác, kiểm lại quyền và ID đoạn sau khi băm, hủy URL blob khi đổi quyền hoặc rời trang. Đợi tiêu đề đúng mẫu trong bài thử. [Sáu mẫu đã qua HTTPS](../../frontend/tests/server.mjs).
- Khi chạy hai tiến trình pytest cùng nâng cấp schema, PostgreSQL báo `tuple concurrently updated` trong m01. Các schema thử riêng vẫn dùng chung quyền trên public. Chạy một lệnh pytest cho cả backend và hợp đồng với VETRA_BROWSER_TEST=1. Bộ kiểm thử frontend độc lập dùng Vite và không tạo schema PostgreSQL.

## 18/12/2026 · backend/002 T007 · Kiểm ngoại lệ OTP

Ca 03 từng trả PAUSE nhưng vẫn cấp câu PRESS. GET hồ sơ trước start chưa có events. Chỉ kiểm action sẽ bỏ sót cả hai lỗi. Đã tách đọc tín hiệu từ đoạn mẫu khỏi mở phiên, kiểm AUTH trực tiếp trước khi cấp câu đầu và câu kế tiếp. Xác nhận trên PostgreSQL cả số dòng asked_questions và phản hồi Session, context. Khi quan sát đến muộn, giữ bộ đếm đã dùng và đóng câu chờ. Kiểm luôn trường hợp tự khai, phủ định, trích dẫn, chưa chắc và PAY kèm PRESS để tránh tắt câu hỏi quá rộng.

[Chromium](../../frontend/tests/server.mjs) kiểm cảnh báo trước start, tải lại và mở sửa. Khi thử ba trường hợp không trực tiếp, giữ nguyên video và chỉ thay polarity của phản hồi xem trước trong trình duyệt. Gỡ thay thế trước khi chạy phiên thật trên bộ mẫu. [Kiểm thử backend](../../backend/tests/test_verification_history.py) dùng câu mẫu thay thế từ đầu để đối chiếu phân loại và cấp câu.

## 18/12/2026 · Agent 001 · Kiểm nghĩa mã và nguồn trước khi chọn câu

[Đối chiếu ENG03 với bản dựng](../../specs/agent/001-agent-orchestration/research.md) cho thấy FIRST ở bản cũ diễn đạt giao dịch lần đầu, còn K05 cần yêu cầu trả trước. Giữ cách đọc theo phiên bản, thử phản ví dụ “người nhận mới” và cặp R1/R2 riêng. Ca 10 hiện có lời dựng, không mặc định có phép đo SYNC. Cờ include_explanation của giao diện hiện dùng để lấy mẫu, không chứng minh quyền gửi nội dung cho bên ngoài.

Đã đọc mã và kiểm cấu trúc tài liệu, chưa kiểm hành vi Agent. Khi nhánh chuyển giữa lúc soạn, đã kiểm lại HEAD và dùng đúng nhánh đã tạo, không tạo nhánh trùng. Với Spec Kit, truyền rõ thư mục mốc vì con trỏ cục bộ dùng chung có thể đổi.

## 18/12/2026 · Backend/002 và đổi chủ giữa hai tab

- Khi gửi lại một lệnh sau mở sửa, đọc thẳng phiên hiện tại có thể trả nhầm revision hoặc tính lại đóng góp. So MAC của ý định trước khi tra dữ kiện có thể đã bị rút. Dùng version_after, result_revision và khoảng hiệu lực để trả lại đúng phiên. Kiểm [A07, A18, CT06 và CT07](../../backend/tests/test_verification_history.py).
- Rút dữ kiện cha khi đề xuất con đang chờ phải đóng cả đề xuất và câu mất điều kiện. Lưu mã lượt kết thúc để phân biệt với một đề xuất vẫn còn ở phiên bản trước. Không phát lại câu khi tải trang.
- Trên Windows, đôi khi máy chủ HTTPS thử mất thời gian đóng kết nối Chromium dù không còn tác vụ. Dùng SelectorEventLoop riêng cho luồng thử và đóng context trình duyệt. Kiểm thử hai tab từng chờ nút Làm mới sau khi phiên đã hết. Thay bằng tín hiệu thay đổi đăng nhập qua BroadcastChannel, không truyền danh tính hoặc token. Tab nhận tín hiệu xóa dữ liệu cũ và kiểm lại cookie. [Kiểm thử](../../frontend/tests/server.mjs) yêu cầu tab thứ hai về đăng nhập rồi chuyển sang chủ mới tự động.
- Kiểm tra nhánh trước khi bàn giao. Nhiều phiên chung thư mục có thể chuyển HEAD cùng commit và vẫn nhìn thấy mọi tệp chưa commit. Không gộp toàn bộ thay đổi của thư mục vào nhánh tính năng.

## 18/12/2026 · Backend/001 và quyền trên HTTPS

Khi gắn giao diện sau các router, FastAPI tạo lại schema làm mất requestBody của multipart dù kiểm thử app riêng đã qua. Cố định bản schema sau khi ghép sáu thao tác và kiểm lại /openapi.json từ HTTPS. Dùng browser.newContext để kiểm hai tab chung cookie, đóng context trước trình duyệt và giới hạn thời gian chờ tắt máy chủ thử trên Windows. [45 ca qua](../../reports/acceptance.md). Kiểm nhánh bằng repo tạm có tệp chưa commit, tên trùng tăng -02, tên sai bị chặn. Nhánh Git không cách ly thay đổi chưa commit khi hai phiên chung thư mục.

## 18/12/2026 · Tổ chức M1 và M2 theo nhóm thử nghiệm

Cách liệt kê mỗi mã thí nghiệm như một mô hình làm khó theo dõi quyết định chọn cấu hình. Đã chuyển sáu nhóm vào hai thư mục `experiments`, giữ tên run, mã task và bằng chứng. M1B tinh chỉnh ImageNet, M2B đóng băng AASIST-L. Khi sửa mục lục phải phân biệt mốc 003–004 theo từng mảng. Đã khôi phục hai dòng frontend bị trỏ sang training, đối chiếu với mục lục frontend. Chạy `check-prerequisites.ps1 -RequireSpec -RequireTasks -Json` cho 15 thư mục và khôi phục con trỏ. Dùng Python kiểm đường dẫn cũ, liên kết, bảng, mã task và số clip từ index. Chỉ thay đổi tài liệu.

## 18/12/2026 · So đúng tập clip trước khi train lại Fusion

Đã dùng Python đếm theo split, mode và nhãn từ `artifacts/vetra-result-1/index.json`. Trên validation, M2A có 4.134 clip có âm còn `scores.csv` chỉ gồm 3.946 B3, thiếu 188 B2. Trên test tạm hai mẫu số lần lượt là 1.335 và 1.238. [Kế hoạch M2](../../specs/training/m2-comparison.md) yêu cầu ghép đúng mã trước khi xếp hạng. Đã kiểm số âm validation cho M1, M2 và Fusion lần lượt 2.622, 2.720, 1.963. Đọc `pipeline.py` và `fusion.py` cho thấy lệnh fit cũ dùng điểm đóng băng và đọc cả test. [Kế hoạch 004](../../specs/training/004-fusion-evaluation/plan.md) tách bước đọc split và yêu cầu điểm ngoài fold cho nhánh tự học. Đã kiểm Spec Kit 13 thư mục với `check-prerequisites.ps1 -RequireSpec -RequireTasks -Json`, khôi phục con trỏ và kiểm liên kết, bảng, mã task bằng Python. Chưa train lại.

## 18/12/2026 · M0 V1 và phép so M1 trên cùng kiến trúc

Đã dùng Python đọc tham số JSON, đối chiếu ba chỉ mục 2 FPS với manifest split 44, tái tính năm chỉ số và nạp probe CPU. [Kết quả M0](../../reports/m0-metadata.md) khớp báo cáo. Hai cột kích thước đều hằng. M0 học OR nên không xếp cùng nhánh hình. Đã kiểm AP và số đếm validation M1A, M1C từ điểm từng clip, đối chiếu M1B qua báo cáo. Dùng riêng scores.csv cho cả M1 sẽ thiếu một clip B1 trên test tạm. [Kế hoạch M1](../../specs/training/m1-comparison.md) yêu cầu xuất điểm hình riêng, giữ nguyên đầu vào Fusion. Đã kiểm Spec Kit 13 thư mục, 476 liên kết cục bộ, bảng và mã task. Con trỏ Spec Kit được khôi phục sau kiểm tra.

## 18/12/2026 · training/003 · M1A screen01 v1 · T003, T005–T007

Nhánh `003-single-channel-training`, [báo cáo](../../reports/m1a-screen01.md). Tesla T4, cache 2 FPS v1 cả ba phần, LAV-DF Balanced v1, seed 44, SHA-256 manifest `9cb12fbb795b01166317d3cd3f001b5b28a1584aeb02dce2409e9f6d154b2581`. Nạp 258,7 giây, epoch 44,7–59,5 giây, đỉnh 10.706 MiB tính cả lô validation. AP trung bình logit E01 34,22%, E02 33,74%. Cùng Recall 2,04%. E01 tái lập 5 epoch đầu V1, chưa đủ để loại biến thể học chậm. Đã nạp lại CPU và xác minh `verified.json`.

Trên máy này, OpenCV 5.1.0.95 thiếu CascadeClassifier. Dùng OpenCV 4.14.0.94 trong `artifacts/m1a-cv4` trước `artifacts/m1a-deps` trên PYTHONPATH và bổ sung cloudpickle cho joblib. Stream trực tiếp bị ngắt, `kaggle kernels logs legiahung2908/vetra-m1a-screen01/1 --follow` kết nối lại. Hàm face_samples trả bốn phần, đã sửa bộ kiểm tra lấy phần ảnh đầu và chạy lại thành công. Quy tắc Git `models/` trước đây ẩn cả đặc tả. Đã mở ngoại lệ cho Markdown trong specs/training/models, giữ nguyên quy tắc bỏ qua trọng số và cache.

## 18/12/2026 · M1A · chuẩn bị thử đặc trưng và thuật toán

Đã tính lại từ `artifacts/m1a-measured/m1a_scores.json` trên 3.946 clip validation của split 44, 2 FPS. V1 đạt AP 59,52%, Recall 7,02%, FPR 1,91%. Trong 2.622 clip không sửa hình, 52 báo nhầm còn đạt giới hạn 2%, 53 đã vượt. [Kế hoạch](../../specs/training/models/M1/experiments/M1A/plan.md) tách bước tìm cấu hình vì `train.py` đang tự chấm test. `cache_parts.py` lấy ảnh mặt mà bỏ mốc thời gian nên cần tạo chuỗi có mốc thời gian trước khi thử chuyển động. Đã kiểm `check-prerequisites.ps1 -RequireSpec -RequireTasks -Json`, mã thử nghiệm, liên kết và 17 task. Chỉ T001–T002 có dấu hoàn thành từ trước.

## 18/12/2026 · M1A dùng riêng kênh hình

Nhánh `003-single-channel-training`, training/003. Đã đối chiếu bằng Python 14.760 dòng manifest với `artifacts/vetra-result-1/index.json` và kiểm hash manifest, pipeline_id với báo cáo M1A V1. Không có group_id chung giữa các tập. Sau lọc B1/B3, số clip không sửa hình / sửa hình lần lượt là 4.944 / 2.453 ở train, 2.622 / 1.324 ở validation, 811 / 417 ở calibration và 818 / 421 ở test tạm. Clip chỉ sửa âm vẫn có y_v = 0. Chưa xác minh độc lập danh tính.

## 18/12/2026 · tra kế hoạch theo mô hình

Tách trang theo mô hình dễ khiến người đọc chạy trùng bước. [Mục lục training](../../specs/training/README.md) ghi rõ M1C và M2B cùng bước extract, M3 và M4 cùng bước fit. Mã công việc cục bộ cần đi kèm đường dẫn mô hình. Đã chạy `check-prerequisites.ps1 -RequireSpec -RequireTasks -Json` cho 4 mốc và 8 mô hình, kiểm liên kết, mã task, 4 hash checkpoint, probe và số đo cảnh báo Fusion. Đã khôi phục con trỏ Spec Kit cục bộ sau khi kiểm tra.

## 18/12/2026 · validation y_v của các nhánh hình

Nhánh `003-single-channel-training`, LAV-DF Balanced v1, [split 44](../../reports/data-split.md), 2 fps. Đã kiểm SHA-256 của `artifacts/vetra-result-1/scores.csv` theo index và khớp 3.946 mã clip, nhãn validation với `artifacts/m1a-measured/m1a_scores.json`. Xếp giảm dần theo điểm, gộp đồng điểm và tối đa hóa Recall với FPR ≤ 2%. M1A V1 đạt AP 59,52%, TP 93/1.324, FP 50/2.622. M1C Xception đóng băng dùng z_v đạt AP 31,58%, TP 18/1.324, FP 52/2.622. Báo cáo M1B cùng manifest và cỡ mẫu ghi AP 53,55%, TP 84, FP 52. M1B khác batch và lịch train, chưa thể tách ảnh hưởng của kiến trúc. Chưa thử optimizer khác trên M1A.

## 18/12/2026 · training/003 T003–T004 · hai ngưỡng M1A V1

LAV-DF Balanced v1, seed 44, 2 fps, [manifest phát triển](../../reports/data-split.md). Đã đối chiếu bằng Python mã clip và nhãn y_v của `artifacts/m1a-measured/m1a_scores.json` với B1/B3 trong `artifacts/vetra-result-1/index.json` trên validation và test tạm. Đếm theo điều kiện điểm ≥ ngưỡng. Ở 0,5 phát hiện 301/421 clip sửa hình (71,50%) và báo nhầm 194/818 clip không sửa hình (23,72%). Ở ngưỡng đã khóa trên validation trong `m1a_alerts.json`, hai số lần lượt là 29/421 và 10/818. Macro-F1 72,81% thuộc ngưỡng 0,5. Khi báo kết quả cần ghi rõ ngưỡng, kể cả khi dùng cùng checkpoint.

## 18/12/2026 · đo M1A V1 và so M1B trên nhãn sửa hình

Kaggle vetra-m1a-v1-alerts phiên bản 2 COMPLETE. Job cũ hết thời gian không gắn được trực tiếp. Dùng bộ trọng số riêng tư vetra-m1a-v1-weights và ba phần cache 2 fps. Đã xác minh SHA-256 checkpoint, khớp mã clip, split, nhóm nguồn và y_v. AP validation 59,52% và AP test tạm 64,09% tái lập đúng M1A V1. Dùng training/measure_m1a.py để đóng gói nếu cần tái lập. Điểm từng clip tại artifacts/m1a-measured/m1a_scores.json.

Chọn ngưỡng tối đa Recall với FPR validation ≤ 2%, giữ nguyên khi chấm test tạm. M1A V1 ngưỡng 0,8042279638289901, FPR validation 50/2.622. M1B ngưỡng 0,6674219454747942, FPR validation 52/2.622.

| Model | TP | FN | FP | TN | Recall | FPR | FDR |
|---|---:|---:|---:|---:|---:|---:|---:|
| M1A V1 | 29 | 392 | 10 | 808 | 6,89% | 1,22% | 25,64% |
| M1B | 16 | 405 | 10 | 808 | 3,80% | 1,22% | 38,46% |

Giữ M1A V1 làm đối chứng. Cả hai bỏ sót đa số clip sửa hình. Không chỉnh ngưỡng theo test và không dùng điểm này thay cho Fusion.

## 18/12/2026 · Nền backend 009 và quyền 004

PostgreSQL 15.14 có sẵn nên dùng initdb riêng, SCRAM và cổng 55439, không thay dịch vụ máy. M03 lần đầu lỗi số cột FK do chỉ định cặp khóa con nhưng tham chiếu PK đơn. Đã chỉ rõ bộ (request_id, session_id) và (request_id, receipt_id), chạy lại tới m06, thử FK sai hồ sơ. Kiểm xác thực và CSRF bằng client HTTPS vì cookie Secure. Dùng httpx2 theo môi trường Starlette hiện tại. Đã sửa thiếu import pytest và chạy lại trọn bộ 36 ca. Khi phục hồi cần sổ xóa độc lập với bản sao. [Biên bản](../../reports/backend-009-004.md).

## 18/12/2026 · training/003 T003–T004 · M1B imagenet01

[Kaggle phiên bản 1](https://www.kaggle.com/code/legiahung2908/vetra-cached-m1b-imagenet01) COMPLETE. Đóng gói bằng `python training/package_cached_train.py M1B imagenet01`. Ba phần cache 2 fps v1, seed 44, batch 8 × 1, không cân lớp, 7.397 train, 3.946 validation, 1.228 calibration và 1.239 test tạm. Chạy 3.299 giây gồm nạp cache và train. EfficientNet-B0 học đầu phân loại 10 epoch rồi tinh chỉnh khối cuối 5 epoch. Tốt nhất ở epoch cuối. AP validation 53,55%, thấp hơn M1A V1 (59,52%) và cao hơn M1A V2 (39,99%). Khác cả batch và kiến trúc. Giữ M1A V1 làm mốc.

Đích y_v. AP test 57,52%, ROC-AUC 77,93%, macro-F1 57,07% tại 0,5. Ngưỡng cảnh báo 0,667422 chọn trên validation có FPR 1,98%. Test tạm TP 16, FN 405, FP 10, TN 808. Recall 3,80%, FPR 1,22%, FDR 38,46%. Không so trực tiếp với Fusion dùng nhãn OR. Chưa phù hợp cảnh báo. Đối chiếu SHA-256 best.pt với train_report.json trong artifacts/vetra-m1b-imagenet01/M1B, predict.py chạy probe thành công trên CPU và từ chối bản sao có hash sai.

## 18/12/2026 · so sánh Fusion V1/V2 sau khi Kaggle hết thời gian

Đã đối chiếu log với artifacts/vetra-result-1/{V1,V2}/paired_test.json, cùng hash manifest và scores.csv. M3 được chọn ở cả hai vòng. Test tạm đủ đôi gồm 610 clip thật và 628 clip bị sửa, loại 51 clip thật và 47 clip bị sửa thiếu kênh.

| Bản | Ngưỡng validation | TP | FN | FP | TN | Recall | FPR | FDR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | 0,573872395 | 18 | 610 | 11 | 599 | 2,87% | 1,80% | 37,93% |
| V2 | 0,502850926 | 9 | 619 | 16 | 594 | 1,43% | 2,62% | 64,00% |

Tăng trọng số lớp thật lên 2 không cải thiện M3 ở lần này. FPR V2 trên validation là 1,94% nhưng vượt giới hạn 2% trên test tạm. Không chỉnh lại theo test. Giữ V1 làm đối chứng. Cả hai bỏ sót quá nhiều để cảnh báo thực tế. M2A V2 chưa xong không ảnh hưởng phép so này vì Fusion dùng M1C/M2B. Tách job CNN theo model để giảm thiệt hại khi hết phiên.

## 18/12/2026 · kiểm tra nạp lại từ phiên Kaggle độc lập

[Job kiểm tra v1](https://www.kaggle.com/code/legiahung2908/vetra-verify-cache-2fps) COMPLETE. Gắn ba kernel_sources, không gắn video gốc. Đọc 14.760 metadata trong 1,28 giây, 14.757 clip âm trong 219,44 giây và 13.810 clip hình trong 537,52 giây. Đã giải nén và xác minh toàn bộ 312 khối. Bằng chứng tại artifacts/cache-verified/verify/verified.json. Không chạy lại extract 2 fps cho cùng manifest. Đây là thời gian nạp, chưa đo tốc độ epoch mới.

## 18/12/2026 · Backend 009 · Đối chiếu hợp đồng trước khi thiết kế lưu trữ

Đọc nhầm danh sách tham số rỗng thành miễn xác thực sẽ mở sai health và ready. Đã kiểm trực tiếp security cấp gốc, từng thao tác và x-required-role trong OpenAPI v4.4. Cả 26 thao tác kế thừa bearerAuth. Session đóng schema và thiếu question_id. Dùng [đề xuất đọc context riêng](../../specs/backend/009-backend-foundation/contracts/http.md) và kiểm schema bằng Draft202012Validator. Khi kiểm trên Windows, dùng Get-ChildItem để chọn thư mục theo mẫu hoặc rg với đường dẫn gốc và bộ lọc -g. Không truyền wildcard thư mục trực tiếp cho rg.

Lưu version phiên, revision quyết định và lần chốt riêng. Cần kiểm rút share_codes sau chốt và phát lại cùng mã để tránh cộng lại đóng góp. Quyền media không làm tệp đã hết hạn khả dụng. [Các ca DB và CT](../../specs/backend/009-backend-foundation/quickstart.md) mới là thiết kế kiểm thử.

18/12/2026 · Frontend 001 · Dùng một bố cục cho cả trường hợp bỏ qua hội thoại. So sánh vị trí video khi bật tùy chọn, xem bản rút gọn, mở quyền riêng tư và sửa lại. Kiểm thử phát hiện câu hỏi còn trong hộp thoại ẩn sau khi tắt trợ lý. Chỉ dựng lịch sử câu trả lời ở bước xác nhận khi trợ lý bật.

## 18/12/2026 · ba lần tạo cache đã hoàn tất

| Script Kaggle · version 1 | Clip | Thời gian xử lý CPU | Kết quả |
|---|---:|---:|---|
| vetra-cache-2fps-0 | 4.920 | 4.927 giây | COMPLETE · 104 khối |
| vetra-cache-2fps-1 | 4.920 | 6.322 giây | COMPLETE · 104 khối |
| vetra-cache-2fps-2 | 4.920 | 6.286 giây | COMPLETE · 104 khối |

Đã so từng clip_id, group_id, split và hai nhãn với manifest 44. Đủ 14.760 SHA-256 clip khác nhau, B3 13.807, B2 950, B1 3 khớp tổng của V1. Chỉ mục đã tải về artifacts/cache-verified. Không dùng kích thước hiển thị bởi kernels files để ước lượng dung lượng giải nén. Tổng dữ liệu mẫu thô hai kênh là 48.934.813.760 byte. Nạp một kênh mỗi lần. Giữ nguyên ba output riêng tư và dùng lại theo [hướng dẫn](../next_turn/cache-kaggle.md).

18/12/2026 · Frontend 001 · Chọn Có từng đổi lưới khi Vee suy nghĩ và tự cuộn 667 px ở 1366 × 768 do focus vào khung xác nhận. Giữ lưới xuyên suốt, dùng preventScroll, giới hạn vùng dữ kiện. So sánh vị trí video trước và sau lựa chọn, đo tâm Vee và thử các nhánh sửa, bỏ qua, thu hồi.

18/12/2026 · Frontend 001 · Khi lịch sử nhiều lượt, giới hạn chiều cao theo 100dvh và theo dõi thay đổi kích thước vùng chat để đưa câu mới vào tầm nhìn. Trên điện thoại dùng hàng lưới riêng cho bằng chứng để tránh đè lên chân trang. Kiểm tra lại khi phát từ mốc thời gian và trả lời đến lượt ba.

Frontend 001 · Căn hai cột theo nhóm nội dung giúp tránh khoảng trống dưới video. Kiểm tra vị trí khung chat, quyền riêng tư và lý do theo câu hỏi ở cả hai bố cục. Đổi khóa vùng giải thích theo câu hỏi để không giữ mục đang mở từ lượt trước.

Frontend 001 · Khi đổi ô nhập sang textarea, chuẩn hóa khoảng trắng trước khi diễn giải. Kiểm tra gửi Chưa và rõ trên hai dòng, xác nhận và xem câu kế tiếp.

Frontend 001 · Kiểm cả mốc 881 px khi vừa chuyển sang hai cột. Câu hỏi có thể bị khuất khi xuống dòng dù trang không tràn ngang. So sánh khung câu hỏi với vùng hội thoại sau khi đổi kích thước.

Frontend 001 · Đặt nút dừng ngoài luồng flex để tránh lệch tâm Vee. Thay kiểm thử slogan bằng kiểm tra phần đầu chat không còn chữ.

**Frontend 001 · Vee tròn** · Quy tắc giảm chuyển động cũ xóa transform trên toàn trang, làm mất nửa mặt SVG vì phép lật tĩnh cũng bị loại. Đổi sang tắt animation và transition. Kiểm hai mắt có tọa độ khác nhau, kiểm vòng lặp và nút dừng độc lập với kết luận.

**Vee · Khung chat** · Tên nhân vật và vai trò nằm chung tiêu đề nên tìm đúng toàn bộ chữ Vee có thể không khớp. Đã kiểm theo trạng thái .vee.ask và nhãn Trả lời Vee. Kiểm riêng ảnh 360 px và 1440 px để tránh cắt tai hoặc lẫn chữ từ bảng concept.

## 17/12/2026 · cache Kaggle 2 fps cho lần train sau

V1/V2 lưu features.npz trong /tmp nên kết thúc phiên sẽ mất mẫu CNN. Mỗi epoch M1A đầu mất khoảng 6 phút. Job đã xuất index.json và scores.csv nên khi fit lại Fusion chỉ cần hai file đó từ output V1/V2 đã hoàn tất. Không dùng mẫu CNN để thay thế điểm Xception/AASIST-L.

Đã gửi riêng ba job CPU, mỗi job 4.920 clip. Chỉ giải mã, cắt mặt và lấy cửa sổ âm, không gọi model. Không thay đổi GPU V1/V2. Mỗi phần lưu dữ liệu không mất thông tin, tách hình và tiếng thành khối 96 clip. Cách đọc mới chỉ giải nén kênh cần dùng một lần vào thư mục tạm và đọc qua bản đồ bộ nhớ. Tránh tải từng file nén ở mọi epoch.

Đã thử khôi phục chính xác mẫu hình, âm thanh và metadata trên bộ kiểm thử nhỏ. Từ chối khối hỏng, thiếu phần và sai FPS. Batch 8 tích lũy 1 giữ số mẫu mỗi bước bằng 2 × 4 trước đây nhưng thay đổi thống kê BatchNorm. Phải ghi thành cấu hình mới. Đo lại thời gian và AP trước khi kết luận tăng tốc. [Quy trình](../next_turn/cache-kaggle.md).

## Frontend 002–006 · Giọng đọc và kiểm tra độc lập

Tên nút Phản hồi đổi khi có bộ đếm làm kiểm thử theo vai trò thất bại. Đã đặt nhãn cố định cho điều hướng và hai danh sách nhận định, căn cứ. Kiểm cùng một mã hồ sơ sau khi đổi media sang chat, đóng yêu cầu, chốt lại và rút quyền cuối. Tách thời gian chờ điều hướng sau khi tải Vite lần đầu vượt 6 giây. Dạng sóng từ PCM dựng không dùng để kết luận khả năng giả giọng.

## 17/12/2026 · Tài khoản và giám sát frontend/001

Tại 360 px ô chọn dài bị flex co còn 0 px. Đã cố định 20 px và kiểm bằng thao tác chọn thực trong kịch bản xuyên suốt. Bộ lọc đang chọn bị mất tương phản khi hover, đã sửa thứ tự ưu tiên CSS và chạy lại axe-core. Thử URL hồ sơ sau đổi tài khoản, kiểm xóa chỉ tác động đến chủ hiện tại và không đặt lại kho tri thức chung. Không dùng độ trễ mô phỏng làm số liệu thí điểm.

## 17/12/2026 · Kiểm trực tiếp máy chủ frontend

Bản build và Vite kiểm thử qua nhưng cổng 5173 trả module FaceLab rỗng khi ghi tệp. Kiểm lại nội dung phản hồi, cập nhật mốc sửa tệp để Vite nạp lại rồi xác nhận trực tiếp các màn hình. axe-core báo nhãn khung hình không khớp đơn vị hiển thị, đã đổi cùng dùng giây và chạy lại. Kiểm màu khi hoạt họa đã ổn định hoặc tắt chuyển động.

## 17/12/2026 · cache, Fusion V1 và M0

Log artifacts/vetra-6h.log. Trích xong 14.760 clip sau khoảng 5 giờ 34 phút xử lý extract. B3 đủ đôi 13.807, B2 chỉ âm 950, B1 chỉ hình 3. Dùng lại scores.csv cho mọi phép fit Fusion với cùng hai bộ trích. Không thay FPS nếu chỉ đổi hàm mất mát.

M3 được chọn theo validation, ngưỡng 0,573872395. Test tạm có 11/610 báo nhầm và chỉ 18/628 ca phát hiện. FPR 1,80% đạt giới hạn nhưng Recall 2,87% rất thấp, FDR 37,93%. Không dùng làm cảnh báo thực tế. M0 đạt AP 0,6614 và macro-F1 0,6250 trên toàn test tạm. Kiểm tra khả năng lệch nguồn qua metadata. Mẫu đánh giá M0 khác mẫu đủ đôi. Không so trực tiếp điểm hai tập. Đợi V2 để đánh giá thay đổi trọng số, giữ nguyên test.

## 17/12/2026 · Frontend 001 · Workbench

Từ “không” cuối câu hỏi chuyển tiền từng làm quét S03 loại nhầm ví dụ. Kiểm phủ định theo vị trí và chạy lại ca trùng. Bộ lọc Tài khoản còn giữ khi quay về danh sách, cần chọn Tất cả trước khi thử ca 10. Kiểm lại tám vùng và ca 10/14 bằng npm test. Với Grad-CAM, tái tạo ảnh đỉnh bằng cùng phép cắt và nội suy rồi so từng pixel với ảnh fixture. Lớp đích REAL phải được ghi rõ để tránh hiểu vùng sáng là vị trí giả mạo.

## 17/12/2026 · Video và chat Mầm

Dừng ngay sau khi tua có thể làm play() trả AbortError. Đã tách trường hợp này khỏi lỗi giải mã, thử dừng ngay rồi phát lại vượt 6,1 giây. Kiểm selector theo vai trò nút để không nhầm với câu trả lời đã gửi. Kiểm hoạt họa riêng với reducedMotion tắt và bật.

## 17/12/2026 · Phân tách giao diện

Kiểm riêng đường dẫn #admin trong Vite dev và bản build. Khi quay lại từ quản trị cần giữ phiên cũ và chỉ dùng bản mới khi mở hồ sơ mới. Đã chạy npm test ở ba kích thước và dò bundle sau npm run build. Không coi thử nghiệm điều hướng là kiểm thử phân quyền máy chủ.

## 17/12/2026 · frontend/001 · UI cục bộ

Playwright tìm Chromium 1259 trong khi máy có bản 1255. Dùng CHROMIUM_PATH chọn bản đã cài và chạy npm test trong frontend. Dùng video đổi một byte để kiểm SHA-256 trước khi phát. Kiểm currentTime sau khi chọn mốc thay vì chỉ xem nhãn thời gian. [Kết quả](../../reports/acceptance.md).

## 17/12/2026 · Tách thư mục specs

Số mốc nay lặp giữa các mảng. Dùng mã kèm tên mảng và chỉ định SPECIFY_FEATURE_DIRECTORY đầy đủ. Đã kiểm cả 11 đường dẫn, chọn lại frontend/001. Khi cập nhật liên kết, training/README.md bị đổi kiểu xuống dòng. Đã đối chiếu nội dung và khôi phục đúng checksum. Các ghi chú bên dưới giữ mã lịch sử. Mốc 002 cũ là training/001, 003 cũ thành training/002 và training/003, 010 thành frontend/001.

## 17/12/2026 · 010 · Kiểm bộ bàn giao

`python scripts/reference.py` dừng ở training/evaluate.py. So SHA-256 từng tệp trong docs/source-manifest.json với bản làm việc thấy evaluate.py, fusion.py, pipeline.py và train.py khác bản gốc. Bốn bản tại HEAD 165d326 đều khớp. Đây là các thay đổi đã có trước khi viết spec. Giữ nguyên mã và manifest. Khi kiểm giao diện dùng fixture có hash khớp, không suy kết quả nghiệm thu toàn bộ từ việc kiểm riêng fixture.

## 17/12/2026 · 002 và 003/T001 trên Tesla T4

Kaggle đã kiểm 14.760 clip khác byte, đúng hash manifest, đủ 5 tài sản đúng digest. Probe ra B3, chưa hiệu chuẩn, peak 370,4 MiB. Log đến 1.000/14.760 sau 2.433 giây kể từ đầu job. Nếu stream đứng im, kết nối lại để đọc log đã tích lũy trước khi kết luận job treo. Bằng chứng cục bộ trong artifacts/vetra-check.log. Không chạy lại extract chỉ vì stream cũ không cập nhật.

## 17/12/2026 · khởi chạy Kaggle phiên bản 1

Đã tạo [split 44](../../reports/data-split.md) và gửi job riêng tư V1/V2. CLI dùng thư viện trong artifacts/kaggle-deps, đã bổ sung six. GPU Tesla T4. Xem artifacts/vetra-live.log và artifacts/vetra-watch1.log trước khi thao tác. Journal trong output là rut_kinh_nghiem.md. Không chạy lại nếu đã có kết quả cùng manifest và cấu hình.

V1 trích 2 fps, batch trích 8 để tận dụng GPU, CNN batch 2 tích lũy 4, tối đa 25 epoch, patience 5. Fit Fusion ngay sau extract vì chỉ phụ thuộc vào M1C/M2B. V2 dùng lại cache, split và M0. Thay đổi riêng từng thí nghiệm bằng trọng số lớp dương theo tỷ lệ âm/dương của train cho CNN và trọng số lớp thật 2 cho Fusion. M1B tùy chọn chưa đưa vào job. Không kết luận hiệu quả trước khi xem kết quả.

## 17/12/2026 · kiểm FPR của Fusion

Đọc fusion_alerts trong paired_test.json. coverage.V0A0.error_rate dùng ngưỡng đối chứng 0,5. Kiểm FPR bằng số đếm trước khi làm tròn. Một báo nhầm trên 50 clip thật đạt đúng 2%, một trên 49 vượt mức. Chưa có kết quả trên LAV-DF.

## 17/12/2026 · chốt cách đo trước V1

Theo [bảng mục tiêu](../next_turn/metrics.md), ghi tỷ lệ lớp dương sau lọc trước khi đọc AP. Ví dụ 33% mẫu sửa tiếng và AP 0,38 tương ứng tăng 5 điểm phần trăm so với tỷ lệ lớp dương. Ghi cả số clip đủ đôi trên tổng clip để phát hiện trường hợp điểm tăng do loại nhiều clip khó. Chưa có kết quả V1 thực đo.

## 17/12/2026 · trước khi chạy LAV-DF

Các điểm dưới đây rút từ [audit](../../data/LAV-DF-KAGGLE-AUDIT.md), [sổ tay](../../training/README.md) và [quy trình dữ liệu](../../data/DATASETS.md). Chưa có số đo train thực tế trong phiên này.

| Bước | Rủi ro | Cách kiểm tra và xử lý |
|---|---|---|
| 002 | Balanced v1 thiếu mã người và video VoxCeleb2 gốc | Gom theo original, tìm ánh xạ người và nguồn. Báo phần chưa xác minh. Không tự tạo ID người để vượt kiểm tra. |
| 002 | split.py chia lại toàn bộ inventory, train và fit tự chấm test | Giữ riêng test công bố. Dùng manifest phát triển có test tạm tách theo nhóm. Lưu hai hash riêng. |
| 002 | Cân 50/50 toàn clip vẫn lệch từng kênh | Đếm bốn ô trước và sau lọc. Chỉ cân train theo đích. V1A0 có y_v=1, y_a=0 và OR=1. |
| 003 hình | Theo metadata, 2 fps bỏ lỡ đoạn sửa ở 798/6.042 clip sửa hình | Thử 5 fps trên tập phát triển, đo lại sau giải mã và lọc mặt. Đổi FPS phải trích lại và fit lại Fusion. |
| 003 tiếng | Cửa sổ ngẫu nhiên có thể chỉ chứa tiếng thật dù clip bị sửa | Đối chiếu fake_periods. Nếu học theo đoạn, thay cách chọn và gán nhãn cửa sổ rồi kiểm thử riêng. |
| 003 bộ nhớ | Hết VRAM hoặc mất phiên Kaggle | Thử batch 1, accumulate 8. Ghi peak_mib và thời gian. Xác minh index và cấu hình trước khi dùng lại cache. train.py chưa khôi phục optimizer giữa epoch. |
| 004 | Nhầm CNN tự học là đầu vào Fusion | Kiểm nguồn scores.csv. Baseline dùng M1C/M2B. Nếu thay bằng CNN cần dự đoán ngoài fold theo nhóm, đổi phiên bản và hiệu chuẩn lại. |
| 004 | So sánh cùng clip bị hiểu thành đủ bốn biến thể mỗi nguồn | Audit chỉ có 13 nhóm đủ bốn nhãn. Báo riêng nhóm, clip và độ phủ. Không dùng fixture hay demo làm kết quả nghiên cứu. |
| Mở rộng | SEA-Spoof và RADAR là audio rời | Kiểm thử bộ đọc, nhãn và suy luận âm thanh trước. Không gán y_v=0 cho kênh chưa biết. Giữ MOZAIC và RADAR ngoài mọi bước chọn model. |

## Mẫu ghi sau mỗi lần chạy

- Ngày, nhánh, task và run ID
- Phiên bản dữ liệu, hash, cấu hình, thiết bị và lệnh tái hiện
- Hiện tượng và bằng chứng từ log hoặc report
- Nguyên nhân đã xác minh, phần còn nghi ngờ
- Cách xử lý đã thử, số đo trước/sau và kiểm tra cần lặp
- Việc tiếp theo trong [bàn giao](../next_turn/README.md)
