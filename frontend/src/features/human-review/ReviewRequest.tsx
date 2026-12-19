import { useEffect, useRef, useState } from 'react'
import {
  call,
  ApiError,
  ownerPath,
  states,
  outcomes,
  reasons,
  type User,
  type ReviewHistory,
  type Review,
} from './api'
import './review.css'

const unavailable: Record<string, string> = {
  NOT_FINALIZED: 'Chốt hướng dẫn trước khi nhờ chuyên viên.',
  NO_VIEWABLE_SOURCE:
    'Cần bật quyền xem chat và có ít nhất một dữ kiện đã xác nhận. Video tại máy chưa dùng để xem từ xa.',
  ALREADY_REQUESTED: 'Bản chốt này đã có yêu cầu hoặc ý kiến chuyên viên.',
}

export function ReviewRequest({
  rid,
  user,
  version,
  grantsVersion,
}: {
  rid: string
  user: User
  version: number
  grantsVersion: number
}) {
  const [data, show] = useState<ReviewHistory>()
  const [busy, lock] = useState(false)
  const [message, notify] = useState('')
  const generation = useRef(0)
  const pending = useRef(new Map<string, string>())
  const abort = useRef<AbortController | null>(null)
  const path = ownerPath(rid)
  function clear() {
    generation.current++
    abort.current?.abort()
    show(undefined)
    lock(false)
  }
  async function run(command?: {
    method: string
    path: string
    body?: object
    headers?: Record<string, string>
  }) {
    abort.current?.abort()
    const controller = new AbortController()
    abort.current = controller
    const n = ++generation.current
    const valid = () => generation.current === n && !controller.signal.aborted
    lock(true)
    notify('')
    try {
      if (command) {
        const intent = JSON.stringify(command)
        const key = pending.current.get(intent) ?? crypto.randomUUID()
        pending.current.set(intent, key)
        await call(
          command.path,
          command.method,
          command.body,
          user,
          key,
          command.headers,
          controller.signal,
        )
        pending.current.delete(intent)
      }
      const next = await call<ReviewHistory>(
        path,
        'GET',
        undefined,
        user,
        undefined,
        undefined,
        controller.signal,
      )
      if (valid()) show(next)
    } catch (e) {
      if (!valid()) return
      show(undefined)
      notify(
        e instanceof ApiError && e.status === 409
          ? 'Hồ sơ vừa thay đổi. Tải lại và kiểm tra trước khi gửi tiếp.'
          : e instanceof ApiError
            ? e.message
            : 'Chưa kết nối được. Tải lại để kiểm tra yêu cầu.',
      )
    } finally {
      if (valid()) lock(false)
    }
  }
  useEffect(() => {
    clear()
    pending.current.clear()
    void run()
    const recheck = () => {
      if (!document.hidden) {
        clear()
        void run()
      }
    }
    const visibility = () => (document.hidden ? clear() : recheck())
    const channel = new BroadcastChannel('vetra-session')
    channel.onmessage = clear
    window.addEventListener('focus', recheck)
    window.addEventListener('pageshow', recheck)
    document.addEventListener('visibilitychange', visibility)
    const timer = window.setInterval(recheck, 15000)
    return () => {
      clear()
      channel.close()
      clearInterval(timer)
      window.removeEventListener('focus', recheck)
      window.removeEventListener('pageshow', recheck)
      document.removeEventListener('visibilitychange', visibility)
    }
  }, [rid, user.id, version, grantsVersion])
  function create() {
    if (!data?.eligibility.can_request) return
    void run({
      method: 'POST',
      path,
      body: { revision: data.revision, expected_version: data.session_version },
    })
  }
  function cancel(item: Review) {
    void run({
      method: 'DELETE',
      path: path + '/' + item.review_id,
      headers: { 'If-Match': '"' + item.version + '"' },
    })
  }
  return (
    <section className="human-review" aria-label="Yêu cầu chuyên viên" aria-busy={busy}>
      <h3>Nhờ chuyên viên xem lại</h3>
      <p>
        Ý kiến độc lập thuộc từng bản chốt. Chuyên viên chỉ xem dữ kiện đã xác nhận theo quyền bạn
        cấp.
      </p>
      {message && <p role="alert">{message}</p>}
      {!data ? (
        <button className="link" disabled={busy} onClick={() => void run()}>
          {busy ? 'Đang kiểm tra yêu cầu…' : 'Tải lại yêu cầu'}
        </button>
      ) : (
        <>
          {data.eligibility.can_request ? (
            <button className="secondary" disabled={busy} onClick={create}>
              Gửi yêu cầu chuyên viên
            </button>
          ) : (
            <p>{unavailable[data.eligibility.reason]}</p>
          )}
          <button className="link" disabled={busy} onClick={() => void run()}>
            Cập nhật yêu cầu
          </button>
          {data.items.map((item) => (
            <article className="review-receipt" key={item.review_id}>
              <strong>
                Bản {item.revision} · {states[item.state]}
              </strong>
              <p>Mã yêu cầu · {item.review_id}</p>
              {item.outcome && (
                <p role="status">
                  {outcomes[item.outcome.outcome]} · {reasons[item.outcome.reason]}
                </p>
              )}
              {item.state === 'CANCELLED' && (
                <p>Yêu cầu đã dừng. Quyền và nguồn xem được kiểm tra lại khi gửi mới.</p>
              )}
              {['PENDING', 'ASSIGNED'].includes(item.state) && (
                <button className="danger" disabled={busy} onClick={() => cancel(item)}>
                  Hủy yêu cầu bản {item.revision}
                </button>
              )}
            </article>
          ))}
          {data.truncated && <p>Đang hiển thị 100 yêu cầu gần nhất.</p>}
        </>
      )}
    </section>
  )
}
