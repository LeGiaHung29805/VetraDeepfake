// VETRA Vee kit v1.0. Presentation only. No risk scores or inference events.
export const veeStates = {
  WELCOME: { pose: 'ready', animation: 'breathe', severity: 'info', title: 'Chào mừng đến VETRA' },
  READY: { pose: 'ready', animation: 'blink', severity: 'info', title: 'Sẵn sàng kiểm tra' },
  RECEIVE: { pose: 'receive', animation: 'nod', severity: 'info', title: 'Đã nhận yêu cầu' },
  VALIDATING: {
    pose: 'inspect_visual',
    animation: 'subtle-bob',
    severity: 'progress',
    title: 'Kiểm tra tệp',
  },
  QUEUED: {
    pose: 'wait',
    animation: 'breathe',
    severity: 'progress',
    title: 'Đang trong hàng đợi',
  },
  WAITING: { pose: 'wait', animation: 'blink', severity: 'progress', title: 'Đang chờ xử lý' },
  EXTRACTING: {
    pose: 'receive',
    animation: 'subtle-bob',
    severity: 'progress',
    title: 'Tách các kênh dữ liệu',
  },
  ANALYZING_VIDEO: {
    pose: 'inspect_visual',
    animation: 'look',
    severity: 'progress',
    title: 'Kiểm tra hình ảnh',
  },
  ANALYZING_AUDIO: {
    pose: 'inspect_audio',
    animation: 'listen',
    severity: 'progress',
    title: 'Kiểm tra âm thanh',
  },
  ANALYZING_SYNC: {
    pose: 'compare',
    animation: 'look',
    severity: 'progress',
    title: 'Đối chiếu hình và tiếng',
  },
  FUSING: {
    pose: 'compare',
    animation: 'blink',
    severity: 'progress',
    title: 'Kết hợp các tín hiệu',
  },
  PARTIAL_VISUAL: {
    pose: 'inspect_visual',
    animation: 'look',
    severity: 'caution',
    title: 'Chỉ đánh giá hình ảnh',
  },
  PARTIAL_AUDIO: {
    pose: 'inspect_audio',
    animation: 'listen',
    severity: 'caution',
    title: 'Chỉ đánh giá âm thanh',
  },
  AWAITING_RESULT: {
    pose: 'wait',
    animation: 'breathe',
    severity: 'progress',
    title: 'Đang tổng hợp kết quả',
  },
  RESULT_AVAILABLE: {
    pose: 'acknowledge',
    animation: 'nod',
    severity: 'info',
    title: 'Đã có kết quả phân tích',
  },
  EXPLAIN_EVIDENCE: {
    pose: 'explain',
    animation: 'point',
    severity: 'info',
    title: 'Giải thích bằng chứng',
  },
  ASK_CONTEXT: {
    pose: 'ask',
    animation: 'head-tilt',
    severity: 'info',
    title: 'Cần hỏi thêm một điều',
  },
  CONTEXT_ACK: {
    pose: 'acknowledge',
    animation: 'nod',
    severity: 'info',
    title: 'Đã ghi nhận câu trả lời',
  },
  RECOMPUTE_ADVICE: {
    pose: 'compare',
    animation: 'look',
    severity: 'progress',
    title: 'Đang cập nhật hướng dẫn',
  },
  EVIDENCE_UNAVAILABLE: {
    pose: 'uncertain',
    animation: 'still',
    severity: 'caution',
    title: 'Chưa xem được một phần căn cứ',
  },
  ABSTAIN: {
    pose: 'uncertain',
    animation: 'still',
    severity: 'caution',
    title: 'Chưa đủ cơ sở kết luận',
  },
  VERIFY: { pose: 'ask', animation: 'head-tilt', severity: 'caution', title: 'Nên xác minh thêm' },
  PAUSE: {
    pose: 'pause',
    animation: 'steady-open-paw',
    severity: 'warning',
    title: 'Nên tạm dừng làm theo yêu cầu',
  },
  NO_MATCH: {
    pose: 'acknowledge',
    animation: 'nod',
    severity: 'neutral',
    title: 'Chưa thấy mẫu yêu cầu nguy hiểm',
  },
  WARNING_REVOKED: {
    pose: 'uncertain',
    animation: 'still',
    severity: 'caution',
    title: 'Hướng dẫn nguồn đã thay đổi',
  },
  CONTENT_UNTRUSTED: {
    pose: 'pause',
    animation: 'steady-open-paw',
    severity: 'caution',
    title: 'Không thể xác minh nội dung nguồn',
  },
  INCONCLUSIVE: {
    pose: 'uncertain',
    animation: 'still',
    severity: 'caution',
    title: 'Kết quả chưa phân định rõ',
  },
  UPLOAD_ERROR: {
    pose: 'recover',
    animation: 'invite',
    severity: 'error',
    title: 'Không tải được nội dung',
  },
  DECODE_ERROR: {
    pose: 'recover',
    animation: 'invite',
    severity: 'error',
    title: 'Không đọc được tệp',
  },
  SERVICE_BUSY: {
    pose: 'wait',
    animation: 'breathe',
    severity: 'error',
    title: 'Dịch vụ đang bận',
  },
  NETWORK_OFFLINE: {
    pose: 'recover',
    animation: 'invite',
    severity: 'error',
    title: 'Mất kết nối',
  },
  CANCELLED: { pose: 'acknowledge', animation: 'nod', severity: 'neutral', title: 'Đã hủy tác vụ' },
  STALE_RESPONSE: {
    pose: 'uncertain',
    animation: 'still',
    severity: 'caution',
    title: 'Kết quả không còn hiệu lực',
  },
  DELETION_PENDING: {
    pose: 'wait',
    animation: 'breathe',
    severity: 'progress',
    title: 'Đang yêu cầu xóa dữ liệu',
  },
  DELETION_DONE: {
    pose: 'acknowledge',
    animation: 'nod',
    severity: 'neutral',
    title: 'Đã xác nhận xóa dữ liệu',
  },
  KN_UPDATED: {
    pose: 'explain',
    animation: 'point',
    severity: 'info',
    title: 'Tri thức hướng dẫn đã cập nhật',
  },
} as const
export type VeeState = keyof typeof veeStates
export function resultState(action: string | undefined): VeeState {
  switch (action) {
    case 'PAUSE':
    case 'VERIFY':
    case 'NO_MATCH':
      return action
    default:
      return 'INCONCLUSIVE'
  }
}

export function knownVeeState(value: unknown): VeeState | undefined {
  return typeof value === 'string' && Object.hasOwn(veeStates, value)
    ? (value as VeeState)
    : undefined
}

export function serviceErrorState(status?: number, code?: string, uploading = false): VeeState {
  if (status === undefined) return 'NETWORK_OFFLINE'
  if (code === 'INVALID_MEDIA' || code === 'DECODE_FAILED') return 'DECODE_ERROR'
  if (status === 429 || status >= 500) return 'SERVICE_BUSY'
  if (status === 409) return 'STALE_RESPONSE'
  return uploading ? 'UPLOAD_ERROR' : 'INCONCLUSIVE'
}
