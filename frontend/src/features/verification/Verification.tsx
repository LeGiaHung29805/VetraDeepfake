import { useEffect, useRef, useState, type ReactNode } from 'react'
import {
  ApiError,
  call,
  hasDirectAuth,
  type Observation,
  U,
  W,
  type User,
  type Grants,
} from '../history/server'
import { interval, type Evidence } from '../evidence/manifest'
import { serviceErrorState, type VeeState } from './veeStates'
import './verification.css'

export const codes: Record<string, string> = {
  PRESS: 'Bị thúc giục',
  PAY: 'Yêu cầu chuyển tiền',
  AUTH: 'Yêu cầu mã xác thực',
  FIRST: 'Giao dịch lần đầu',
  MISMATCH: 'Thông tin không khớp',
  APP: 'Cài ứng dụng hoặc mở liên kết',
  RECOVER: 'Khôi phục tài khoản',
  DUBBED: 'Có lồng tiếng',
  REPOST: 'Bản lồng tiếng được đăng lại',
  DISCLOSE: 'Có công bố nguồn',
  UNVERIFIED_ORIGIN: 'Nguồn đáng ngờ',
  CONFLICT: 'Lời xác nhận khác với quan sát',
}
export const actions: Record<string, string> = {
  PAUSE: 'Tạm dừng',
  VERIFY: 'Xác minh thêm',
  INSUFFICIENT: 'Chưa đủ dữ kiện',
  NO_MATCH: 'Chưa khớp quy tắc',
}
export const advice: Record<string, string> = {
  PAUSE: 'Không gửi mã, chuyển tiền hay cài ứng dụng. Gọi lại qua số đã lưu.',
  VERIFY: 'Hãy kiểm tra với người gửi qua một kênh độc lập.',
  INSUFFICIENT: 'Hãy xin bản gốc hoặc hỏi lại người gửi.',
  NO_MATCH: 'Kết quả này không bảo đảm an toàn.',
}
export const values: Record<string, string> = { YES: 'Có', NO: 'Không', UNKNOWN: 'Chưa rõ' }
export const names = (keys: string[]) => keys.map((k) => codes[k] ?? k).join(' · ')
type Fact = { code: string; value: string; fact_id: string; depends_on: string[] }
type Context = {
  version: number
  revision: number
  stopped: boolean
  asked_count: number
  finalized: boolean
  facts: Fact[]
  current_question?: { question_id: string; ordinal: number; reason_code: string }
  pending_proposal?: { proposal_id: string; items: Fact[] }
  vee_state?: string
  consent_version: number
}
type Session = { session_id: string; version: number; state: string; question?: string }
type Report = {
  vee_result_state?: string
  knowledge_update_available?: boolean
  decision?: { revision: number; action: string; reasons: string[] }
  events?: Observation[]
  explanation?: { text_vi?: string }
  knowledge?: {
    label: string | null
    release_id: string | null
    status: 'AVAILABLE' | 'PARTIAL' | 'FALLBACK'
    matched_card: { id: string; version: number; source_id: string; text: string } | null
    match: 'MATCH' | 'NONE'
  }
}
type Revision = {
  revision: number
  action: string
  reason_codes: string[]
  changed_fact_codes: string[]
  finalized_at?: string
}
type HistoryPage = { items: Revision[]; next_cursor?: string }
export type VerificationView = {
  sid?: string
  data?: { s: Session; c: Context; report: Report }
  past: HistoryPage
  error: string
  veeState?: VeeState
  disabled: boolean
  busy: boolean
  expired: boolean
  sent: string
  skipQuestions: boolean
  send: (op: string, fields?: Record<string, unknown>, headers?: Record<string, string>) => void
  reload: () => void
  more: () => void
}
type Props = {
  children?: (view: VerificationView) => ReactNode
  segment?: Evidence
  rid: string
  user: User
  initial?: string
  directAuth: boolean
  locked: boolean
  grants: Grants
  refresh: () => void
  autoStart?: boolean
  manualOnly?: boolean
}

export default function Verification({
  rid,
  children,
  segment,
  user,
  initial,
  directAuth,
  locked,
  grants,
  refresh,
  autoStart = false,
  manualOnly = false,
}: Props) {
  const [sid, setSid] = useState(initial)
  const [data, setData] = useState<{ s: Session; c: Context; report: Report }>()
  const [past, setPast] = useState<HistoryPage>({ items: [] })
  const [error, setError] = useState('')
  const [veeState, setVeeState] = useState<VeeState>()
  useEffect(() => {
    if (veeState !== 'CONTEXT_ACK') return
    const timer = window.setTimeout(() => setVeeState(undefined), 1400)
    return () => window.clearTimeout(timer)
  }, [veeState, data?.c.version])
  const [busy, setBusy] = useState(false)
  const [expired, expire] = useState(false)
  const [code, choose] = useState('PRESS')
  const [value, answer] = useState('YES')
  const [share, allow] = useState(false)
  const [target, select] = useState('ADVICE')
  const [reason, rate] = useState('USEFUL')
  const [sent, receipt] = useState('')
  const generation = useRef(0)
  const busyRef = useRef(busy)
  busyRef.current = busy
  const requests = useRef(new AbortController())
  const retry = useRef<{ payload: string; key: ReturnType<typeof crypto.randomUUID> } | null>(null)
  const path = W + '/verify/sessions/' + sid
  const historyPath = W + '/assessments/' + rid + '/revisions'
  const get = <T,>(url: string) =>
    call<T>(url, 'GET', undefined, user, undefined, undefined, requests.current.signal)
  const c = data?.c,
    d = data?.report.decision
  const disabled = locked || busy
  async function load(id: number) {
    if (!sid) return
    for (let i = 0; i < 3; i++) {
      const s = await get<Session>(path)
      if (id !== generation.current) return
      if (s.state === 'EXPIRED') {
        expire(true)
        setData(undefined)
        return
      }
      const [ctx, report, revs, knowledge] = await Promise.all([
        get<Context>(path + '/context'),
        get<Report>(W + '/jobs/' + rid),
        get<HistoryPage>(historyPath),
        get<NonNullable<Report['knowledge']>>(W + '/assessments/' + rid + '/knowledge'),
      ])
      if (id !== generation.current) return
      if (
        ctx.version !== s.version ||
        ctx.revision !== report.decision?.revision ||
        ctx.revision !== revs.items[0]?.revision
      )
        continue
      setData({ s, c: ctx, report: { ...report, knowledge } })
      setPast(revs)
      return
    }
    throw new ApiError(409, 'Phiên vừa thay đổi. Hãy tải lại.')
  }
  async function run(task: (id: number) => Promise<void>, phase: VeeState = 'WAITING') {
    const id = ++generation.current
    busyRef.current = true
    setBusy(true)
    setError('')
    setVeeState(phase)
    try {
      await task(id)
    } catch (e) {
      if (id !== generation.current) return
      setData(undefined)
      setVeeState(e instanceof ApiError ? serviceErrorState(e.status, e.code) : serviceErrorState())
      if (e instanceof ApiError) {
        if ([401, 403, 404].includes(e.status)) {
          setData(undefined)
          refresh()
          return
        }
        if (e.code === 'SESSION_EXPIRED') {
          expire(true)
          setData(undefined)
          return
        }
        if (e.code === 'CONSENT_CONFLICT') {
          allow(false)
          setError('Quyền vừa thay đổi. Vui lòng kiểm tra và chọn lại trước khi chốt.')
          refresh()
          return
        }
        if (e.code === 'UNSUPPORTED_PIN') {
          retry.current = null
          setError(
            'Hồ sơ này chưa hỗ trợ mở phiên xác minh. Bạn vẫn có thể xem Chi tiết kỹ thuật trong Tùy chọn hồ sơ.',
          )
          return
        }
        if (e.status === 409) {
          retry.current = null
          allow(false)
          setError(
            'Dữ liệu đã thay đổi hoặc thao tác không còn hợp lệ. Kiểm tra lại trước khi gửi.',
          )
          try {
            await load(id)
          } catch {
            if (id === generation.current) setData(undefined)
          }
        } else setError(e.message)
      } else setError('Chưa nhận được phản hồi. Thử lại để kiểm tra kết quả.')
    } finally {
      if (id === generation.current) {
        busyRef.current = false
        setBusy(false)
      }
    }
  }
  useEffect(() => {
    if (initial && !sid) setSid(initial)
  }, [initial, sid])
  // Once a session exists, a metadata refresh must not restart its active command.
  const startMode = sid ? null : manualOnly
  useEffect(() => {
    requests.current = new AbortController()
    if (sid) void run(load)
    else if (autoStart && !initial)
      send('start', {}, startMode ? { 'Verification-Mode': 'MANUAL_ONLY' } : {})
    else {
      busyRef.current = false
      setBusy(false)
    }
    return () => {
      generation.current++
      requests.current.abort()
    }
  }, [sid, user.id, user.csrf_token, autoStart, startMode])
  useEffect(() => {
    if (!sid) return
    const update = () => {
      if (!document.hidden && !busyRef.current) {
        requests.current = new AbortController()
        void run(load)
      }
    }
    const focus = () => {
      if (busyRef.current) return
      setData(undefined)
      update()
    }
    const timer = window.setInterval(update, 15000)
    window.addEventListener('focus', focus)
    document.addEventListener('visibilitychange', focus)
    return () => {
      clearInterval(timer)
      window.removeEventListener('focus', focus)
      document.removeEventListener('visibilitychange', focus)
    }
  }, [sid, user.id, user.csrf_token])
  useEffect(() => {
    allow(false)
  }, [grants.version, c?.version])
  useEffect(() => {
    receipt('')
    select('ADVICE')
  }, [c?.revision])
  function send(
    op: string,
    fields: Record<string, unknown> = {},
    headers: Record<string, string> = {},
  ) {
    void run(
      async (id) => {
        const route =
          op === 'start'
            ? W + '/verify/start'
            : op === 'feedback'
              ? W + '/feedback'
              : op === 'finalize'
                ? W + '/verify/finalize'
                : ['stop', 'reopen'].includes(op)
                  ? path + '/' + op
                  : W + '/verify/answer'
        const payload = JSON.stringify([op, fields, c?.version, headers])
        const key = retry.current?.payload === payload ? retry.current.key : crypto.randomUUID()
        retry.current = { payload, key }
        const body: Record<string, unknown> = { ...fields }
        if (op === 'start' || op === 'feedback') body.request_id = rid
        else {
          body.expected_version = c?.version
          body.client_event_id = key
          if (!['stop', 'reopen'].includes(op)) body.session_id = sid
          if (route.endsWith('/answer')) body.op = op
        }
        const res = await call<Session & { event_id?: string }>(
          route,
          'POST',
          body,
          user,
          key,
          headers,
        )
        if (id !== generation.current) return
        retry.current = null
        if (op === 'start') {
          history.replaceState({ rid, sid: res.session_id, owner: user.id }, '')
          setSid(res.session_id)
        } else if (op === 'feedback') receipt('Đã ghi nhận phản hồi · ' + res.event_id?.slice(0, 8))
        else {
          await load(id)
          if (id === generation.current && ['quick', 'confirm'].includes(op))
            setVeeState('CONTEXT_ACK')
          if (op === 'finalize' || op === 'reopen') refresh()
        }
      },
      op === 'finalize' || op === 'reopen' ? 'RECOMPUTE_ADVICE' : 'WAITING',
    )
  }
  const pending = c?.pending_proposal
  const events = data?.report.events ?? []
  const skipQuestions = directAuth || hasDirectAuth(events)
  const current = skipQuestions ? undefined : c?.current_question
  const eligible = c?.facts.some(
    (f) => f.value === 'YES' && ['AUTH', 'PAY', 'APP', 'RECOVER', 'DUBBED'].includes(f.code),
  )
  const feedbackTarget = target === 'SEGMENT' && !segment ? 'ADVICE' : target
  function revoke() {
    void run(async (id) => {
      await call(
        U + '/assessments/' + rid + '/consents/share_codes',
        'PUT',
        { enabled: false, expected_version: grants.version, notice_version: grants.notice_version },
        user,
      )
      if (id === generation.current) {
        allow(false)
        refresh()
      }
    })
  }
  if (children)
    return children({
      sid,
      data,
      past,
      error,
      veeState: busy || error || veeState === 'CONTEXT_ACK' ? veeState : undefined,
      disabled,
      busy,
      expired,
      sent,
      skipQuestions,
      send,
      reload: () => void run(load),
      more: () =>
        void run(async (id) => {
          const next = await get<HistoryPage>(
            historyPath + '?cursor=' + encodeURIComponent(past.next_cursor!),
          )
          if (id === generation.current) setPast({ ...next, items: [...past.items, ...next.items] })
        }),
    })
  return (
    <section className="verification" aria-label="Xác minh dữ kiện">
      <h3>Xác minh dữ kiện</h3>
      {error && (
        <p role="alert">
          {error}{' '}
          {sid && (
            <button className="link" disabled={disabled} onClick={() => run(load)}>
              Tải lại phiên
            </button>
          )}
        </p>
      )}
      {grants.scopes.share_codes && (
        <button className="link" disabled={disabled} onClick={revoke}>
          Rút quyền góp mã
        </button>
      )}
      {expired ? (
        <p>Phiên xác minh đã hết hạn.</p>
      ) : !sid ? (
        <>
          <p>
            {skipQuestions
              ? 'Hồ sơ này bỏ qua phần hỏi. Bạn có thể tự bổ sung dữ kiện hoặc chốt hướng dẫn ngay.'
              : 'Trả lời tối đa ba câu hoặc tự bổ sung dữ kiện. Điểm kỹ thuật giữ nguyên khi bạn sửa câu trả lời.'}
          </p>
          <div className="verify-actions">
            <button className="primary" disabled={disabled} onClick={() => send('start')}>
              Bắt đầu xác minh
            </button>
            {!skipQuestions && (
              <button
                className="secondary"
                disabled={disabled}
                onClick={() => send('start', {}, { 'Verification-Mode': 'MANUAL_ONLY' })}
              >
                Tự bổ sung
              </button>
            )}
          </div>
        </>
      ) : !c || !d ? (
        !error && <p>Đang tải phiên…</p>
      ) : (
        <>
          <div className={'guidance ' + d.action} aria-live="polite">
            <small>
              Hướng dẫn mẫu · Bản {c.revision} · {c.finalized ? 'Đã chốt' : 'Đang xem xét'}
            </small>
            <h3>{actions[d.action]}</h3>
            <p>{data?.report.explanation?.text_vi ?? advice[d.action]}</p>
            {d.reasons.length > 0 && (
              <p>
                <b>Căn cứ</b> · {names(d.reasons)}
              </p>
            )}
          </div>
          {events.map((e, i) => (
            <p key={e.id + i}>
              Quan sát mẫu · {e.source} · {codes[e.label]} ·{' '}
              {e.polarity === 'DIRECT' ? 'Trực tiếp' : e.polarity}
              {segment?.id === e.id && !e.quality.includes('NO_SEGMENT')
                ? ' · ' + interval(segment)
                : ' · Không có đoạn khớp'}
            </p>
          ))}
          <fieldset disabled={disabled}>
            {c.facts.length > 0 && <h3>Dữ kiện bạn đã xác nhận</h3>}
            {c.facts.map((f) => (
              <div key={f.fact_id} className="fact-line">
                <span>
                  {codes[f.code]} · <b>{values[f.value]}</b>
                  {f.depends_on.length > 0 && (
                    <small>
                      {' '}
                      · Phụ thuộc{' '}
                      {names(
                        c.facts.filter((p) => f.depends_on.includes(p.fact_id)).map((p) => p.code),
                      )}
                    </small>
                  )}
                </span>
                {!c.finalized && (
                  <button
                    className="link"
                    aria-label={'Rút ' + codes[f.code]}
                    onClick={() => {
                      choose(f.code)
                      answer(f.value)
                      send('retract', { fact_id: f.fact_id })
                    }}
                  >
                    Rút để sửa
                  </button>
                )}
              </div>
            ))}
            {!c.finalized && c.facts.length > 0 && (
              <small>
                Rút một dữ kiện cũng rút các câu trả lời phụ thuộc. Chọn lại giá trị ở mục bổ sung.
              </small>
            )}
            {c.finalized ? (
              <div className="verify-actions">
                <button
                  className="secondary"
                  onClick={() => send('reopen', { revision: c.revision })}
                >
                  Mở sửa hướng dẫn
                </button>
              </div>
            ) : (
              <>
                {pending ? (
                  <div className="proposal">
                    <h3>Kiểm tra trước khi xác nhận</h3>
                    {pending.items.map((f) => (
                      <p key={f.code}>
                        {codes[f.code]} · {values[f.value]}
                      </p>
                    ))}
                    <div className="verify-actions">
                      <button
                        className="primary"
                        onClick={() => send('confirm', { proposal_id: pending.proposal_id })}
                      >
                        Xác nhận dữ kiện
                      </button>
                      <button
                        className="secondary"
                        onClick={() => send('reject', { proposal_id: pending.proposal_id })}
                      >
                        Bỏ đề xuất
                      </button>
                    </div>
                  </div>
                ) : (
                  <>
                    {current && data?.s.question ? (
                      <>
                        <h3>
                          Câu {current.ordinal}/3 · {data.s.question}
                        </h3>
                        <div className="verify-actions">
                          {Object.entries(values).map(([k, label]) => (
                            <button
                              className="secondary"
                              key={k}
                              onClick={() =>
                                send('quick', { question_id: current.question_id, value: k })
                              }
                            >
                              {label}
                            </button>
                          ))}
                          <button className="link" onClick={() => send('skip')}>
                            Bỏ qua câu này
                          </button>
                        </div>
                      </>
                    ) : (
                      <p>
                        {skipQuestions
                          ? 'Đã bỏ qua phần hỏi vì có yêu cầu cung cấp mã xác thực.'
                          : c.stopped
                            ? 'Đã dừng hỏi.'
                            : 'Đã hết câu hỏi mẫu.'}{' '}
                        Bạn vẫn có thể bổ sung dữ kiện.
                      </p>
                    )}
                    {!c.stopped && current && (
                      <button className="link" onClick={() => send('stop')}>
                        Dừng hỏi
                      </button>
                    )}
                    <details>
                      <summary>Bổ sung hoặc sửa dữ kiện</summary>
                      <select
                        aria-label="Dữ kiện"
                        value={code}
                        onChange={(e) => choose(e.target.value)}
                      >
                        {Object.entries(codes)
                          .filter(([k]) => k !== 'CONFLICT')
                          .map(([k, label]) => (
                            <option key={k} value={k}>
                              {label}
                            </option>
                          ))}
                      </select>
                      <select
                        aria-label="Giá trị"
                        value={value}
                        onChange={(e) => answer(e.target.value)}
                      >
                        {Object.entries(values).map(([k, label]) => (
                          <option key={k} value={k}>
                            {label}
                          </option>
                        ))}
                      </select>
                      {c.facts.some((f) => f.code === code) ? (
                        <p>Hãy rút giá trị cũ trước khi sửa.</p>
                      ) : (
                        <button
                          className="secondary"
                          onClick={() => send('propose', { text: code + '=' + value })}
                        >
                          Xem đề xuất
                        </button>
                      )}
                    </details>
                    <label className="setting">
                      <input
                        type="checkbox"
                        disabled={!eligible}
                        checked={share && !!eligible}
                        onChange={(e) => allow(e.target.checked)}
                      />
                      Cho phép góp mã chủ đề khi chốt lần này
                    </label>
                    {!eligible && (
                      <small>Chưa có mã đủ điều kiện. Bạn vẫn có thể chốt hướng dẫn.</small>
                    )}
                    <small>
                      Chỉ góp một mã chủ đề đủ điều kiện từ dữ kiện đã xác nhận. Bạn có thể rút sau
                      khi chốt. Không chia sẻ video hoặc hội thoại.
                    </small>
                    <div className="verify-actions">
                      <button
                        className="primary"
                        onClick={() =>
                          send(
                            'finalize',
                            { share_codes: share && !!eligible, include_explanation: true },
                            share
                              ? {
                                  'Consent-Version': String(grants.version),
                                  'Notice-Version': grants.notice_version,
                                }
                              : {},
                          )
                        }
                      >
                        Chốt hướng dẫn
                      </button>
                    </div>
                  </>
                )}
              </>
            )}

            <details>
              <summary>Lịch sử hướng dẫn · {c.revision} bản</summary>
              {past.items.map((v) => (
                <div className="revision" key={v.revision}>
                  <b>
                    Bản {v.revision} · {actions[v.action]}
                  </b>
                  {v.finalized_at && (
                    <p>Đã chốt · {new Date(v.finalized_at).toLocaleString('vi-VN')}</p>
                  )}
                  {v.changed_fact_codes.length > 0 && (
                    <p>Thay đổi · {names(v.changed_fact_codes)}</p>
                  )}
                  <p>Căn cứ · {names(v.reason_codes) || 'Chưa có bằng chứng dương'}</p>
                </div>
              ))}
              {past.next_cursor && (
                <button
                  className="link"
                  onClick={() =>
                    run(async (id) => {
                      const next = await get<HistoryPage>(
                        historyPath + '?cursor=' + encodeURIComponent(past.next_cursor!),
                      )
                      if (id === generation.current)
                        setPast({ ...next, items: [...past.items, ...next.items] })
                    })
                  }
                >
                  Xem bản trước
                </button>
              )}
            </details>
            <details>
              <summary>Phản hồi về bản {c.revision}</summary>
              <select
                aria-label="Mục phản hồi"
                value={feedbackTarget}
                onChange={(e) => select(e.target.value)}
              >
                <option value="ADVICE">Hướng dẫn</option>
                <option value="QUESTION">Câu hỏi</option>
                <option value="TECHNICAL">Kết quả kỹ thuật</option>
                {segment && (
                  <option value="SEGMENT">
                    Đoạn minh họa · {segment.source} · {interval(segment)}
                  </option>
                )}
              </select>
              <select
                aria-label="Lý do phản hồi"
                value={reason}
                onChange={(e) => rate(e.target.value)}
              >
                <option value="USEFUL">Hữu ích</option>
                <option value="WRONG">Chưa đúng</option>
                <option value="MISSING">Còn thiếu</option>
                <option value="MISLEADING">Dễ hiểu nhầm</option>
              </select>
              <button
                className="secondary"
                onClick={() =>
                  send('feedback', {
                    revision: c.revision,
                    target: feedbackTarget,
                    reason,
                    ...(feedbackTarget === 'SEGMENT' ? { evidence_id: segment?.id } : {}),
                  })
                }
              >
                Gửi phản hồi
              </button>
              {sent && <p role="status">{sent}</p>}
            </details>
          </fieldset>
        </>
      )}
    </section>
  )
}
