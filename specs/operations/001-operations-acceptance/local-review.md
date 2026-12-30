# Operations 001 · Nghiệm thu cục bộ trước thí điểm

[D10 · CI và biên bản kiểm riêng trên máy đo](vee-ci.md) · Đã duyệt cùng OR-T1–OR-T4.

[Phiếu D07](../../agent/review-vee-v2.md) · [Phạm vi gốc](spec.md) · [P95 đã đo trước AUTO_MISS](../../../reports/vee-pause-stability.md) · [Cách chạy đối chứng cũ](../../agent/008-vee-monitoring/quickstart.md#kiểm-độ-ổn-định-m11-sau-t023)

**Đã duyệt kế hoạch đo ngày 27/12/2026.** Chỉ mô tả thử nghiệm localhost. Không triển khai dịch vụ, không thay gói mô hình, không mở quyền promotion. Phần phụ thuộc mô hình thật, kiểm chứng độc lập và môi trường ngoài localhost nằm ngoài kết luận. Không đóng toàn bộ T001–T004 từ bằng chứng cục bộ.

## OPS-L1 · Điều kiện bắt đầu

- Khóa commit, phiên bản hợp đồng và DB, dữ kiện, luật, KB, cờ, máy, số lõi, RAM, cấu hình kết nối, giới hạn hàng đợi, thời hạn lease, số lần retry, thời gian chờ và tải nền. Ghi giá trị thực vào biên bản trước chạy. Dùng cùng điều kiện cho đối chứng.
- Dùng schema riêng, tài khoản giả theo vai trò và dữ kiện có quyền. Không chạy hai bộ khởi tạo schema đồng thời. Chỉ tiêm lỗi cho ứng dụng và worker của lượt thử. Không dừng DB dùng chung. Không truy cập mạng ngoài. Có kiểm tra hết quyền, xóa và thu hồi trên tab đang mở.
- Chụp số nền trước và sau lượt chạy. Đồng hồ đơn điệu cho thời lượng từng tiến trình, thời gian UTC có nguồn cho mốc liên tiến trình. Nếu không đối chiếu đồng hồ được thì báo thiếu. Không trừ thời gian người dùng ước đoán khỏi số backend.

## OPS-L2 · Đo thời gian và tải

**Đối chứng bắt buộc của OR-T4** · Cùng đầu vào và quyền, mỗi nhánh dùng hồ sơ riêng. So V2 với AUTO_MISS ở hành động đầu và nhóm PAUSE trước. Tách thời gian từ nhận xong upload đến hướng dẫn đầu, từ lệnh đến hướng dẫn mới, từ nhận yêu cầu tới phần thân ASGI đầu tiên, từ giữ lượt tới kết quả và từ lúc người dùng bấm tới lúc thấy chữ. Không dùng P95 ASGI thay toàn bộ hành trình. Ghi riêng thời gian chờ người dùng.

1. Chạy lại M11 bốn cấu hình cũ theo đúng quy trình đã công bố. Bổ sung phép so V2 với AUTO_MISS riêng, giữ cùng Shadow và quan sát ở hai nhánh. Thử cả mở kết nối mới và tái sử dụng. Không suy kết quả của AUTO_MISS từ bốn phép so cũ.
2. Mỗi phép so tuần tự đề nghị ba vòng, mỗi vòng năm cặp làm nóng rồi 160 cặp đảo thứ tự. Ghi mã nhóm, lần chạy trước, số lấy kết nối và thời gian từng nhánh. Tính P50/P95 theo hạng làm tròn lên trên từng nhánh, không cộng phân vị. Mức tăng bằng 100 × (P95 bật − P95 đối chứng) / P95 đối chứng. Đối chứng thiếu hoặc bằng 0 thì không kết luận.
3. Ngưỡng OR áp cho P95 hành động đầu và PAUSE tăng tối đa 10% từng phép so. Tính Shadow riêng P95 ≤ 50 ms. EXPLAIN từ giữ lượt P95 ≤ 3 giây, không nhận kết quả tại hoặc sau hạn. Báo tỷ lệ timeout và chưa có kết quả riêng, không loại phản hồi lỗi khỏi báo cáo. Giữ mọi vòng vượt, không chọn lại vòng đẹp.
4. **Đề xuất riêng cho tải đồng thời** · Hai và bốn worker xử lý hàng đợi, giữ cố định số tiến trình HTTP và số client. Mỗi cấu hình ba vòng, luân phiên thứ tự 2/4, mỗi vòng bốn client độc lập, mỗi client chạy một lượt làm nóng và mười lượt đủ A1–F4 trừ ca chỉ ở tầng luật. Chỉ đưa ca đã chứng minh đi được qua phiên vào danh sách khóa chung. Nếu đủ 22 ca thì có 880 hồ sơ tính giờ mỗi vòng mỗi cấu hình. Ghi số thật và danh sách không tham gia, không so hai vòng khác tập. Không coi bốn worker là bốn client.
5. Cùng nhịp gửi trên hai nhánh, ghi cả số thực gửi, số nhận, hoàn tất, chờ, lỗi và hủy. Báo thông lượng hoàn tất trên giây, hàng đợi cực đại, thời gian đợi worker, P50/P95/P99 theo loại hành động, số phiên đang chờ khi ngừng gửi và thời gian rút hết hàng. Tách pha tiêm lỗi khỏi pha bình thường. Không đặt mục tiêu thông lượng sản xuất khi chưa có yêu cầu tải. Báo chênh giữa hai và bốn worker, không áp ngưỡng 10% cho phép so khác số worker.

## OPS-L3 · Ma trận lỗi phải diễn tập

| Ca | Điểm tiêm lỗi | Quan sát và điều kiện đạt |
|---|---|---|
| L01 | Hai tab cùng phiên bản, lặp lại sau mất phản hồi | Một ghi thành công. Cùng ý định nhận biên nhận, khác ý định xung đột. Một chốt logic, không trùng lượt |
| L02 | Kho chậm, bị rút, lỗi đọc và hết hạn trước khi gửi | PAUSE không chờ, không gán NO_CARD sai, không xuất hiện chữ bị rút |
| L03 | DB không mở được, trạng thái phục hồi khóa, lỗi commit | Từ chối an toàn, không báo thành công giả hoặc phát việc nền. Sau phục hồi, kiểm lại bằng đọc và gửi lặp cùng ý định |
| L04 | Worker dừng sau nhận job và trước ghi kết quả | Quan sát heartbeat, lease và retry theo quy định hiện hành. Chỉ một kết quả hợp lệ. Worker cũ không ghi đè sau mất quyền |
| L05 | Hai tiến trình giao, chết sau RESERVED hoặc sau DISPATCHED | Đếm riêng quyền giao và lượt thực giao. Không retry EXPLAIN khi không biết kết quả. Đóng dự phòng hoặc báo quá hạn có lý do |
| L06 | Kết quả trước hạn, đúng hạn, trễ, lặp, đảo thứ tự với sửa/rút | Tại hoặc sau hạn bị loại. Không thay hướng dẫn mới, không khôi phục chữ cũ, không mở ngân sách |
| L07 | Mất nguồn quan sát, nguồn Shadow hoặc nguồn trace bị giới hạn | Đánh dấu thiếu/partial đúng nguồn và thời điểm. Không biến thiếu thành 0. Không thay số chốt đã có chứng cứ |
| L08 | Tắt AUTO_MISS trong khi chờ, đọc lại phiên cũ, bật lại | Không tự gửi lại, không chuyển pilot sang FLEX. V2 đọc được khi bộ cơ sở hợp lệ |
| L09 | Mất quyền giữa các bước, xóa hồ sơ, đổi tài khoản | Ẩn nội dung phụ thuộc, kiểm tab cũ, GET, replay, operator, cache và kết quả muộn. Không trả dữ liệu ngoài quyền |
| L10 | Đọc dashboard liên tục và khi lỗi tạm thời | Không ghi nghiệp vụ, không nhân đôi bộ đếm, không dùng phản hồi cũ ghi đè bộ lọc mới. Phục hồi đọc được sau lỗi |

**Dừng ngay** nếu lộ dữ liệu, sai quyền, đổi P1 do đối thoại, phát sinh cuộc gọi ngoài, giao trùng hoặc tác động môi trường dùng chung. Giữ bằng chứng đã lược, cô lập lượt chạy, không tự đặt lại ngân sách.

## OPS-L4 · Biên bản và giới hạn kết luận

T001 đối chiếu trace với bản ghim và phát lại. T002 đối soát từng loại số đếm theo cửa sổ, thiết bị và tải. T003 lập bảng 26 thao tác theo hợp đồng gốc cùng các luồng 01/02/03/10/14, quyền quản trị, thiếu kênh, xóa và kiểm đường lỗi. Mỗi dòng cần mã yêu cầu, vai trò, dữ liệu, trạng thái mong đợi/thực tế, phiên bản, bằng chứng và kết luận. Ghi riêng các thao tác mở rộng của Vee. Giữ 503 MODEL_PROMOTION_NOT_ENABLED theo hợp đồng hiện tại, không tính là đổi mô hình thành công.

T004 tách kết luận local với G2/G5 và bằng chứng độc lập. Sau chạy mới lập reports/acceptance.md, ghi cả sai lệch, ca chưa chạy và điều kiện chạy lại. Chỉ kết luận trong phạm vi đã đo. Đề nghị giữ cấu hình đã kiểm nếu có vi phạm hoặc không đủ mẫu. Không có quyết định phát hành trong tài liệu này.
