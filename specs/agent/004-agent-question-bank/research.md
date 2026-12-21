# 004 · Căn cứ quyết định

[Hồ sơ duyệt](../README.md) · [Đặc tả](spec.md) · [Dữ liệu](data-model.md) · [Kế hoạch](plan.md) · [Công việc](tasks.md) · [Ca duyệt](quickstart.md) · [M004](../metrics.md#m004) · [Đọc 18 câu nền](catalog44.md)

QB-A dùng ba nhãn nên thiếu chi tiết. QB-B cho lựa chọn theo ý nhưng còn yêu cầu suy đoán lồng tiếng và bản đăng đầu. QB-C ưu tiên thông tin người xem trực tiếp biết. Theo dõi cả tỷ lệ không biết và bỏ sót.

[Căn cứ tham khảo và giới hạn](../sources.md) · [So sánh và điều kiện duyệt](../review.md)

## Đối chiếu 36 câu của FIN-19

Bản nội bộ `question_bank_v0.5_draft.json` mang phiên bản `qb-v0.5.2-draft-review` có 36 câu và 180 lựa chọn. Đây là tài liệu so sánh đang soạn, không phải tập nhãn đúng. Mỗi mã xuất hiện một lần để kiểm tra phạm vi. Bảng chỉ ghi phần ý nghĩa có thể dùng lại.

| Mã FIN-19 | Vee | Quyết định |
|---|---|---|
| `qb_ctx_purpose_01` | Q17, Q19 | Chỉ giữ mục đích khoản phí hoặc mã QR khi có lời yêu cầu cụ thể. |
| `qb_ctx_relationship_01` | Q16 | Chỉ cần vai trò tự nhận. |
| `qb_ctx_channel_01` | Q05 | Hỏi kênh nhận ngoài video khi chưa biết. |
| `qb_ctx_initiator_01` | Q12 | Đổi trọng tâm sang ai được yêu cầu làm gì. Không điều tra ai chủ động liên hệ. |
| `qb_r06_secret_request_01` | Q01 | Hỏi cách dùng mã. Không hỏi giá trị. |
| `qb_r16_remote_access_01` | Q15 | Phân biệt quyền xem và điều khiển. |
| `qb_r16_unverified_app_01`, `qb_r20_spoofed_portal_01`, `qb_r20_official_channel_claim_01` | Q14, Q10 | Ghi thao tác được đề nghị và kênh kiểm tra. Không nhờ người dùng phán xét ứng dụng hay trang giả. |
| `qb_r01_pressure_01`, `qb_r01_pressure_02`, `qb_r01_deadline_basis_01`, `qb_r02_verification_blocked_01`, `qb_r02_privacy_context_01` | Q03, Q10 | Tách thúc ép khỏi hạn bình thường. Không quy chụp riêng tư hoặc chưa liên hệ được. |
| `qb_r03_impersonation_signal_01`, `qb_r03_transfer_demand_01`, `qb_r03_self_id_only_01`, `qb_r05_suspicious_request_01`, `qb_r05_verification_attempt_01` | Q05, Q13, Q16, Q09, Q10 | Tách nguồn, lời nhờ trả tiền, quan hệ tự nhận và kiểm tra độc lập. |
| `qb_r04_pay_to_unlock_01`, `qb_r04_legitimate_fee_01` | Q02, Q17 | Phân biệt phí khôi phục tài khoản với khoản đòi tiền đã mất. |
| `qb_r07_return_claim_01`, `qb_r07_return_claim_02`, `qb_r07_transfer_prompt_01`, `qb_r07_risk_disclosure_01` | Q13 một phần | Chỉ làm rõ có đề nghị thanh toán. Bỏ phân loại đầu tư, lãi suất và khẩu vị rủi ro. |
| `qb_r08_redirection_01`, `qb_r08_update_basis_01` | Q04, Q09, Q10 | Đổi người nhận hay thay đổi thỏa thuận. Không thu số tài khoản. |
| `qb_r10_mistaken_claim_01`, `qb_r10_refund_dest_01`, `qb_r10_bank_reversal_claim_01` | Ngoài phạm vi | Không xử lý quy trình hoàn trả giao dịch chuyển nhầm. |
| `qb_r21_advance_deposit_01`, `qb_r21_commercial_signals_01`, `qb_r21_merchant_check_01` | Q19, Q10 một phần | Chỉ giữ hoàn cảnh thanh toán tại điểm bán và cách xác minh. Bỏ nghiệp vụ đặt phòng. |
| `qb_r22_remediation_claim_01`, `qb_r22_split_claim_01`, `qb_r22_amount_change_01` | Q17, Q09 một phần | Chỉ dùng nếu khoản phí hoặc thỏa thuận có liên quan. Không đánh giá khoản vay, số tiền hoặc lịch chia nhỏ. |

Q07, Q08 và Q18 phục vụ kiểm chứng video. Q11 dành cho người chủ động tìm hỗ trợ. Không lấy số lượng câu của FIN-19 làm chỉ tiêu. Các phiên bản có thể dùng chung nguyên tắc thiết kế nhưng không dùng chung điểm đánh giá.

## Căn cứ biên soạn

| Nguồn | Áp dụng trong QB-C.2 | Giới hạn |
|---|---|---|
| [GOV.UK Design System](https://design-system.service.gov.uk/patterns/question-pages/) | Hỏi từng ý, giải thích lý do và tận dụng thông tin đã cung cấp. | Mức trần ba câu là lựa chọn của dự án. |
| [UK Government Analysis Function](https://analysisfunction.civilservice.gov.uk/policy-store/questionnaire-design-guidance/) và [Pew Research Center](https://www.pewresearch.org/writing-survey-questions/) | Viết trung tính, tách lựa chọn chồng lấn, thử cách hiểu và ảnh hưởng của thứ tự. | Chưa có dữ liệu thử tiếng Việt. |
| [Công an Vĩnh Long](https://congan.vinhlong.gov.vn/canh-bao-phuong-thuc-thu-doan-cua-toi-pham/canh-giac-thu-doan-chiem-doat-tai-khoan-mang-xa-hoi-gia-mao-nguoi-than-de-lua-dao-7537.html) và [FTC](https://consumer.ftc.gov/consumer-alerts/2023/03/scammers-use-ai-enhance-their-family-emergency-schemes) | Q12, Q13, Q16 tách người nhận, yêu cầu thanh toán và quan hệ tự nhận. | Giọng quen hoặc tên trùng không xác minh danh tính. |
| [Báo Chính phủ](https://baochinhphu.vn/canh-bao-cuoc-goi-gia-danh-cong-an-huong-dan-kich-hoat-tai-khoan-vneid-10223100617184122.htm) và [Google](https://support.google.com/android/answer/9457058?hl=vi) | Q14 hỏi lời đề nghị mở liên kết hoặc cài ứng dụng. | Không bảo người xem thử cài. |
| [VTV](https://vtv.vn/canh-giac-chieu-tro-lua-dao-hoan-tien-dich-vu-qua-chia-se-man-hinh-dien-thoai-100260719162838747.htm) và [FTC](https://consumer.ftc.gov/articles/how-spot-avoid-and-report-tech-support-scams) | Q15 phân biệt chia sẻ màn hình và quyền điều khiển. | Chưa biết người xem đã cấp quyền chưa. |
| [VTV](https://vtv.vn/canh-giac-thu-doan-gia-danh-can-bo-cong-an-luat-su-ho-tro-lay-lai-tien-bi-lua-dao-100260423221108059.htm) và [FTC](https://consumer.ftc.gov/articles/refund-and-recovery-scams) | Q17 tách khoản phí mới với khoản đã mất. | Không suy gian lận chỉ vì thu phí. |
| [AFP Fact Check](https://factcheck.afp.com/doc.afp.com.36RH9NV) | Q18 tách khác biệt lời nói, đoạn trích và chú thích ở hai bản đã xem. | Không yêu cầu xác định bản gốc hay kết luận deepfake. |
| [Công an Đại Phước](https://daiphuoc.dongnai.gov.vn/vi/news/an-ninh-quoc-phong/cong-an-xa-dai-phuoc-canh-bao-thu-doan-dan-de-ma-qr-thanh-toan-gia-mao-tai-quan-an-cua-hang-bai-giu-xe-1920.html) và [VietnamPlus](https://www.vietnamplus.vn/canh-giac-voi-thu-doan-muon-danh-nhan-vien-ngan-hang-va-gia-mao-qr-code-post918736.vnp) | Q19 phân biệt mã tại quầy với mã nhận từ xa hoặc mã chỉ để xem thông tin. | Không tự mở mã, không hỏi chỉ vì phát hiện hình QR. |

Nguồn cung cấp tình huống và phương pháp. Câu tiếng Việt, thứ tự, cờ và ngưỡng là đề xuất nội bộ. Duyệt lại khi thay đổi mục đích sử dụng hoặc khi bằng chứng bị rút. Dữ liệu từ người xem chỉ có hiệu lực trong hồ sơ của họ.
