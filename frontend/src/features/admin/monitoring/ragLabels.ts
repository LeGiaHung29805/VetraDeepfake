export const ragPhase: Record<string, string> = {
  GATE: 'Kiểm tra điều kiện',
  EMBED: 'Nhúng câu hỏi',
  DENSE: 'Truy hồi Dense',
  SELECT: 'Chọn nguồn',
  EVIDENCE: 'Kiểm tra căn cứ',
  RESPONSE: 'Phản hồi máy chủ',
}

export const ragProgress = {
  NOT_STARTED: 'Chưa bắt đầu', PREPARING: 'Đang chuẩn bị', DONE: 'Đã chia sẻ',
}

export const ragReason: Record<string, string> = {
  NOT_MEASURED: 'Chưa ghi nhận lý do',
  RAG_ALLOWED: 'Đã kiểm tra quyền và giai đoạn',
  RAG_DISABLED: 'Tra cứu đang tắt',
  RAG_PROGRESS: 'Chưa xác nhận đủ dữ kiện Q15 và Q11',
  RAG_SCOPE: 'Khác thao tác chia sẻ màn hình',
  RAG_RELEASE: 'Câu hỏi hoặc bản phát hành không còn khả dụng',
  RAG_QUERY: 'Câu ngoài danh sách đã duyệt',
  RAG_BUSY: 'Một lượt tra cứu đang chạy',
  RAG_REPLAY: 'Chặn yêu cầu trùng',
  RAG_INDEX: 'Chỉ mục chưa sẵn sàng',
  RAG_RETRIEVED: 'Đã xếp hạng thẻ đúng giai đoạn',
  RAG_GROUNDED: 'Mọi ý đều có căn cứ',
  RAG_RETURNED: 'Trả lời kèm trích dẫn',
  RAG_ABSTAIN: 'Từ chối vì thiếu căn cứ',
  RAG_FALLBACK: 'Giữ hướng dẫn của Vee',
  RAG_RATE_LIMIT: 'Gemini giới hạn lượt gọi',
  RAG_BUDGET: 'Dừng theo hạn mức của lô',
  RAG_PROVIDER: 'Lỗi dịch vụ tra cứu',
  RAG_MALFORMED: 'Phản hồi không hợp lệ',
  RAG_UNSUPPORTED: 'Yêu cầu nằm ngoài phạm vi thẻ',
  RAG_PARTIAL: 'Thiếu nguồn cho một phần câu hỏi',
  RAG_WRONG_STAGE: 'Vee nhận thấy giai đoạn không khớp',
  RAG_NO_SUPPORT: 'Không đủ căn cứ',
  RAG_WEAK: 'Kết quả truy hồi chưa đủ tin cậy',
  RAG_CHANGE: 'Thao tác ngoài phạm vi tra cứu',
  RAG_UNBOUND: 'Chưa xác định đủ đối tượng được hỏi',
  RAG_MODEL_ABSTAIN: 'Bộ chọn không tìm thấy nguồn',
  RAG_LATE: 'Bỏ kết quả đến muộn',
}

export function ragAmount(units: number) {
  return (units / 10_000_000).toLocaleString('vi-VN', {
    minimumFractionDigits: 2, maximumFractionDigits: 7,
  }) + ' USD'
}
