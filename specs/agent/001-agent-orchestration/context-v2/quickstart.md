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


## C04–C05 trên localhost

**Xem trước, không phát lại.** Dùng Python 3.12 trong môi trường backend tại gốc worktree thử nghiệm. [Biên bản](../../../../reports/vee-context-v2.md) công bố số tổng hợp. Đề, nhãn và sổ lượt chỉ ở máy thử. `report` đọc lại biên nhận, không khởi tạo Gemini. Mỗi báo cáo có hash riêng. Để bảo vệ quyền, chỉ chấm khi còn đúng bản mã, quyền và nguồn.

```powershell
python -m scripts.vee_context.run status --run ctx-c04-261228-a
python -m scripts.vee_context.run report --run ctx-c04-261228-a
python -m scripts.vee_context.run status --run ctx-c05-261228-a
python -m scripts.vee_context.run report --run ctx-c05-261228-a
$anchor = 'dcad6400d7330c66541162f2108cd8ed7ff76fd922cfdf3d153633b3d3fe5845'
python -m scripts.vee_context.lite status --parent ctx-c05-261228-a --anchor $anchor
python -m scripts.vee_context.lite report --parent ctx-c05-261228-a --anchor $anchor
```

**Đợt này đã gửi xong.** Phiên mẹ khóa ở `G1_CONTINUED_IN_LITE` và giữ `done=false` do chưa từng gửi 16 lượt cuối bằng 3.6 Flash. Phiên con `ctx-c05-261228-a-lite` có `done=true` và 16 lượt. Hai bảng G1 có 32 và 16 lượt không trùng. Không xóa cờ, không gửi lại lượt bị loại hay hết giờ. Đối chiếu [ba dấu điểm](../../../../reports/vee-context-v2.md) trước khi so. Báo cáo ở máy cần đúng thư mục có sổ gốc, quyền còn hiệu lực và đúng mã nguồn.

**Đối chiếu mã không cần khóa.** Dùng `python -m pytest -q scripts/vee_context backend/tests/test_vee_context_grounding.py`. Không dùng kết quả kiểm thử này để tính điểm chất lượng AI. Đo độ trễ trên DB thử theo giao thức P0 với tên đo mới. Đừng dùng lại tên lượt đo đã có.

### Xem đợt dev câu hỏi tiếp

Dùng worktree của đợt này có dữ liệu riêng. Ba lệnh dưới đây không gọi nhà cung cấp. `report` chỉ chạy khi đủ 72 biên nhận và đúng cam kết. Đối chiếu [quy ước chấm](evaluation.md#dev-followup) và [điều kiện dự phòng](vietnamese.md#followup-v2).

```powershell
python -m scripts.vee_context.followup status
python -m scripts.vee_context.followup report
python -m scripts.vee_context.followup review
```

`report` đối chiếu điểm gốc đã khóa tại `a8c0e6b`, kể cả các lượt mất đúng. `review` phân tích lại M2 hiện hành và bộ chọn trên cùng phản hồi Lite, không phát sinh yêu cầu. Dấu điểm sau sửa và dấu mã khác dấu lần đầu. Cần dữ liệu riêng đúng quyền, sổ đủ và không có lệnh thu hồi. Với sổ đã đóng, `execute --only-unsent` trả `ALREADY_COMPLETE` và `sent_now=0`. Dùng `status` để xem trạng thái.

Bản chạy đầu dùng `plan` để khóa đề và dự đoán cục bộ, sau đó dùng `execute --only-unsent` của cùng mô-đun. Chỉ bật tại máy thử với `VETRA_CONTEXT_LAB=1`, `VETRA_CONTEXT_TIER=FREE`, `VETRA_GEMINI_MODEL=gemini-3.5-flash-lite`, dấu `VETRA_CONTEXT_APPROVED_MANIFEST` đã đối chiếu, thông tin xác nhận đúng dự án như C05 và khóa chỉ tồn tại trong tiến trình. Không thực hiện bước phát để xem số đã có. Giữ nguyên mã nguồn của mỗi đợt khi chấm. Bản Lite cũ và ảnh C04–C05 ban đầu dùng `87d114b`.

### Khi chuẩn bị một đợt mới

1. Đọc [quy tắc C04](evaluation.md). Soạn ca tổng hợp chưa dùng và khóa theo họ. Chạy CT01, kiểm chủ, sửa, rút, hai tab và PAUSE trên môi trường [backend thử](../../../../backend/RUNBOOK.md). Không đưa dữ liệu đang phục vụ vào bộ thử.
2. Đặt đề tại `artifacts/vee-context/<tập>/inputs.json`, giữ nhãn ở `artifacts/vee-context/referee/<release>/gold.json`. Người giữ đề dùng [freeze_local](../../../../scripts/vee_context/controller.py) với quyền `local`. Dùng lệnh `plan --manifest <đường-dẫn-manifest> --run <tên-mới>` rồi `execute --run <tên-mới> --lane local --only-unsent` của `scripts.vee_context.run`. Đối chiếu `status` và `report`. Câu đã phải sửa tay vẫn trượt chỉ số hiểu.
3. Làn Gemini của đợt này chỉ nhận **12 cặp thăm dò**. Dùng [freeze](../../../../scripts/vee_context/experiment.py) cho bản văn tự soạn được phép gửi. Mỗi nhánh có `ref`, hai `turns` độc lập gồm `utterance` và `targets`, cùng `withdrawn` chỉ để kiểm quyền ở máy. Đối chiếu khớp với bài tập đã cam kết. Chặn thay đổi văn bản, trạng thái hoặc bằng chứng. Không xuất mẫu TEST_R8, ID, nhãn, dữ kiện thật, lịch sử, bài giảng hay nguồn chưa được cấp quyền. Chạy `plan` trên manifest riêng trước khi mở cổng.
4. Kiểm [Billing Tier](https://aistudio.google.com/api-keys) của đúng khóa và [hạn mức dự án](https://aistudio.google.com/rate-limit). Đợt này không sử dụng dự án trả phí. Bật `VETRA_CONTEXT_LAB=1` trong tiến trình thử với `VETRA_CONTEXT_TIER=FREE`, `VETRA_CONTEXT_VERIFIED_UTC` là mốc ISO đã đối chiếu trong 60 phút gần nhất, `VETRA_CONTEXT_VERIFIED_SUFFIX` là bốn ký tự cuối đã kiểm và `VETRA_CONTEXT_APPROVED_MANIFEST` là mã cam kết đã duyệt. Truyền `GEMINI_API_KEY` qua nơi giữ bí mật, không gõ khóa vào lệnh, log hay tệp. Các dấu xác nhận do người vận hành cấp sau khi kiểm tra. Biến môi trường và Models API không truy vấn hạng thanh toán. Nếu chủ khóa kiểm cột Billing Tier, ghi nhận bằng chứng của chủ kèm đợt được phép. Khi tiếp tục, đối chiếu lại đúng khóa, bằng chứng còn áp dụng, quyền và manifest. Phân biệt thời điểm đối chiếu với thời điểm chủ kiểm tra trên Studio. Nếu không xác minh được hoặc chủ thay đổi dự án thì dừng.
5. Chỉ khi được mở đợt, dùng `execute --run <tên-đã-khóa> --lane gemini --only-unsent`. Dùng lại tên và manifest khi tiếp tục. Nếu bị chặn tại máy do hạn mức ngày, xác minh lại sau khi quota được làm mới. Nếu nhận HTTP 429, dừng gửi. Không đổi model, khóa, sổ hay tên để chạy lại. Nếu có `IN_FLIGHT` hoặc `UNKNOWN_SENT`, đối soát trước. Không xóa sổ SQLite để làm lại. Tạo `artifacts/vee-context/STOP` để đóng quyền sử dụng của phòng thử.

<a id="project-usage"></a>

### Đối soát hạn mức của dự án

Sau khi xác minh lại Billing Tier và hạn mức theo dự án trên Studio, kiểm tổng đã gửi, trạng thái dừng và dấu `calls_digest` của báo cáo mới nhất. Không đối soát nếu chưa chắc dự án nào đã gửi các lượt trước. Đợi ít nhất 15 phút từ lần có kết quả cuối để tránh độ trễ hiển thị. Giữ nguyên sổ và SHA của mọi biên nhận đã có. Không đặt lại hạn mức theo từng khóa.

- Chọn bí danh nội bộ `VETRA_CONTEXT_PROJECT` cho cùng dự án. Không dùng khóa hay đuôi khóa làm bí danh. Truyền riêng bằng chứng kiểm gói như khi chạy. Lấy số đã dùng của đúng hai model. Studio tính cả lưu lượng ngoài bộ thử. Khi chỉ có đỉnh trong khoảng chứa ngày đang xét, dùng đỉnh làm cận trên.
- Dùng `python -m scripts.vee_context.run reconcile-usage --run <tên> --anchor <calls_digest> --generation-used <đã-dùng> --embedding-used <đã-dùng> --previous-check <mốc-đã-kiểm>`. Lặp `--previous-check` cho từng mốc xác minh cũ của cùng dự án. Lệnh không gửi dữ liệu. Sổ chặn số thấp hơn lượt đã đối chiếu, thiếu biên nhận, dữ liệu còn đang xử lý, sai ngày, hết hạn hoặc bị dừng.
- Chỉ được ghi một lần trong ngày. Bộ đếm cộng toàn bộ lượt mới sau mốc ghi, gồm cả lỗi. Đọc lại sau khi khởi động lại, dừng nếu khác dự án, bảo toàn giữ chỗ, số đã gửi và trần toàn đợt. Tiếp tục bằng `execute` như trên. Các lần đối soát chỉ chứa số đếm, dấu sổ và thời điểm, không lưu khóa.
- Bản [nâng cấp sổ](../../../../scripts/vee_context/quota-release.json) chấp nhận đúng cặp SHA mã trước và sau. Mã dựng đầu vào, kiểm quyền, sinh, thuật toán truy hồi, nhãn, tham số và bộ chấm được giữ nguyên. Xem dấu mã ban đầu ở `implementation` và dấu bộ chạy sau đối soát ở `quota.runner`. Không chuyển manifest cũ sang một bản thuật toán mới.

### Phạm vi đợt đầu

Mức chi trả 0 USD. G1 có 48 lượt, G2 và G4a tối đa 8 lượt mỗi loại, G3 tối đa 6 khi R4 xếp sai và G4b tối đa 4 khi đủ điều kiện. Giới hạn toàn đợt là 74 lượt sinh. Ưu tiên cặp trọn vẹn, đo riêng phần chưa chạy. K0, K1 và K2 cần 12, 22 và 12 vị trí, hai đoạn K1 giống nguyên mục K0 được dùng chung. Thêm 4 câu hiệu chỉnh, 4 Q0, 8 Q1, tối đa 8 Q2. Tổng tối đa 68 đầu vào nhúng khác nhau. Mỗi lần viết lại chỉ chọn một biến thể đã đăng ký. Các biến thể chưa được chọn không phát sinh lượt nhúng.

Đọc hai bảng điểm song song. Một bảng giữ mẫu số đã đăng ký, bảng kia chỉ so các cặp mà hai phương pháp cùng được đo đủ. Khi chưa có hai người chấm độc lập hoặc chưa đủ số mẫu, kết luận dừng ở mức thăm dò.
