import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ArrowRight, ShieldCheck, Search as SearchIcon } from 'lucide-react'
import { call, ApiError } from '../history/server'
import { scenarios } from '../scenarios/Scenarios'
import { OperatorInvestigation } from './Investigation'
import {
  admin,
  list,
  detail,
  download,
  date,
  states,
  actions,
  type Operator as Staff,
  type Listing,
  type CaseDetail,
  type Search,
} from './operatorApi'
import './admin.css'
import './operator.css'
import { Monitoring } from './monitoring/Monitoring'
import { ManualReleases } from './releases/ManualReleases'

const initial: Search = { kind: 'cases', query: '' }

function Filters({
  search,
  apply,
  busy,
}: {
  search: Search
  apply: (s: Search) => void
  busy: boolean
}) {
  const params = new URLSearchParams(search.query)
  const users = search.kind === 'users'
  const subject = params.get('subject_ref')
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const query = new URLSearchParams()
    new FormData(e.currentTarget).forEach((value, key) => {
      if (value)
        query.set(
          key,
          key.startsWith('opened_') ? new Date(String(value)).toISOString() : String(value),
        )
    })
    apply({ kind: search.kind, query: query.toString() })
  }
  function localDate(key: string) {
    const val = params.get(key)
    if (!val) return ''
    const d = new Date(val)
    return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
  }
  return (
    <form className="op-filters" onSubmit={submit}>
      {subject && (
        <div className="op-owner">
          Người dùng · {subject}
          <input type="hidden" name="subject_ref" value={subject} />
        </div>
      )}
      <label>
        {users ? 'Mã người dùng' : 'Mã hồ sơ hoặc người dùng'}
        <input
          type="search"
          name="q"
          placeholder="Nhập phần đầu mã"
          maxLength={36}
          defaultValue={params.get('q') ?? ''}
        />
      </label>
      {!users && (
        <>
          <label>
            Tình huống
            <select name="scenario_code" defaultValue={params.get('scenario_code') ?? ''}>
              <option value="">Tất cả</option>
              {scenarios.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.id} · {s.title}
                </option>
              ))}
            </select>
          </label>
          <label>
            Hướng dẫn
            <select name="risk" defaultValue={params.get('risk') ?? ''}>
              <option value="">Tất cả</option>
              {Object.entries(actions).map(([code, text]) => (
                <option key={code} value={code}>
                  {text}
                </option>
              ))}
            </select>
          </label>
          <label>
            Trạng thái
            <select name="state" defaultValue={params.get('state') ?? ''}>
              <option value="">Tất cả</option>
              {Object.entries(states).map(([code, text]) => (
                <option key={code} value={code}>
                  {text}
                </option>
              ))}
            </select>
          </label>
          <label>
            Mở từ
            <input
              type="datetime-local"
              name="opened_from"
              defaultValue={localDate('opened_from')}
            />
          </label>
          <label>
            Mở trước
            <input
              type="datetime-local"
              name="opened_before"
              defaultValue={localDate('opened_before')}
            />
          </label>
          <label>
            Quá thời gian
            <select name="has_timeout" defaultValue={params.get('has_timeout') ?? ''}>
              <option value="">Tất cả</option>
              <option value="true">Có</option>
              <option value="false">Không</option>
            </select>
          </label>
        </>
      )}
      <div className="row">
        <button className="primary" disabled={busy}>
          <SearchIcon />
          Lọc
        </button>
        <button
          className="link"
          type="button"
          disabled={busy}
          onClick={(e) => {
            e.currentTarget.form?.reset()
            apply({ kind: search.kind, query: '' })
          }}
        >
          Xóa lọc
        </button>
      </div>
    </form>
  )
}

export default function Operator() {
  const [user, login] = useState<Staff>()
  const [pane, setPane] = useState('cases')
  const [search, filter] = useState(initial)
  const [previous, history] = useState<(string | undefined)[]>([])
  const [data, show] = useState<Listing>()
  const [item, open] = useState<CaseDetail>()
  const [busy, lock] = useState(false)
  const [message, notify] = useState('')
  const generation = useRef(0)
  const channel = useRef<BroadcastChannel | null>(null)

  function clear() {
    generation.current++
    login(undefined)
    open(undefined)
    show(undefined)
    filter(initial)
    history([])
    lock(false)
    notify('')
  }
  async function run(task: (valid: () => boolean) => Promise<void>) {
    const n = ++generation.current
    const valid = () => n === generation.current
    lock(true)
    notify('')
    try {
      await task(valid)
    } catch (e) {
      if (!valid()) return
      open(undefined)
      show(undefined)
      if (e instanceof ApiError && [401, 403].includes(e.status)) clear()
      notify(
        e instanceof ApiError && e.code === 'CURSOR'
          ? 'Danh sách đã hết hạn hoặc quyền đã thay đổi. Bấm Làm mới để tìm lại.'
          : e instanceof ApiError && e.code === 'SEARCH_TOO_BROAD'
            ? 'Có quá nhiều hồ sơ. Hãy thu hẹp thời gian hoặc bộ lọc rồi tìm lại.'
            : e instanceof ApiError && e.code === 'SEARCH_LIMIT'
              ? 'Đã đạt giới hạn tìm kiếm tạm thời. ' + e.message
              : e instanceof ApiError
                ? e.message
                : 'Không thể kết nối. Vui lòng thử lại.',
      )
    } finally {
      if (valid()) lock(false)
    }
  }

  function refresh(restart = false) {
    void run(async (valid) => {
      let current: Staff
      try {
        current = await call<Staff>(admin + '/auth/me', 'GET', undefined, user)
      } catch (e) {
        if (!user && e instanceof ApiError && e.status === 401) return
        throw e
      }
      if (!valid()) return
      if (!current.capabilities.includes('operator'))
        throw new ApiError(403, 'Tài khoản chưa có quyền vận hành.')
      const same = current.id === user?.id
      const next = same ? { ...search, cursor: restart ? undefined : search.cursor } : initial
      if (!same) {
        open(undefined)
        show(undefined)
        filter(initial)
        history([])
      }
      login(current)
      const [result, selected] = await Promise.all([
        list(current, next),
        same && item
          ? detail(current, item.case_ref).catch((error: unknown) => {
              // A removed case does not invalidate the independently authorized list.
              if (error instanceof ApiError && error.status === 404) return undefined
              throw error
            })
          : undefined,
      ])
      if (valid()) {
        show(result)
        filter({
          ...next,
          cursor: result.kind === 'cases' ? result.results.page_cursor : undefined,
        })
        if (restart) history([])
        const available = selected && selected.subject_ref === item?.subject_ref
        open(available ? selected : undefined)
        if (same && item && !available)
          notify('Hồ sơ đang xem không còn khả dụng. Danh sách đã được cập nhật.')
      }
    })
  }
  useEffect(() => {
    refresh()
    const events =
      typeof BroadcastChannel === 'function' ? new BroadcastChannel('vetra-session') : null
    channel.current = events
    if (events) events.onmessage = clear
    window.addEventListener('pagehide', clear)
    return () => {
      generation.current++
      events?.close()
      window.removeEventListener('pagehide', clear)
    }
  }, [])
  useEffect(() => {
    const recheck = () => {
      if (!document.hidden && !busy) refresh()
    }
    const visibility = () => {
      if (document.hidden) clear()
      else recheck()
    }
    window.addEventListener('focus', recheck)
    window.addEventListener('pageshow', recheck)
    document.addEventListener('visibilitychange', visibility)
    const timer = user ? window.setInterval(recheck, 30000) : undefined
    return () => {
      clearInterval(timer)
      window.removeEventListener('focus', recheck)
      window.removeEventListener('pageshow', recheck)
      document.removeEventListener('visibilitychange', visibility)
    }
  }, [user, busy, item, search])
  function enter(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const body = {
      handle: form.get('handle'),
      password: form.get('password'),
      otp: form.get('otp'),
    }
    e.currentTarget.reset()
    void run(async (valid) => {
      const current = await call<Staff>(admin + '/auth/login', 'POST', body)
      if (!valid()) return
      channel.current?.postMessage('changed')
      if (!current.capabilities.includes('operator'))
        throw new ApiError(403, 'Tài khoản chưa có quyền vận hành.')
      login(current)
      const result = await list(current, initial)
      if (valid()) {
        show(result)
        filter({
          ...initial,
          cursor: result.kind === 'cases' ? result.results.page_cursor : undefined,
        })
        history([])
      }
    })
  }
  function apply(next: Search, trail: (string | undefined)[] = []) {
    if (!user) return
    // Retry the requested filters after an error, rather than the previous successful set.
    filter(next)
    void run(async (valid) => {
      const result = await list(user, next)
      if (valid()) {
        filter({
          ...next,
          cursor: result.kind === 'cases' ? result.results.page_cursor : undefined,
        })
        show(result)
        history(trail)
        open(undefined)
      }
    })
  }
  function inspect(ref: string) {
    if (!user) return
    void run(async (valid) => {
      const record = await detail(user, ref)
      if (valid()) open(record)
    })
  }
  return (
    <main className="desk operator">
      <header className="op-bar">
        <a className="console-logo" href="/#lich-su">
          <ShieldCheck />
          Vệt <small>Vận hành</small>
        </a>
        <a className="link" href="/#lich-su">
          Về trang kiểm tra
        </a>
        <a href="#tri-thuc">Quản trị tri thức</a>
        {user && (
          <button
            className="secondary"
            disabled={busy}
            onClick={() =>
              run(async (valid) => {
                await call(admin + '/auth/logout', 'POST', {}, user)
                if (valid()) {
                  channel.current?.postMessage('changed')
                  clear()
                }
              })
            }
          >
            Đăng xuất
          </button>
        )}
      </header>
      {message && <p role="alert">{message}</p>}
      {!user ? (
        <form className="panel op-login" onSubmit={enter}>
          <h1>Đăng nhập vận hành</h1>
          <p>Dùng tài khoản nhân viên đã được cấp quyền và mã từ ứng dụng xác thực.</p>
          <label>
            Tên đăng nhập
            <input
              name="handle"
              autoComplete="username"
              required
              minLength={3}
              maxLength={60}
            />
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
            Đăng nhập
          </button>
        </form>
      ) : (
        <>
          <div className="filters ops-nav" role="group" aria-label="Công cụ vận hành">
            <button
              aria-pressed={pane === 'cases'}
              onClick={() => {
                open(undefined)
                setPane('cases')
              }}
            >
              Danh sách hồ sơ
            </button>
            <button
              aria-pressed={pane === 'monitoring'}
              onClick={() => {
                open(undefined)
                setPane('monitoring')
              }}
            >
              Sức khỏe dịch vụ
            </button>
            <button
              aria-pressed={pane === 'knowledge'}
              onClick={() => {
                open(undefined)
                setPane('knowledge')
              }}
            >
              Bộ hướng dẫn
            </button>
          </div>
          {pane === 'monitoring' ? (
            <Monitoring user={user} lost={clear} />
          ) : pane === 'knowledge' ? (
            <ManualReleases user={user} lost={clear} />
          ) : (
            <>
              <h1>Điều tra hồ sơ</h1>
              <p className="desk-intro">
                {user.display_name} · Chỉ xem thông tin vận hành trong tổ chức.
              </p>
              <div className="op-bar">
                <div className="filters">
                  {(['cases', 'users'] as const).map((k) => (
                    <button
                      key={k}
                      disabled={busy}
                      aria-pressed={search.kind === k}
                      onClick={() => apply({ kind: k, query: '' })}
                    >
                      {k === 'cases' ? 'Hồ sơ' : 'Người dùng'}
                    </button>
                  ))}
                </div>
                <button className="link" disabled={busy} onClick={() => refresh(true)}>
                  Làm mới
                </button>
              </div>
              <section className="panel op-section" aria-busy={busy}>
                <Filters
                  key={search.kind + search.query}
                  search={search}
                  apply={apply}
                  busy={busy}
                />
                <p role="status">
                  {busy
                    ? 'Đang tải…'
                    : !data && message
                      ? 'Chưa thể tải danh sách. Vui lòng thử lại.'
                      : data?.results.truncated
                        ? data.kind === 'cases'
                          ? data.results.items.length +
                            ' kết quả trên trang này. Còn trang tiếp theo.'
                          : 'Chỉ hiển thị 20 kết quả đầu. Hãy thu hẹp bộ lọc.'
                        : data?.results.items.length
                          ? data.results.items.length + ' kết quả'
                          : 'Không có kết quả.'}
                </p>
                {data?.kind === 'cases' && (
                  <div className="op-pagination" aria-label="Phân trang hồ sơ">
                    <p>
                      Danh sách lúc {date(data.results.as_of)}. Có hiệu lực đến{' '}
                      {date(data.results.snapshot_expires_at)}. Làm mới để lấy hồ sơ mới.
                    </p>
                    <div className="row">
                      <button
                        className="secondary"
                        disabled={busy || !previous.length}
                        onClick={() =>
                          apply({ ...search, cursor: previous.at(-1) }, previous.slice(0, -1))
                        }
                      >
                        Trang trước
                      </button>
                      <span aria-current="page">Trang {previous.length + 1}</span>
                      <button
                        className="secondary"
                        disabled={busy || !data.results.next_cursor}
                        onClick={() =>
                          data.results.next_cursor &&
                          apply({ ...search, cursor: data.results.next_cursor }, [
                            ...previous,
                            search.cursor,
                          ])
                        }
                      >
                        Trang sau
                      </button>
                    </div>
                  </div>
                )}
                {data?.kind === 'users' &&
                  data.results.items.map((s) => (
                    <button
                      className="op-row"
                      key={s.subject_ref}
                      disabled={busy}
                      onClick={() =>
                        apply({
                          kind: 'cases',
                          query: 'subject_ref=' + s.subject_ref,
                        })
                      }
                    >
                      <strong>{s.alias}</strong>
                      <span>Tạo {date(s.created_at)}</span>
                      <span>
                        {s.last_case_at
                          ? 'Mở gần nhất ' + date(s.last_case_at)
                          : 'Chưa mở hồ sơ'}
                      </span>
                      <span>
                        {s.opened_count} hồ sơ · {s.finalized_count} lượt chốt
                      </span>
                      <ArrowRight />
                    </button>
                  ))}
                {data?.kind === 'cases' &&
                  data.results.items.map((c) => (
                    <button
                      className="op-row"
                      key={c.case_ref}
                      data-case-ref={c.case_ref}
                      disabled={busy}
                      onClick={() => inspect(c.case_ref)}
                    >
                      <strong>
                        {c.case_ref.slice(0, 8)}
                        <small>Người dùng · {c.subject_ref.slice(0, 8)}</small>
                      </strong>
                      <span>{date(c.opened_at)}</span>
                      <span>
                        {c.scenario_code ? 'Mẫu ' + c.scenario_code : 'Chưa rõ tình huống'} ·{' '}
                        {states[c.state]}
                        {c.has_timeout ? ' · Quá thời gian' : ''}
                      </span>
                      <span className={'op-risk ' + (c.action_risk ?? '')}>
                        {c.action_risk ? actions[c.action_risk] : 'Chưa có hướng dẫn'}
                      </span>
                      <ArrowRight />
                    </button>
                  ))}
              </section>
              {item && (
                <OperatorInvestigation
                  item={item}
                  busy={busy}
                  close={() => {
                    generation.current++
                    lock(false)
                    open(undefined)
                  }}
                  save={() => run((valid) => download(user, item.case_ref, valid))}
                />
              )}
            </>
          )}
        </>
      )}
    </main>
  )
}
