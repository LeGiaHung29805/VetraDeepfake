# Vee · Đối chiếu 36 trạng thái với luồng dịch vụ

## Hợp đồng trình bày

Các trường trình bày dưới đây thuộc phản hồi của ứng dụng có tiền tố `/web`. API bearer ENG03 giữ schema cũ.

`GET /jobs/{request_id}` trả thêm `vee_state` dựa trên vòng đời phân tích và kết quả kỹ thuật đã lưu. `GET /verify/sessions/{session_id}/context` trả thêm `vee_state` dựa trên câu hỏi, đề xuất đang chờ và cảnh báo có căn cứ. Sau khi chốt, báo cáo có `vee_result_state` dựa trên hành động đã ghi. `knowledge_update_available` chỉ báo phiên bản hiện hành đã thay đổi so với phiên bản ghim lúc nhận hồ sơ.

`DELETE /jobs/{request_id}` trả mã biên nhận và trạng thái đã tiếp nhận. Chủ hồ sơ dùng `GET /deletions/{event_id}` để kiểm tra tiến độ trong bảy ngày. Chỉ biên nhận `VERIFIED` hiển thị đã xác nhận xóa. Trang lịch sử theo dõi biên nhận trong phiên trang hiện tại. Yêu cầu bị chặn có thông báo riêng.

Ứng dụng giữ ưu tiên cho cảnh báo và kết quả hiện hành. Cách vẽ Vee và thao tác đổi tab bằng chứng không thay đổi P1, quyết định hoặc dữ kiện.

## Đối chiếu từng trạng thái

| Trạng thái | Nguồn hiển thị |
|---|---|
| WELCOME | Trang xem thử. Luồng dịch vụ vào thẳng danh sách tình huống. |
| READY | Khung xác minh sẵn sàng khi chưa có dữ liệu trình bày mới. |
| RECEIVE | Trình duyệt nhận lựa chọn video mẫu. |
| VALIDATING | Đang gửi video và chờ kết quả kiểm tra đầu vào. |
| QUEUED | Hồ sơ đang trong hàng đợi. |
| WAITING | Người dùng đang nhập hoặc chờ phiên xác minh. |
| EXTRACTING | Worker đang chạy bước giải mã. |
| ANALYZING_VIDEO | Trang xem thử. Tư thế xem hình cũng dùng khi chọn tab bằng chứng. |
| ANALYZING_AUDIO | Trang xem thử. Tư thế nghe cũng dùng khi chọn tab bằng chứng. |
| ANALYZING_SYNC | Trang xem thử. Tư thế đối chiếu cũng dùng khi chọn tab bằng chứng. |
| FUSING | Trang xem thử. Pipeline hiện chưa công bố bước hợp nhất. |
| PARTIAL_VISUAL | Kết quả kỹ thuật B1 đã lưu. Worker mẫu hiện chưa sinh B1. |
| PARTIAL_AUDIO | Kết quả kỹ thuật B2 đã lưu. Worker mẫu hiện chưa sinh B2. |
| AWAITING_RESULT | Trang xem thử. Worker hiện ghi kết quả ngay sau bước xử lý. |
| RESULT_AVAILABLE | Đã có kết quả kỹ thuật hoặc đã chốt phiên xác minh. |
| EXPLAIN_EVIDENCE | Phiên ở bước rà soát dữ kiện. |
| ASK_CONTEXT | Backend còn câu hỏi cần trả lời. |
| CONTEXT_ACK | Backend đã nhận và trả lại phiên sau khi chọn hoặc xác nhận câu trả lời. |
| RECOMPUTE_ADVICE | Chờ phản hồi khi chốt hoặc mở lại kết quả. |
| EVIDENCE_UNAVAILABLE | Không đọc được bản kê bằng chứng trong phiên xác minh. |
| ABSTAIN | Kết quả kỹ thuật lưu trạng thái ABSTAIN. |
| VERIFY | Chờ xác nhận đề xuất hoặc quyết định yêu cầu xác minh thêm. |
| PAUSE | Cảnh báo OTP trực tiếp có căn cứ hoặc quyết định PAUSE đã chốt. |
| NO_MATCH | Quyết định NO_MATCH đã chốt. |
| WARNING_REVOKED | Trang xem thử. Cần căn cứ liên kết cảnh báo đã hiển thị với lệnh thu hồi. |
| CONTENT_UNTRUSTED | Trang xem thử. Cần tín hiệu xác thực nguồn nội dung đủ rõ. |
| INCONCLUSIVE | Kết quả không đủ dữ kiện, lỗi xử lý chung hoặc phản hồi không có ánh xạ cụ thể. |
| UPLOAD_ERROR | Yêu cầu gửi video bị từ chối ở bước tiếp nhận. |
| DECODE_ERROR | Video bị lỗi khi kiểm tra đầu vào hoặc worker giải mã. |
| SERVICE_BUSY | Hàng đợi đầy, lỗi máy chủ hoặc tác vụ quá hạn. |
| NETWORK_OFFLINE | Trình duyệt chưa nhận được phản hồi từ máy chủ. |
| CANCELLED | Backend xác nhận đã dừng tác vụ đang chờ hoặc đang chạy. Trang lịch sử hiển thị trong thời gian chờ bước xóa. |
| STALE_RESPONSE | Phiên hết hạn hoặc phiên bản đổi trong lúc thao tác. |
| DELETION_PENDING | Đã gửi yêu cầu hoặc biên nhận chưa VERIFIED. |
| DELETION_DONE | Biên nhận VERIFIED. |
| KN_UPDATED | Thông báo kết quả khi bản hiện hành khác phiên bản ghim. |

Các trạng thái trong bảng được kiểm ở cấp phù hợp với nguồn sự kiện. Các mốc xử lý từng kênh cần được nối khi worker công bố tiến trình thật.
