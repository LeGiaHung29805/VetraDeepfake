import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ShieldCheck, History, ArrowRight, Trash2 } from 'lucide-react'
import { scenarios } from '../scenarios/Scenarios'
import { scopes } from '../verification/Consent'
import type { Permission } from '../../shared/context'
import {
  call,
  hasDirectAuth,
  U,
  W,
  ApiError,
  type User,
  type Grants,
  type Assessment,
  type Page,
} from './server'
import './server.css'
import Verification from '../verification/Verification'
import { OwnerEvidence } from '../evidence/CaseEvidence'
import { mediaPath as filename, readManifest, type OwnerManifest } from '../evidence/manifest'
import {
  RetentionSummary,
  RetentionDetails,
  DeletionStatus,
  type RetentionNotice,
  type CaseRetention,
  type DeletionReceipt,
} from '../../shared/retention'

const labels: Record<string, string> = {
  QUEUED: 'Đang chờ',
  RUNNING: 'Đang xử lý',
  FAILED: 'Xử lý thất bại',
  CANCELLED: 'Đã hủy',
  COMPLETED: 'Đã hoàn tất',
}
const date = (s: string) => new Date(s).toLocaleString('vi-VN')
async function fetchAssessment(u: User, rid: string) {
  const item = await call<Assessment>(W + '/jobs/' + rid, 'GET', undefined, u)
  if (item.state !== 'COMPLETED') return item
  try {
    return { ...item, manifest: await readManifest(u, rid) }
  } catch (e) {
    if (e instanceof ApiError && [401, 403, 404].includes(e.status) && e.code !== 'NO_MANIFEST')
      throw e
    return item
  }
}

export default function ServerCases() {
  const [user, login] = useState<User>()
  const [register, signup] = useState(false)
  const [busy, lock] = useState(false)
  const [message, notify] = useState('')
  const [sample, choose] = useState('01')
  const [page, list] = useState<Page>({ items: [] })
  const [item, show] = useState<Assessment & { manifest?: OwnerManifest }>()
  const [grants, consent] = useState<Grants>()
  const [remove, confirm] = useState(false)
  const [notice, setNotice] = useState<RetentionNotice>()
  const [acceptedNotice, acceptNotice] = useState(false)
  const [retained, setRetained] = useState<CaseRetention>()
  const [deletion, setDeletion] = useState<DeletionReceipt>()
  const generation = useRef(0)
  const sessionEvents = useRef<BroadcastChannel | null>(null)
  const pending = useRef(new Map<string, ReturnType<typeof crypto.randomUUID>>())
  const rid = item?.request_id
  function clear() {
    history.replaceState(null, '')
    login(undefined)
    list({ items: [] })
    show(undefined)
    consent(undefined)
    confirm(false)
    setNotice(undefined)
    setRetained(undefined)
    setDeletion(undefined)
    acceptNotice(false)
    pending.current.clear()
  }
  function intent(action: string) {
    const key = pending.current.get(action) ?? crypto.randomUUID()
    pending.current.set(action, key)
    return key
  }
  async function run(task: (valid: () => boolean) => Promise<void>) {
    const id = ++generation.current
    const valid = () => id === generation.current
    lock(true)
    notify('')
    try {
      await task(valid)
    } catch (e) {
      if (!valid()) return
      if (e instanceof ApiError) {
        if ([401, 403].includes(e.status)) clear()
        if (e.status === 404) {
          history.replaceState(null, '')
          show(undefined)
          consent(undefined)
          list({ items: [] })
        }
        notify(e.message)
      } else notify('Không kết nối được với máy chủ. Hãy thử lại.')
    } finally {
      if (valid()) lock(false)
    }
  }
  async function load(
    u: User,
    valid: () => boolean,
    selected?: string,
    cursor?: string,
    sidHint?: string,
  ) {
    if (selected && selected !== rid) {
      show(undefined)
      consent(undefined)
      confirm(false)
    }
    const next = await call<Page>(
      W + '/assessments?limit=8' + (cursor ? '&cursor=' + encodeURIComponent(cursor) : ''),
      'GET',
      undefined,
      u,
    )
    if (!valid()) return
    list((prev) => (cursor ? { ...next, items: [...prev.items, ...next.items] } : next))
    const [policy, receipts] = await Promise.all([
      call<RetentionNotice>(W + '/retention', 'GET', undefined, u),
      call<{ items: DeletionReceipt[] }>(W + '/deletions?limit=20', 'GET', undefined, u),
    ])
    if (!valid()) return
    setNotice(policy)
    setDeletion(receipts.items[0])
    if (selected) {
      const [result, rights, retention] = await Promise.all([
        fetchAssessment(u, selected),
        call<Grants>(U + '/assessments/' + selected + '/consents', 'GET', undefined, u),
        call<CaseRetention>(W + '/assessments/' + selected + '/retention', 'GET', undefined, u),
      ])
      if (valid()) {
        const sid =
          sidHint ??
          next.items.find((s) => s.request_id === selected)?.session_id ??
          (history.state?.rid === selected ? history.state.sid : undefined)
        history.replaceState({ rid: selected, sid, owner: u.id }, '')
        show({ ...result, session_id: sid })
        consent(rights)
        setRetained(retention)
        confirm(false)
      }
    }
  }
  function refresh() {
    void run(async (valid) => {
      let u: User
      try {
        u = await call<User>(U + '/auth/me')
      } catch (e) {
        if (valid()) clear()
        if (e instanceof ApiError && e.status === 401) return
        throw e
      }
      if (!valid()) return
      const same = u.id === user?.id
      const saved = history.state?.owner === u.id ? history.state : undefined
      if (!same) clear()
      if (saved) history.replaceState(saved, '')
      login(u)
      await load(u, valid, same ? rid : saved?.rid)
    })
  }
  useEffect(() => acceptNotice(false), [notice?.policy_version, user?.id])
  useEffect(() => {
    refresh()
    // Send no identity data. Always revalidate the cookie at the server.
    const channel =
      typeof BroadcastChannel === 'function' ? new BroadcastChannel('vetra-session') : null
    sessionEvents.current = channel
    if (channel)
      channel.onmessage = () => {
        clear()
        refresh()
      }
    return () => {
      channel?.close()
      sessionEvents.current = null
      generation.current++
    }
  }, [])
  useEffect(() => {
    const sync = () => {
      if (document.visibilityState === 'visible' && !busy) refresh()
    }
    window.addEventListener('pageshow', sync)
    window.addEventListener('focus', sync)
    document.addEventListener('visibilitychange', sync)
    const timer = user ? window.setInterval(sync, 30000) : undefined
    return () => {
      clearInterval(timer)
      window.removeEventListener('pageshow', sync)
      window.removeEventListener('focus', sync)
      document.removeEventListener('visibilitychange', sync)
    }
  }, [user, rid, busy])
  useEffect(() => {
    if (!user || !rid || busy || !['QUEUED', 'RUNNING'].includes(item!.state)) return
    let active = true,
      delay = 500
    const tick = async () => {
      try {
        const result = await fetchAssessment(user, rid)
        if (!active) return
        show(result)
        list((prev) => ({
          ...prev,
          items: prev.items.map((s) => (s.request_id === rid ? { ...s, state: result.state } : s)),
        }))
        if (['QUEUED', 'RUNNING'].includes(result.state)) {
          delay = Math.min(delay * 2, 5000)
          timer = setTimeout(tick, delay)
        }
      } catch {
        if (active) refresh()
      }
    }
    let timer = setTimeout(tick, delay)
    return () => {
      active = false
      clearTimeout(timer)
    }
  }, [user, rid, item?.state, busy])

  function enter(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const body = { handle: form.get('handle'), password: form.get('password') }
    void run(async (valid) => {
      if (register)
        await call(U + '/auth/register', 'POST', { ...body, display_name: form.get('display') })
      if (!valid()) return
      const u = await call<User>(U + '/auth/login', 'POST', body)
      if (valid()) {
        login(u)
        signup(false)
        sessionEvents.current?.postMessage('changed')
        await load(u, valid)
      }
    })
  }
  const upload = () =>
    run(async (valid) => {
      if (!user || !notice || !acceptedNotice) return
      const latest = await call<RetentionNotice>(W + '/retention', 'GET', undefined, user)
      if (latest.policy_version !== notice.policy_version) {
        setNotice(latest)
        acceptNotice(false)
        notify('Chính sách lưu vừa thay đổi. Hãy xem lại trước khi gửi.')
        return
      }
      const source = await fetch(filename(sample))
      if (!source.ok) throw new Error()
      const form = new FormData()
      form.set('media', await source.blob(), 'example.mp4')
      if (!valid()) return
      const accepted = await call<Pick<Assessment, 'request_id'>>(
        W + '/analyze',
        'POST',
        form,
        user,
        intent(sample),
        { 'Retention-Policy': notice.policy_version, 'Retention-Notice': notice.notice_version },
      )
      if (!valid()) return
      await load(user, valid, accepted.request_id)
      if (valid()) pending.current.delete(sample)
    })
  function toggle(k: Permission) {
    if (!user || !grants || !rid) return
    void run(async (valid) => {
      const action = rid + k + grants.version
      try {
        await call(
          U + '/assessments/' + rid + '/consents/' + k,
          'PUT',
          {
            enabled: !grants.scopes[k],
            expected_version: grants.version,
            notice_version: grants.notice_version,
          },
          user,
          intent(action),
        )
      } catch (e) {
        if (!(e instanceof ApiError && e.status === 409)) throw e
        if (valid()) notify('Quyền vừa thay đổi. Hãy kiểm tra phiên bản mới.')
      }
      if (valid()) {
        pending.current.delete(action)
        await load(user, valid, rid)
      }
    })
  }
  const erase = () =>
    run(async (valid) => {
      if (!user || !rid) return
      await call(W + '/jobs/' + rid, 'DELETE', undefined, user, intent(rid))
      if (valid()) {
        history.replaceState(null, '')
        pending.current.delete(rid)
        show(undefined)
        consent(undefined)
        confirm(false)
        await load(user, valid)
        notify('Đã tiếp nhận yêu cầu xóa.')
      }
    })
  return (
    <main className="wrap inner server">
      <div className="server-top">
        <a className="brand" href="#kiem-tra">
          <ShieldCheck /> Vệt
        </a>
        <a className="link" href="#kiem-tra">
          Về bản trải nghiệm trên thiết bị
        </a>
        <a className="link" href="#van-hanh">
          Khu vực vận hành
        </a>
        {user && (
          <button
            className="secondary"
            disabled={busy}
            onClick={() =>
              run(async (valid) => {
                await call(U + '/auth/logout', 'POST', {}, user)
                sessionEvents.current?.postMessage('changed')
                if (valid()) clear()
              })
            }
          >
            Đăng xuất
          </button>
        )}
      </div>
      <div className="eyebrow">MÁY CHỦ CỤC BỘ · DỮ LIỆU MẪU</div>
      <h1>{user ? 'Hồ sơ của ' + user.display_name : 'Kiểm tra video mẫu'}</h1>
      <p>
        Chỉ gửi video mẫu có sẵn. Kết quả mô phỏng dùng để thử quy trình. Video riêng vẫn ở trên
        thiết bị.
      </p>
      {message && <p role="alert">{message}</p>}
      {user && deletion && <DeletionStatus value={deletion} refresh={refresh} />}
      {!user ? (
        <form className="panel block" onSubmit={enter}>
          <h2>{register ? 'Tạo tài khoản' : 'Đăng nhập'}</h2>
          {register && (
            <label>
              Tên hiển thị
              <input name="display" required maxLength={100} autoComplete="nickname" />
            </label>
          )}
          <label>
            Tên đăng nhập
            <input name="handle" required minLength={3} maxLength={60} autoComplete="username" />
          </label>
          <label>
            Mật khẩu (từ 12 ký tự)
            <input
              name="password"
              type="password"
              minLength={12}
              maxLength={256}
              autoComplete={register ? 'new-password' : 'current-password'}
              required
            />
          </label>
          <div className="server-top">
            <button className="primary" disabled={busy}>
              {register ? 'Đăng ký' : 'Đăng nhập'}
              <ArrowRight />
            </button>
            <button
              type="button"
              className="link"
              disabled={busy}
              onClick={() => {
                signup(!register)
                notify('')
              }}
            >
              {register ? 'Đã có tài khoản' : 'Tạo tài khoản'}
            </button>
          </div>
        </form>
      ) : (
        <div className="server-grid">
          <div>
            <section className="panel block">
              <h2>Chọn tình huống</h2>
              <select
                aria-label="Tình huống"
                value={sample}
                disabled={busy}
                onChange={(e) => choose(e.target.value)}
              >
                {scenarios.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.title}
                  </option>
                ))}
              </select>
              <video src={filename(sample)} controls playsInline preload="metadata" />
              {notice && <RetentionSummary notice={notice} />}
              <label>
                <input
                  type="checkbox"
                  checked={acceptedNotice}
                  disabled={busy || !notice}
                  onChange={(event) => acceptNotice(event.target.checked)}
                />
                Tôi đã xem thời hạn lưu trước khi gửi mẫu
              </label>
              <button
                className="primary"
                disabled={busy || !notice || !acceptedNotice}
                onClick={upload}
              >
                Gửi video mẫu <ArrowRight />
              </button>
            </section>
            <section className="panel block">
              <div className="server-top">
                <h2>
                  <History /> Lịch sử
                </h2>
                <button className="link" disabled={busy} onClick={refresh}>
                  Làm mới
                </button>
              </div>
              {!page.items.length && <p>Chưa có hồ sơ.</p>}
              {page.items.map((s) => (
                <button
                  className="server-row"
                  key={s.request_id}
                  aria-pressed={s.request_id === rid}
                  disabled={busy}
                  onClick={() =>
                    run((valid) => load(user, valid, s.request_id, undefined, s.session_id))
                  }
                >
                  <strong>{labels[s.state]}</strong>
                  <small>
                    {date(s.created_at)} · {s.request_id.slice(0, 8)}
                  </small>
                </button>
              ))}
              {page.next_cursor && (
                <button
                  disabled={busy}
                  className="link"
                  onClick={() => run((valid) => load(user, valid, undefined, page.next_cursor))}
                >
                  Xem thêm
                </button>
              )}
            </section>
          </div>
          <section className="panel block">
            {!item || !grants ? (
              <>
                <h2>Kết quả và quyền riêng tư</h2>
                <p>
                  Gửi một video mẫu hoặc mở hồ sơ trong lịch sử. Ba quyền tùy chọn đều tắt khi tạo
                  mới.
                </p>
              </>
            ) : (
              <>
                <span className="badge">Mô phỏng · {rid?.slice(0, 8)}</span>
                {retained && <RetentionDetails value={retained} />}
                <h2 role="status">{labels[item.state]}</h2>
                {hasDirectAuth(item.events) && (
                  <div className="otp-warning" role="alert">
                    <strong>Không chia sẻ mã OTP.</strong>
                    <p>
                      Video mẫu có yêu cầu cung cấp mã xác thực. Hãy dừng trao đổi và kiểm tra qua
                      kênh chính thức.
                    </p>
                  </div>
                )}
                {item.technical && (
                  <p>
                    {item.technical.p1 === null
                      ? 'Chưa đủ tín hiệu để đánh giá.'
                      : 'Điểm kỹ thuật mẫu ' + item.technical.p1.toLocaleString('vi-VN')}{' '}
                    · {item.technical.mode} · {item.technical.model_version}
                  </p>
                )}
                {item.reason_code === 'MEDIA_EXPIRED' && (
                  <p>Video đã hết hạn trên máy chủ. Bạn có thể chọn lại tệp tại máy.</p>
                )}
                {item.state === 'FAILED' && <p>Không thể xử lý video. Bạn có thể gửi lại mẫu.</p>}
                {item.state === 'COMPLETED' && (
                  <>
                    {item.manifest ? (
                      <OwnerEvidence
                        key={[
                          user.id,
                          item.request_id,
                          item.manifest.source_sha256,
                          item.manifest.version,
                          item.manifest.evidence[0]?.id,
                          grants.scopes.media,
                        ].join(':')}
                        manifest={item.manifest}
                        user={user}
                        refresh={refresh}
                      />
                    ) : (
                      <p>Chưa tải được bằng chứng. Hãy làm mới hồ sơ.</p>
                    )}
                    <Verification
                      segment={item.manifest?.evidence[0]}
                      key={item.request_id}
                      user={user}
                      rid={item.request_id}
                      initial={item.session_id}
                      directAuth={hasDirectAuth(item.events)}
                      grants={grants}
                      locked={busy}
                      refresh={refresh}
                    />
                  </>
                )}
                <h3>Quyền riêng tư của hồ sơ</h3>
                <p>
                  Chỉ ghi nhận lựa chọn. Bật quyền không khôi phục dữ liệu đã mất. Quyền góp mã được
                  quản lý riêng khi chốt hướng dẫn.
                </p>
                {(Object.keys(scopes) as Permission[]).map((k) => (
                  <label className="setting" key={k}>
                    <input
                      type="checkbox"
                      checked={grants.scopes[k]}
                      disabled={busy}
                      onChange={() => toggle(k)}
                    />
                    {scopes[k]}
                  </label>
                ))}
                <details>
                  <summary>Lịch sử quyền · {grants.version}</summary>
                  {grants.history.map((h) => (
                    <p key={h.receipt_id}>
                      {h.enabled ? 'Đã bật' : 'Đã tắt'} ·{' '}
                      {h.scope === 'share_codes' ? 'Góp mã' : scopes[h.scope]} ·{' '}
                      {date(h.changed_at)}
                    </p>
                  ))}
                </details>
                {remove ? (
                  <div className="server-top">
                    <strong>Xóa hồ sơ và thu hồi mọi quyền?</strong>
                    <button className="danger" disabled={busy} onClick={erase}>
                      Xác nhận xóa
                    </button>
                    <button className="link" onClick={() => confirm(false)}>
                      Giữ lại
                    </button>
                  </div>
                ) : (
                  <button className="danger" disabled={busy} onClick={() => confirm(true)}>
                    <Trash2 /> Xóa hồ sơ
                  </button>
                )}
              </>
            )}
          </section>
        </div>
      )}
    </main>
  )
}
