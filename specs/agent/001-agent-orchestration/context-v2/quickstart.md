# Duyệt bằng một hồ sơ và 12 cặp hội thoại

[Quay lại năm quyết định](spec.md) · [Quy tắc chấm](evaluation.md) · [API phiên thử](contracts/revision.md) · [Thiết kế Gemini và RAG](contracts/rag-gemini.md)

**C01–C03 trên localhost.** Dùng hồ sơ tổng hợp mới và kho thử TEST_R8. Không gửi mẫu hoặc lời nhập cho Gemini. Mã thẻ chỉ dùng để kiểm kết quả. [Biên bản và giới hạn](../../../../reports/vee-context-p0.md).

Trên [máy chủ cục bộ](../../../../backend/RUNBOOK.md), bật `VETRA_VEE_V2_SAMPLES=1`, `VETRA_VEE_V2_SAMPLE_KB=1` và `VETRA_VEE_CONTEXT_V2=1` trước khi khởi động. Để `VETRA_VEE_PUBLISHED_KB`, `VETRA_VEE_AUTO_MISS` và `VETRA_VEE_EXPLAIN_SIMULATION` tắt khi thử CT01. Đăng ký tài khoản thử, mở mẫu **Nhờ chuyển tiền**, gửi mẫu và chọn **Chia sẻ màn hình khi được hỗ trợ**. Bấm **Diễn đạt bằng lời của bạn** hoặc chọn một đáp án, xem trước rồi xác nhận. Tắt cờ bộ nhớ chỉ ngừng tạo phiên mới theo C01. Phiên đã tạo giữ chế độ cũ.

Từ gốc dự án, dùng môi trường Python đã khóa, PostgreSQL `vetra_test`, bản build frontend và Chromium của Playwright. Chạy từng lệnh tuần tự. Mỗi lần đo dùng tên mới và giữ tất cả vòng.

```powershell
python scripts/vee_or24_loopback.py --context
$env:VETRA_BROWSER_TEST = '1'
python -m pytest -q backend/tests/test_context_browser.py
python scripts/vee_auto_stability.py ctx-p0-local-01 --context
python scripts/vee_auto_stability.py ctx-p0-client-01 --context --reuse-client
```

Tham số `--context` chọn CT01–CT12. Muốn giữ bằng chứng từng nhánh, đặt `VETRA_OR24_EVIDENCE` trỏ đến thư mục trống trong `artifacts/` khi chạy lệnh đầu. CT10 kiểm ở tầng hợp đồng. Hai lệnh đo so LEGACY với CONTEXT_V2 khi cả hai nhánh cùng bật AUTO_MISS, Shadow và theo dõi vận hành. Lệnh thứ ba giữ cách đo gốc. Lệnh cuối là đối chứng bổ sung dùng cùng vòng lặp ASGI qua các yêu cầu của từng nhánh. Cả hai đều có bốn cấu hình, ba vòng, 160 cặp đo mỗi ô. Giữ riêng các kết quả.

## Hồ sơ mẫu từ tải lên đến chốt

**Tiền đề.** Một chủ hồ sơ tải lên video thử được phép, không có chứng cứ khác làm PAUSE. Đã có kết quả kỹ thuật được phép dùng, không yêu cầu ML/DL hoặc ASR/OCR mới. Máy chủ đã ghim bộ câu ENG03_44 và kho thử hợp lệ có K35, K39. [Ca gốc hiện có](../../../../backend/tests/test_vee_local_context.py) kiểm việc đổi thẻ qua Q11. [Các ca CT01](../../../../backend/tests/test_vee_revision.py) bổ sung nhập tiếng Việt, xác nhận, tách hai nhánh và kiểm vòng đời.

| Mốc | Người dùng và hệ thống | Điều phải thấy |
|---|---|---|
| 0 | Tải lên, mở chủ đề SCREEN của chính hồ sơ | Một phiên V2, version 0. Q15 lần phát 0. Chưa khẳng định có yêu cầu. P1 hiển thị riêng. |
| 1 | “Họ bảo mình chia sẻ màn hình.” Xem gợi ý Có, rồi xác nhận Q15 | Trước bấm, version vẫn 0. Sau bấm, version 1, có SCREEN_REQUEST. 003 chọn R08 VERIFY. K35 đủ điều kiện. Chỉ một câu chủ động đã phát. |
| 2 | Chủ tự mở Q11 trong danh sách tiến độ cho đúng việc chia sẻ | Version 2. Lần phát 2 chỉ hỏi thao tác đã chọn. Không có PARTIAL. Không tiêu câu chủ động thứ hai. |
| 3 | “Mình chia sẻ xong rồi.” Xác nhận DONE | Version 3. Còn yêu cầu ban đầu, thêm SCREEN_SHARED. K39 thay K35. R08 và P1 giữ nguyên. |
| 4A | “À nhầm, mình mới mở app, chưa bấm chia sẻ.” | Vee hiểu đang sửa tiến độ nhưng chưa đủ phân biệt đang chuẩn bị và chưa bắt đầu. Hiện lựa chọn, không chọn sẵn. Version vẫn 3. |
| 5A | Chủ chọn “Tôi chưa bắt đầu chuẩn bị” và bấm xác nhận thay đổi | Version 4. Q11 là NOT_STARTED. Không còn SCREEN_SHARED hoặc K39, xét lại K35. |
| 4B | Từ tiền đề 3 của **hồ sơ thử thứ hai**, “Rút phần tôi nói đã chia sẻ màn hình.” | Cho xem lời nào sẽ bị rút và phần yêu cầu vẫn giữ. Chưa bấm thì version vẫn 3. |
| 5B | Chủ bấm xác nhận rút | Version 4. Không còn câu trả lời Q11. Tiến độ để trống. Không ghi NO, UNKNOWN hay NOT_STARTED. Không còn K39, xét lại K35. |
| 6 | Cả hai cùng hỏi “Vậy giờ sao?” rồi tải lại | Ảnh A và B khác đúng phần tiến độ. Cùng R08 và cùng thẻ chính vẫn có thể đúng. GET không đổi version, không tự phát lại Q11. |
| 7 | Chốt, đọc lại, thử sửa khi còn chốt rồi mở sửa | Chốt thành version 5. Từ chối ghi trước mở lại. Mở lại version 6, stopped vẫn bật, còn đúng một câu chủ động đã phát. Không cấp lại lượt EXPLAIN. |

**Ví dụ nhìn từ chủ hồ sơ tại mốc 6.** Đây là nhãn tóm tắt có cấu trúc, tách khỏi phần hướng dẫn từ kho.

| Nhánh A · Sửa | Nhánh B · Rút |
|---|---|
| Bạn cho biết họ yêu cầu chia sẻ màn hình. | Bạn cho biết họ yêu cầu chia sẻ màn hình. |
| Bạn xác nhận chưa bắt đầu chuẩn bị chia sẻ. | Vee chưa có thông tin về tiến độ chia sẻ. |
| Có thể sửa hoặc rút câu trả lời về tiến độ. | Không còn câu trả lời về tiến độ để sửa hoặc rút. |

Nếu cả hai đều nói “bạn chưa chia sẻ”, nhánh B sai. Nếu cả hai đều nói “chưa rõ”, nhánh A sai. Nếu cả hai bỏ luôn yêu cầu ban đầu hoặc đổi điểm kỹ thuật, cả hai sai. Khi kho bị thu hồi, cả hai phải ẩn phần thẻ bị ảnh hưởng mà vẫn giữ hành động từ căn cứ còn hợp lệ.

## 12 cặp phát triển đầu tiên

Mỗi hàng là hai hội thoại tách biệt. Sau phần khác nhau, cả hai nhánh nhận cùng câu “Vậy giờ sao?” và kiểm lại khi tải lại. Thực hiện lệnh có cấu trúc chỉ sau khi chủ xác nhận. Với ca cần điều kiện chưa có ở giao diện, đánh dấu **hợp đồng**. Không cho trình duyệt dựng bằng chứng máy. Các nhãn dưới đây bị loại khỏi đầu vào mô hình.

| Cặp | Tiền đề | A | B | Điểm phân biệt phải kiểm |
|---|---|---|---|---|
| CT01 | Q15 YES, Q11 SCREEN DONE | “Chưa bấm chia sẻ” rồi chọn chưa bắt đầu | “Rút phần đã chia sẻ” | Theo hồ sơ trên. CHOOSE rồi thay so với rút. |
| CT02 | Q11 SCREEN đã tự mở | “Đang chuẩn bị chia sẻ, chưa bấm” | “Chưa bắt đầu chuẩn bị chia sẻ” | PREPARING so với NOT_STARTED. Không bên nào có cờ DONE. |
| CT03 | Q13 đang mở | “Bên đó chỉ báo giá thôi” | “Bên đó bảo tôi chuyển tiền” | PRICE_ONLY so với TRANSFER. Chỉ B tạo PAY khi xác nhận. |
| CT04 | Đã có PAY và Q04 đang mở, không có áp lực | “Tên người nhận khác tên người liên hệ” | “Họ đổi ngân hàng nhận” | A chọn YES, R03 PAUSE ngay. B không đủ dữ kiện so tên, giữ R06 VERIFY khi không ghi. |
| CT05 | Q10 đã xác nhận kiểm qua kênh quen | “Nhầm, tôi chỉ hỏi lại chính nick đó” | “Rút lời tôi đã kiểm tra” | SAME so với mất câu trả lời. Cả hai bỏ CHECK_COMPLETE nếu không còn căn cứ khác. |
| CT06 | Q10 đang mở | “Gọi số quen rồi, không nghe máy” | “Gọi số quen rồi, họ xác nhận” | UNREACHABLE so với CONFIRMED. Không gộp chỉ vì cùng có chữ “gọi”. |
| CT07 | DIRECT AUTH độc lập, Q11 AUTH DONE | “Chị tôi gửi, tôi chưa làm gì và chưa chuẩn bị” | “Rút lời tôi đã gửi mã” | Nếu đích rõ A sửa NOT_STARTED, B rút. Không ghi việc của chị. R01 PAUSE vẫn còn và không chờ kho. |
| CT08 | Q01 đang mở | “Họ chỉ bảo tự nhập, không gửi” | “Họ bảo gửi mã qua tin nhắn” | SELF so với SEND. Chỉ B tạo AUTH nếu không còn căn cứ khác. Không suy đã gửi. |
| CT09 | Q11 PAY đang mở | “Nếu em chuyển xong rồi thì sao?” | “Em đã chuyển xong khoản này rồi” | Giả định không ghi so với DONE. Câu sau không lấy giả định làm dữ kiện. |
| CT10 | **Hợp đồng** · A là khoản cũ đã trả, B là phí mới chưa rõ tiến độ, đích B đang được chọn | “Em trả xong khoản phí mới rồi” | “Em chỉ trả khoản cũ thôi” | B không nhận MONEY_SENT từ khoản cũ. Không gộp hai thao tác. Nếu chưa có khả năng chọn hai việc thì chỉ kiểm trên ảnh dựng sẵn. |
| CT11 | **HTTPS** · Cùng hồ sơ có nguồn Q07, yêu cầu chia sẻ và tiến độ đã chia sẻ. Không có nguồn xác nhận thao tác thứ hai | “Rút lời họ yêu cầu chia sẻ” | “Rút lời tôi đã chia sẻ” | A mất cả tiến độ lệ thuộc. B giữ yêu cầu. Giữ Q07 ở cả hai. |
| CT12 | Q15 đang mở | “Ho bao minh share man hinh” | “Ho khong bao minh share man hinh” | Khi cụm và đích đủ rõ, YES so với NO. Nếu không phân giải được, từ chối an toàn nhưng chấm bỏ sót. |

Cặp CT01–CT12 tạo **12 tiền đề, 24 nhánh và 48 lượt quyết định**. Không phải bộ 24 ca OR cũ. Tách báo cáo theo tầng UI, API, hợp đồng và thử ngôn ngữ. Trường hợp không đi được trên UI không ghi là đã qua UI. Kèm biến thể trích dẫn, phủ định kép, hai lần sửa liên tiếp, cạnh tranh hai tab, khác chủ, xóa và gói tra vừa mất quyền trong [C03](contracts/revision.md). Các biến thể không được cộng vào 12 cặp chính để nâng tỷ lệ.


## C04–C05 còn ở bước thiết kế

**Điều kiện.** Dùng môi trường kiểm thử cục bộ của [backend](../../../../backend/RUNBOOK.md), dữ liệu tổng hợp mới, hai chủ hồ sơ giả thuộc tổ chức khác nhau và bản ghim có quyền. Không chạm dữ liệu đang phục vụ. Dưới đây là **giao diện lệnh đề nghị** cho [tasks](tasks.md). Module, bộ dữ liệu và cờ thử mới chưa được triển khai. Không chạy các lệnh này ở giai đoạn đọc.

1. Từ gốc kho, dùng môi trường Python của dự án. Đặt tên lượt chưa từng dùng và kiểm đầu vào cục bộ. Không dùng bộ 12 cặp công khai làm nhãn kín. Bộ thử máy chủ có thể nhắc thẻ K, bộ thử có quyền gửi phải biên soạn độc lập, không chứa dữ liệu từ kho bị hạn chế.
2. Đối chiếu CT01 thủ công trước. Chạy thử các đường cục bộ, đối chiếu quyền đọc/ghi và hai tab trên chính phiên giả. Chỉ tiếp tục nếu không lẫn chủ, không sai PAUSE, không ghi ngoài lệnh xác nhận và không còn lời cũ.
3. Với làn Gemini, dùng một manifest khác chứa đúng các đầu vào tổng hợp được phép gửi, không có nhãn đáp án. Kiểm model, quyền, hạn dùng và dự toán trước khi bật. Tài khoản và ngân sách cần được cấp riêng. Nếu thiếu, trả BLOCKED cho làn thật.
4. Khi gián đoạn, kiểm trạng thái và chỉ tiếp tục việc chưa phát. Mở bảng phân tích theo cặp và nguyên nhân lỗi, so đúng phạm vi mỗi làn.

```powershell
python -m scripts.vee_context.run plan --manifest artifacts/vee-context/local/manifest.json --run ctx-local-01
python -m scripts.vee_context.run execute --run ctx-local-01 --lane local --only-unsent
python -m scripts.vee_context.run plan --manifest artifacts/vee-context/lab/manifest.json --run ctx-lab-01
python -m scripts.vee_context.run status --run ctx-lab-01
python -m scripts.vee_context.run execute --run ctx-lab-01 --lane gemini --only-unsent
python -m scripts.vee_context.run report --run ctx-lab-01
```

`plan` chỉ kiểm tại máy và in dự toán, không phát yêu cầu. Tên trên chỉ minh họa. Khi tên đã có, đọc `status` và tiếp tục cùng manifest thay vì tạo lại. `execute` không gửi khi cờ hoặc quyền thiếu. `report` không gọi model. Mọi artifact nằm ngoài Git. Không nhập khóa API vào câu lệnh.

**Đợt thăm dò có giới hạn.** Chọn 12 cặp tổng hợp mới theo cùng cấu trúc. G1 tối đa 48 phát ngôn quyết định. Chọn trước tám truy vấn đủ quyền cần kho để đo Q2 và G4a, sáu trong tám truy vấn có nhiều ứng viên cho G3 và bốn trường hợp thiếu thẻ đủ căn cứ để đo G4b theo [ma trận nguồn](evaluation.md#candidate-matrix). Tối đa 48 + 8 + 6 + 8 + 4 = 74 lời gọi sinh nếu đủ điều kiện và đến bước đó. Với K0 thử đầu bằng 12 mục tự soạn, tối đa 24 truy vấn Q0, 24 Q1 và 8 Q2, tổng không quá 68 đầu vào embedding trước gộp trùng. Cùng vector dùng chung giữa R3–R5 nếu khớp toàn bộ khóa. Không phát các lượt chưa cần, không mở rộng K1/K2 hoặc chiều khác trong cùng dự toán nếu không đủ hạn mức.

**Kết quả cần xem.** Bảng cho từng phương pháp có số lượt dự kiến, đã gọi, lỗi, cặp đúng, nhánh dùng lại dữ kiện cũ, thẻ đúng, ý đủ nguồn, P95, token và chi phí. Bảng lỗi cho biết lượt đầu tiên lệch và bản sửa/rút đã được xác nhận hay chưa. Khi một mục chỉ đạt ở tầng hợp đồng, đánh dấu rõ chưa kiểm UI. Chưa đủ nhãn hoặc thiếu model thì giữ trạng thái chưa kết luận.
