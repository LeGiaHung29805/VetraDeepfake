import { useEffect, useRef } from 'react'
import './retention.css'

export type RetentionNotice = {
  policy_id: string
  policy_version: string
  notice_version: string
  synthetic_only: boolean
  media_ttl_s: number
  session_ttl_s: number
  case_ttl_s: number
  deletion_ttl_s: number
  backup_ttl_s: number
  receipt_ttl_s: number
}
export type CaseRetention = {
  policy_id: string
  policy_version: string
  notice_version: string
  accepted_at: string
  media_expires_at: string
  session_expires_at: string | null
  session_ttl_s: number
  case_expires_at: string
  media_available: boolean
}
export type DeletionReceipt = {
  event_id: string
  status: 'REQUESTED' | 'PURGING' | 'RETRY_WAIT' | 'BLOCKED' | 'VERIFIED' | 'ACCEPTED'
  vee_state?: string
  requested_at?: string
  deadline?: string
  updated_at?: string
  receipt_expires_at?: string
  backup_expires_at?: string
  online_verified_at?: string | null
  next_attempt_at?: string | null
  attempts?: number
  overdue?: boolean
  error_code?: string | null
}
const date = (value: string) => new Date(value).toLocaleString('vi-VN')
const hours = (value: number) => value / 3600
export function RetentionSummary({ notice }: { notice: RetentionNotice }) {
  return (
    <div className="retention-notice">
      <h2>Thời hạn lưu dữ liệu mẫu</h2>
      <p>
        Thông báo {notice.notice_version} · Chính sách {notice.policy_id}. Chỉ áp dụng cho video
        mẫu.
      </p>
      <ul>
        <li>
          Video và bản dẫn xuất: dọn sau xử lý, muộn nhất {hours(notice.media_ttl_s)} giờ từ khi
          tiếp nhận.
        </li>
        <li>Phiên xác minh: tối đa {hours(notice.session_ttl_s)} giờ từ khi mở phiên.</li>
        <li>
          Hồ sơ và tóm tắt: tối đa {hours(notice.case_ttl_s) / 24} ngày từ khi tiếp nhận. Thử lại
          không kéo dài hạn.
        </li>
        <li>
          Xóa khóa truy cập ngay; thời hạn dọn trực tuyến {hours(notice.deletion_ttl_s)} giờ. Bản
          sao lưu hết hạn chậm nhất sau {hours(notice.backup_ttl_s) / 24} ngày.
        </li>
      </ul>
      <p>
        Sau khi dọn video, bạn vẫn có thể đọc tóm tắt trong hạn hồ sơ. Xem tiến độ xóa bằng biên
        nhận trong Lịch sử. Quyền chia sẻ không kéo dài hạn lưu.
      </p>
    </div>
  )
}
export function RetentionDialog({
  notice,
  busy,
  confirm,
  close,
}: {
  notice: RetentionNotice
  busy: boolean
  confirm: () => void
  close: () => void
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    dialog.current?.showModal()
    return () => dialog.current?.close()
  }, [])
  return (
    <dialog
      className="service-confirm"
      ref={dialog}
      aria-label="Thời hạn lưu trước khi gửi"
      onCancel={close}
    >
      <RetentionSummary notice={notice} />
      <button className="primary" disabled={busy} onClick={confirm}>
        Đã xem hạn lưu, gửi mẫu
      </button>
      <button className="secondary" disabled={busy} onClick={close}>
        Hủy gửi
      </button>
    </dialog>
  )
}
export function RetentionDetails({ value }: { value: CaseRetention }) {
  return (
    <details className="retention-details">
      <summary>Thời hạn lưu của hồ sơ</summary>
      <p>
        Tiếp nhận: {date(value.accepted_at)} · {value.notice_version}
      </p>
      <p>
        Hạn video: {date(value.media_expires_at)}.{' '}
        {value.media_available
          ? 'Video trên máy chủ còn khả dụng.'
          : 'Video trên máy chủ đã dọn hoặc không còn khả dụng.'}
      </p>
      <p>
        {value.session_expires_at
          ? 'Hạn phiên xác minh: ' + date(value.session_expires_at)
          : 'Phiên xác minh có hạn tối đa ' +
            hours(value.session_ttl_s) +
            ' giờ từ lúc mở, trong hạn hồ sơ.'}
      </p>
      <p>Hạn hồ sơ và tóm tắt: {date(value.case_expires_at)}.</p>
    </details>
  )
}
export function DeletionStatus({
  value,
  refresh,
}: {
  value: DeletionReceipt
  refresh: () => void
}) {
  const title =
    value.status === 'VERIFIED'
      ? 'Đã kiểm chứng dọn dữ liệu trực tuyến.'
      : value.status === 'BLOCKED'
        ? 'Việc dọn đang bị chặn, cần vận hành xử lý.'
        : value.status === 'RETRY_WAIT'
          ? 'Kho chưa sẵn sàng; hệ thống đang chờ thử dọn lại.'
          : 'Đã nhận yêu cầu xóa; dữ liệu đã bị khóa truy cập, chưa xác nhận dọn xong.'
  return (
    <section className="panel block" aria-label="Tiến độ xóa" role="status">
      <h2>Tiến độ xóa hồ sơ</h2>
      <p>{title}</p>
      <p>Mã biên nhận: {value.event_id}</p>
      {value.deadline && <p>Hạn dọn trực tuyến: {date(value.deadline)}.</p>}
      {value.overdue && <p role="alert">Đã quá hạn dọn. Dữ liệu tiếp tục bị khóa truy cập.</p>}
      {value.online_verified_at && <p>Đối soát trực tuyến lúc {date(value.online_verified_at)}.</p>}
      {value.backup_expires_at && (
        <p>
          Hạn bản sao lưu cuối: {date(value.backup_expires_at)}. Xác nhận dọn trực tuyến chưa đồng
          nghĩa bản sao lưu đã hết hạn.
        </p>
      )}
      {value.receipt_expires_at && <p>Tra cứu biên nhận đến {date(value.receipt_expires_at)}.</p>}
      <button className="link" onClick={refresh}>
        Kiểm tra tiến độ xóa
      </button>
    </section>
  )
}
