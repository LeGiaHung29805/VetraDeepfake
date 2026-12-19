export { call, ApiError, type User } from '../../shared/api'
export const ownerPath = (rid: string) => '/api/v1/deepfake/assessments/' + rid + '/reviews'
export const adminPath = '/api/v1/admin'
export const states: Record<string, string> = {
  PENDING: 'Đang chờ chuyên viên',
  ASSIGNED: 'Chuyên viên đang xem',
  CLOSED: 'Đã có ý kiến',
  CANCELLED: 'Đã hủy yêu cầu',
}
export const outcomes: Record<string, string> = {
  AGREE: 'Đồng ý với kết quả',
  FLAG_ERROR: 'Cần kiểm tra sai lệch',
  INSUFFICIENT: 'Chưa đủ thông tin',
}
export const reasons: Record<string, string> = {
  VERIFY_SOURCE: 'Cần đối chiếu nguồn',
  MISSING_SIGNAL: 'Thiếu tín hiệu',
  WRONG_CONTEXT: 'Ngữ cảnh chưa phù hợp',
  SECRET_REQUEST: 'Có yêu cầu mã bí mật',
  PAYMENT_REQUEST: 'Có yêu cầu thanh toán',
}
export type ReviewRow = {
  review_id: string
  revision: number
  state: string
  version: number
  created_at: string
}
export type Review = ReviewRow & {
  closed_at: string | null
  cancel_reason: string | null
  outcome: { outcome: string; reason: string; resolved_at: string } | null
}
export type ReviewHistory = {
  items: Review[]
  truncated: boolean
  revision: number | null
  session_version: number | null
  eligibility: {
    can_request: boolean
    reason: string
    sources: { chat: boolean; media: boolean }
  }
}
export type Queue = { items: ReviewRow[]; truncated: boolean }
export type Conversation = {
  question_bank_version: string
  review_id: string
  revision: number
  version: number
  items: {
    question_id: string | null
    question: string
    fact_code: string
    value: string
  }[]
}
