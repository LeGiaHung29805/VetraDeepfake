import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  call,
  ApiError,
  adminPath as A,
  outcomes,
  reasons,
  states,
  type User,
  type Queue,
  type ReviewRow,
  type Conversation,
} from './api'
import { values } from '../verification/Verification'
import './review.css'

type Staff = User & { capabilities: string[] }
export default function Reviewer() {
  const [user, login] = useState<Staff>()
  const [data, show] = useState<Queue>()
  const [chat, open] = useState<Conversation>()
  const [draft, edit] = useState<{
    rid: string
    version: number
    outcome: string
    reason: string
  }>()
  const [busy, lock] = useState(false)
  const [message, notify] = useState('')
  const epoch = useRef(0)
  const abort = useRef<AbortController | null>(null)
  const channel = useRef<BroadcastChannel | null>(null)
  const pending = useRef(new Map<string, string>())
  function clear() {
    epoch.current++
    abort.current?.abort()
    login(undefined)
    show(undefined)
    open(undefined)
    edit(undefined)
    lock(false)
    pending.current.clear()
  }
  async function run(task: (valid: () => boolean, signal: AbortSignal) => Promise<void>) {
    abort.current?.abort()
    const controller = new AbortController()
    abort.current = controller
    const n = ++epoch.current
    const valid = () => epoch.current === n && !controller.signal.aborted
    lock(true)
    notify('')
    open(undefined)
    try {
      await task(valid, controller.signal)
    } catch (e) {
      if (!valid()) return
      show(undefined)
      if (e instanceof ApiError && [401, 403].includes(e.status)) clear()
      notify(
        e instanceof ApiError && e.status === 409
          ? 'Yêu cầu đã thay đổi. Tải lại trước khi xử lý tiếp.'
          : e instanceof ApiError
            ? e.message
            : 'Chưa kết nối được. Tải lại để kiểm tra trạng thái.',
      )
    } finally {
      if (valid()) lock(false)
    }
  }
  function refresh(selected?: string) {
    void run(async (valid, signal) => {
      let u: Staff
      try {
        u = await call<Staff>(A + '/auth/me', 'GET', undefined, user, undefined, undefined, signal)
      } catch (e) {
        if (!user && e instanceof ApiError && e.status === 401) return
        throw e
      }
      if (!valid()) return
      if (!u.capabilities.includes('case_reviewer'))
        throw new ApiError(403, 'Tài khoản chưa có quyền chuyên viên hồ sơ.')
      const same = !user || u.id === user.id
      login(u)
      const next = await call<Queue>(
        A + '/reviews',
        'GET',
        undefined,
        u,
        undefined,
        undefined,
        signal,
      )
      if (!valid()) return
      show(next)
      if (
        same &&
        selected &&
        next.items.some((x) => x.review_id === selected && x.state === 'ASSIGNED')
      ) {
        const detail = await call<Conversation>(
          A + '/reviews/' + selected + '/conversation',
          'GET',
          undefined,
          u,
          undefined,
          undefined,
          signal,
        )
        if (valid()) open(detail)
      }
    })
  }
  useEffect(() => {
    refresh()
    const events = new BroadcastChannel('vetra-session')
    channel.current = events
    events.onmessage = clear
    window.addEventListener('pagehide', clear)
    return () => {
      clear()
      events.close()
      window.removeEventListener('pagehide', clear)
    }
  }, [])
  useEffect(() => {
    const recheck = () => {
      if (!document.hidden && !busy) refresh(chat?.review_id)
    }
    const visibility = () => {
      if (document.hidden) clear()
      else recheck()
    }
    window.addEventListener('focus', recheck)
    window.addEventListener('pageshow', recheck)
    document.addEventListener('visibilitychange', visibility)
    const timer = user ? window.setInterval(recheck, 15000) : undefined
    return () => {
      clearInterval(timer)
      window.removeEventListener('focus', recheck)
      window.removeEventListener('pageshow', recheck)
      document.removeEventListener('visibilitychange', visibility)
    }
  }, [user, busy, chat])
  function enter(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const body = {
      handle: form.get('handle'),
      password: form.get('password'),
      otp: form.get('otp'),
    }
    e.currentTarget.reset()
    void run(async (valid, signal) => {
      const u = await call<Staff>(
        A + '/auth/login',
        'POST',
        body,
        undefined,
        undefined,
        undefined,
        signal,
      )
      if (!valid()) return
      channel.current?.postMessage('changed')
      if (!u.capabilities.includes('case_reviewer'))
        throw new ApiError(403, 'Tài khoản chưa có quyền chuyên viên hồ sơ.')
      login(u)
      const next = await call<Queue>(
        A + '/reviews',
        'GET',
        undefined,
        u,
        undefined,
        undefined,
        signal,
      )
      if (valid()) show(next)
    })
  }
  function command(item: ReviewRow, op: string, outcome?: string, reason?: string) {
    if (!user) return
    const path = A + '/reviews/' + item.review_id + '/' + op
    const body = {
      expected_version: item.version,
      ...(outcome ? { outcome, reason } : {}),
    }
    const intent = JSON.stringify([path, body])
    const key = pending.current.get(intent) ?? crypto.randomUUID()
    pending.current.set(intent, key)
    void run(async (valid, signal) => {
      await call(path, 'POST', body, user, key, undefined, signal)
      pending.current.delete(intent)
      const next = await call<Queue>(
        A + '/reviews',
        'GET',
        undefined,
        user,
        undefined,
        undefined,
        signal,
      )
      if (!valid()) return
      show(next)
      if (op === 'claim') {
        const detail = await call<Conversation>(
          A + '/reviews/' + item.review_id + '/conversation',
          'GET',
          undefined,
          user,
          undefined,
          undefined,
          signal,
        )
        if (valid()) open(detail)
      } else {
        edit(undefined)
        notify('Đã gửi ý kiến tới đúng bản chốt. Quyền đọc ca đã đóng.')
      }
    })
  }
  const choices =
    chat && draft?.rid === chat.review_id && draft.version === chat.version
      ? draft
      : { outcome: '', reason: '' }
  function choose(field: 'outcome' | 'reason', value: string) {
    if (chat) edit({ ...choices, rid: chat.review_id, version: chat.version, [field]: value })
  }
  return (
    <main className="wrap inner review-desk">
      <div className="row">
        <a href="/#kiem-tra">← Về trang chủ</a>
        <a href="#van-hanh">Khu vực vận hành</a>
      </div>
      <h1>Chuyên viên hồ sơ</h1>
      <p>Tiếp nhận yêu cầu và gửi ý kiến độc lập cho từng bản chốt.</p>
      {message && <p role="alert">{message}</p>}
      {!user ? (
        <form className="review-login" onSubmit={enter}>
          <label>
            Tên đăng nhập
            <input name="handle" autoComplete="username" required minLength={3} maxLength={60} />
          </label>
          <label>
            Mật khẩu
            <input
              name="password"
              type="password"
              autoComplete="current-password"
              required
              minLength={12}
              maxLength={256}
            />
          </label>
          <label>
            Mã xác thực
            <input
              name="otp"
              inputMode="numeric"
              autoComplete="one-time-code"
              pattern="[0-9]{6}"
              required
              maxLength={6}
            />
          </label>
          <button className="primary" disabled={busy}>
            Đăng nhập chuyên viên
          </button>
        </form>
      ) : (
        <>
          <div className="row">
            <p>{user.display_name}</p>
            <button className="link" disabled={busy} onClick={() => refresh(chat?.review_id)}>
              Tải lại hàng chờ
            </button>
            <button
              className="link"
              disabled={busy}
              onClick={() =>
                void run(async () => {
                  await call(A + '/auth/logout', 'POST', {}, user)
                  clear()
                  channel.current?.postMessage('changed')
                })
              }
            >
              Đăng xuất chuyên viên
            </button>
          </div>
          <p>Hiện hỗ trợ chat đã xác nhận. Video và lời nhập tự do không có trong nguồn xem.</p>
          <div className="review-columns">
            <section aria-label="Hàng chờ chuyên viên">
              {data?.items.map((item) => (
                <article className="review-receipt" key={item.review_id}>
                  <strong>
                    Bản {item.revision} · {states[item.state]}
                  </strong>
                  <p>{item.review_id}</p>
                  {item.state === 'PENDING' ? (
                    <button
                      className="secondary"
                      disabled={busy}
                      onClick={() => command(item, 'claim')}
                    >
                      Nhận yêu cầu
                    </button>
                  ) : (
                    <button
                      className="secondary"
                      disabled={busy}
                      onClick={() => refresh(item.review_id)}
                    >
                      Mở chat được cấp quyền
                    </button>
                  )}
                </article>
              ))}
              {data && !data.items.length && <p>Không có yêu cầu trong hàng chờ.</p>}
              {data?.truncated && (
                <p>
                  Đang hiển thị {data.items.length} yêu cầu đầu. Hoàn tất rồi tải lại để xem tiếp.
                </p>
              )}
            </section>
            {chat && (
              <section
                className="panel block"
                aria-label="Chat được cấp quyền"
                key={chat.review_id + ':' + chat.version}
              >
                <h2>Dữ kiện đã xác nhận · bản {chat.revision}</h2>
                {chat.items.map((item, i) => (
                  <div className="review-fact" key={i}>
                    <strong>{item.question}</strong>
                    <p>{values[item.value]}</p>
                  </div>
                ))}
                <form
                  onSubmit={(e) => {
                    e.preventDefault()
                    const form = new FormData(e.currentTarget)
                    const item = data?.items.find((x) => x.review_id === chat.review_id)
                    if (item)
                      command(
                        item,
                        'resolve',
                        String(form.get('outcome')),
                        String(form.get('reason')),
                      )
                  }}
                >
                  <label>
                    Nhận định
                    <select
                      name="outcome"
                      aria-label="Nhận định"
                      required
                      value={choices.outcome}
                      onChange={(e) => choose('outcome', e.target.value)}
                    >
                      <option value="" disabled>
                        Chọn nhận định
                      </option>
                      {Object.entries(outcomes).map(([v, t]) => (
                        <option key={v} value={v}>
                          {t}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label>
                    Lý do
                    <select
                      name="reason"
                      aria-label="Lý do"
                      required
                      value={choices.reason}
                      onChange={(e) => choose('reason', e.target.value)}
                    >
                      <option value="" disabled>
                        Chọn lý do
                      </option>
                      {Object.entries(reasons).map(([v, t]) => (
                        <option key={v} value={v}>
                          {t}
                        </option>
                      ))}
                    </select>
                  </label>
                  <p>Ý kiến không thay điểm kỹ thuật hoặc hướng dẫn đã chốt.</p>
                  <button className="primary" disabled={busy}>
                    Gửi ý kiến chuyên viên
                  </button>
                </form>
              </section>
            )}
          </div>
        </>
      )}
    </main>
  )
}
