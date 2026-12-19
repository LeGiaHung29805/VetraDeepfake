import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  ArrowLeft,
  Trash2,
  Check,
  Play,
  Pause,
  ShieldAlert,
  ShieldCheck,
  Send,
  Settings2,
} from 'lucide-react'
import type { Workspace, WorkspaceCase } from '../../shared/workspace'
import Verification, {
  actions,
  advice,
  codes,
  names,
  values,
  type VerificationView,
} from './Verification'
import { hasDirectAuth } from '../history/server'
import { scenarios } from '../scenarios/Scenarios'
import { ServicePlayer } from '../evidence/ServicePlayer'
import { Vee, useEvidenceFocus } from './Vee'
import { knownVeeState, resultState, veeStates, type VeeState } from './veeStates'
import { scopes } from './Consent'
import { ReviewRequest } from '../human-review/ReviewRequest'
import { clock } from '../evidence/manifest'
import { Status } from '../../shared/Status'
import './review.css'
import './service-case.css'

const reasons: Record<string, string> = {
  PRESS:
    'Khi bị thúc giục, bạn có ít thời gian để kiểm tra. Mình muốn biết bạn có đang bị gây áp lực không.',
  MISMATCH: 'Tên người nhận giúp bạn đối chiếu tài khoản với người bạn định giao dịch.',
  FIRST: 'Lần đầu giao dịch có thể cần thêm một bước xác minh với người nhận.',
  AUTH: 'Cần biết có yêu cầu cung cấp mã bí mật để đưa ra hướng dẫn an toàn.',
  PAY: 'Yêu cầu chuyển tiền hoặc đóng phí cần được đối chiếu qua một kênh độc lập.',
  APP: 'Liên kết và ứng dụng có thể tác động đến tài khoản hoặc thiết bị của bạn.',
  DUBBED: 'Video lồng tiếng có thể khác ngữ cảnh gốc. Mình muốn biết bạn đã nhận ra điều đó chưa.',
  REPOST: 'Nguồn đăng lại giúp bạn kiểm tra nội dung có giữ đúng ngữ cảnh không.',
  DISCLOSE: 'Thông báo về nguồn và lồng tiếng giúp người xem hiểu giới hạn của đoạn clip.',
  UNVERIFIED_ORIGIN: 'Xác minh nguồn qua kênh chính thức giúp bạn đánh giá ngữ cảnh của video.',
}
export function ServiceCase({
  workspace,
  rid,
  askByDefault,
}: {
  workspace: Workspace
  rid: string
  askByDefault: boolean
}) {
  const { item, user } = workspace
  const [paused, pause] = useState(false)
  const [remove, setRemove] = useState(false)
  if (!item)
    return (
      <main className="wrap inner">
        <a className="link" href="#lich-su">
          ← Về lịch sử
        </a>
        <Status message={workspace.busy ? 'Đang mở hồ sơ…' : 'Chưa mở được hồ sơ này.'} />
      </main>
    )
  if (item.state !== 'COMPLETED') {
    const state = knownVeeState(item.vee_state) ?? 'WAITING'
    return (
      <main className="wrap inner">
        <a className="link" href="#lich-su">
          ← Về lịch sử
        </a>
        <div className="panel block">
          <div className="companion" data-paused={paused}>
            <Vee state={state} />
            <button
              className="vee-toggle"
              aria-label={paused ? 'Phát hoạt họa Vee' : 'Tạm dừng hoạt họa Vee'}
              onClick={() => pause(!paused)}
            >
              {paused ? <Play /> : <Pause />}
            </button>
          </div>
          <h1>
            {item.state === 'FAILED'
              ? 'Chưa xử lý được video'
              : item.state === 'CANCELLED'
                ? 'Đã hủy hồ sơ'
                : 'Vee đang chuẩn bị video'}
          </h1>
          <p>
            {state === 'DECODE_ERROR'
              ? 'Không giải mã được video này.'
              : item.state === 'QUEUED'
                ? 'Video đang chờ đến lượt phân tích.'
                : item.state === 'RUNNING'
                  ? 'Đang đối chiếu video và chuẩn bị căn cứ.'
                  : 'Bạn có thể chọn một tình huống khác.'}
          </p>
          <p>Mã hồ sơ · {rid.slice(0, 8)}</p>
          <button className="danger" disabled={workspace.busy} onClick={() => setRemove(true)}>
            Hủy và xóa hồ sơ
          </button>
          {remove && (
            <div role="alert">
              <p>Xóa hồ sơ và dừng các thao tác đang chờ?</p>
              <button className="danger" onClick={() => void workspace.erase()}>
                Xác nhận xóa
              </button>
              <button className="link" onClick={() => setRemove(false)}>
                Giữ lại
              </button>
            </div>
          )}
        </div>
      </main>
    )
  }
  return (
    <Verification
      user={user!}
      rid={rid}
      initial={item.session_id}
      directAuth={hasDirectAuth(item.events)}
      locked={workspace.busy}
      grants={item.grants}
      segment={item.manifest?.evidence[0]}
      refresh={workspace.refresh}
    >
      {(view) => (
        <ServiceReview workspace={workspace} item={item} view={view} askByDefault={askByDefault} />
      )}
    </Verification>
  )
}
function ServiceReview({
  workspace,
  item,
  view,
  askByDefault,
}: {
  workspace: Workspace
  item: WorkspaceCase
  view: VerificationView
  askByDefault: boolean
}) {
  const { data, sid, disabled, busy, error, expired, send, skipQuestions } = view
  const ctx = data?.c
  const decision = data?.report.decision
  const question = skipQuestions ? undefined : ctx?.current_question
  const pending = ctx?.pending_proposal
  const done = !!ctx?.finalized
  const step = done ? 3 : !ctx ? 0 : pending || (question && !ctx.stopped) ? 1 : 2
  const player = useRef<HTMLVideoElement>(null)
  const options = useRef<HTMLDialogElement>(null)
  const initial = useRef(false)
  const feed = useRef<HTMLDivElement>(null)
  const [draft, setDraft] = useState('')
  const [paused, pause] = useState(false)
  const [extra, explain] = useState(true)
  const [share, setShare] = useState(false)
  const [remove, setRemove] = useState(false)
  const manifest = item.manifest
  const segment = manifest?.evidence[0]
  const scenario = scenarios.find((s) => s.id === manifest?.sample)
  const tone =
    decision?.action === 'PAUSE'
      ? 'high'
      : decision?.action === 'VERIFY'
        ? 'medium'
        : decision?.action === 'NO_MATCH'
          ? 'low'
          : 'unknown'
  const contextState = knownVeeState(ctx?.vee_state)
  const technicalState = knownVeeState(item.vee_state)
  const decisionState =
    knownVeeState(data?.report.vee_result_state) ?? resultState(decision?.action)
  const veeState: VeeState = expired
    ? 'STALE_RESPONSE'
    : done
      ? decisionState
      : skipQuestions
        ? 'PAUSE'
        : view.veeState
          ? view.veeState
          : !ctx
            ? technicalState === 'RESULT_AVAILABLE' && !manifest
              ? 'EVIDENCE_UNAVAILABLE'
              : (technicalState ?? 'READY')
            : pending
              ? 'VERIFY'
              : step === 1
                ? draft.trim()
                  ? 'WAITING'
                  : 'ASK_CONTEXT'
                : !manifest
                  ? 'EVIDENCE_UNAVAILABLE'
                  : (contextState ?? 'EXPLAIN_EVIDENCE')
  const { focus, setFocus } = useEvidenceFocus(veeState)
  const eligible = ctx?.facts.some(
    (f) => f.value === 'YES' && ['AUTH', 'PAY', 'APP', 'RECOVER', 'DUBBED'].includes(f.code),
  )
  const startSession = () =>
    send('start', {}, askByDefault ? {} : { 'Verification-Mode': 'MANUAL_ONLY' })
  useEffect(() => {
    if (!sid && !initial.current) {
      initial.current = true
      startSession()
    }
  }, [sid])
  useEffect(() => {
    if (pending) setDraft('')
    feed.current?.scrollTo({ top: feed.current.scrollHeight })
  }, [ctx?.version])
  useEffect(() => setShare(false), [item.grants.version, ctx?.version])
  function propose(e: FormEvent) {
    e.preventDefault()
    if (draft.trim()) send('propose', { text: draft.trim() })
  }
  function finalize() {
    send(
      'finalize',
      { share_codes: share && !!eligible, include_explanation: extra },
      share && eligible
        ? {
            'Consent-Version': String(item.grants.version),
            'Notice-Version': item.grants.notice_version,
          }
        : {},
    )
  }
  return (
    <main className="wrap case-view in-context service-case">
      <div className="row case-actions">
        <a className="link" href="#lich-su">
          <ArrowLeft />
          Quay lại
        </a>
        <button className="danger" onClick={() => setRemove(true)}>
          <Trash2 />
          Xóa hồ sơ
        </button>
      </div>
      <div className="row case-title">
        <h1>{scenario?.title ?? 'Cùng Vee xác minh'}</h1>
        <span className="badge">Mô phỏng</span>
      </div>
      <ol className="steps">
        {['Mở video', 'Bổ sung', 'Xác nhận', 'Kết quả'].map((label, i) => (
          <li
            key={label}
            className={step >= i ? 'active' : ''}
            aria-current={step === i ? 'step' : undefined}
          >
            <span>{step > i ? <Check /> : i + 1}</span>
            {label}
          </li>
        ))}
      </ol>
      {skipQuestions && (
        <div className="safety" role="alert">
          <ShieldAlert />
          <div>
            <strong>Không chia sẻ mã OTP.</strong>
            <p>
              Đoạn video có yêu cầu cung cấp mã xác thực. Bạn có thể dừng trao đổi và kiểm tra qua
              kênh chính thức.
            </p>
          </div>
        </div>
      )}
      <div className="work context-step">
        <div className="case-player">
          {manifest ? (
            <ServicePlayer
              key={[item.request_id, workspace.user!.id, item.grants.scopes.media].join(':')}
              manifest={manifest}
              user={workspace.user!}
              player={player}
              onInspect={setFocus}
              onLostAccess={workspace.refresh}
            />
          ) : (
            <div className="panel watch">
              <h2>Chưa có bằng chứng để ghép video</h2>
              <p>Bạn vẫn có thể đọc hướng dẫn và tự bổ sung ngữ cảnh.</p>
            </div>
          )}
        </div>
        <section
          className={'panel chat service-chat ' + (done ? tone : '')}
          aria-label="Trò chuyện với Vee"
        >
          <div className="companion" data-paused={paused}>
            <Vee state={veeState} focus={focus} />
            <button
              className="vee-toggle"
              aria-label={paused ? 'Phát hoạt họa Vee' : 'Tạm dừng hoạt họa Vee'}
              onClick={() => pause(!paused)}
            >
              {paused ? <Play /> : <Pause />}
            </button>
          </div>
          {segment && (
            <button
              className="quote-link"
              aria-label="Đối chiếu lời nhắn"
              onClick={() => {
                const el = player.current
                if (el?.src) {
                  el.pause()
                  el.currentTime = segment.start_ms / 1000
                  el.focus()
                }
              }}
            >
              <Play />
              <span className="quote-label">Đối chiếu lời nhắn · </span>
              {clock(segment.start_ms)}
            </button>
          )}
          {error && (
            <p className="service-inline-error" role="alert">
              {error}
              <button className="link" disabled={disabled} onClick={view.reload}>
                Tải lại phiên
              </button>
            </p>
          )}
          {expired ? (
            <div className="conversation">
              <h2>Phiên đã hết hạn</h2>
              <p>Bạn có thể quay về lịch sử để mở hồ sơ còn hiệu lực.</p>
            </div>
          ) : !ctx ? (
            <div className="conversation">
              <p className="bubble">
                {busy
                  ? 'Vee đang mở phiên xác minh…'
                  : technicalState === 'ABSTAIN' ||
                      technicalState === 'PARTIAL_VISUAL' ||
                      technicalState === 'PARTIAL_AUDIO'
                    ? veeStates[technicalState].title + '. Bạn vẫn có thể bổ sung ngữ cảnh.'
                    : 'Cùng xem lại video và bổ sung những điều bạn biết.'}
              </p>
              {!busy && (
                <button className="primary" disabled={disabled} onClick={startSession}>
                  Bắt đầu xác minh
                </button>
              )}
            </div>
          ) : done && decision ? (
            <div className="conclusion">
              <div className="rating" tabIndex={-1} aria-live="polite">
                <ShieldCheck />
                <div>
                  <small>Việc nên làm tiếp theo</small>
                  <h2>{actions[decision.action]}</h2>
                </div>
              </div>
              <div
                className="result-details"
                role="region"
                aria-label="Giải thích và khuyến cáo"
                tabIndex={0}
              >
                {data.report.knowledge_update_available && (
                  <p data-vee-notice="KN_UPDATED">
                    {veeStates.KN_UPDATED.title}. Hồ sơ này dùng bản tri thức đã ghi khi tiếp nhận.
                  </p>
                )}
                {(technicalState === 'ABSTAIN' ||
                  technicalState === 'PARTIAL_VISUAL' ||
                  technicalState === 'PARTIAL_AUDIO') && (
                  <small>{veeStates[technicalState].title}.</small>
                )}
                <p>{data.report.explanation?.text_vi ?? advice[decision.action]}</p>
                {data.report.knowledge && (
                  <details className="knowledge-source" data-testid="knowledge-source">
                    <summary>
                      Nguồn hướng dẫn · {data.report.knowledge.label ?? 'Bộ cơ bản'}
                    </summary>
                    <p>
                      {data.report.knowledge.status === 'AVAILABLE'
                        ? 'Đang dùng bộ hướng dẫn đã duyệt, ghim theo hồ sơ.'
                        : 'Một phần nguồn chưa dùng được. Hướng dẫn cơ bản vẫn được áp dụng.'}
                    </p>
                    {data.report.knowledge.matched_card ? (
                      <p>
                        Thẻ {data.report.knowledge.matched_card.id} · Bản{' '}
                        {data.report.knowledge.matched_card.version}
                        {' · '}Nguồn {data.report.knowledge.matched_card.source_id}
                      </p>
                    ) : (
                      <p>Chưa có thẻ bổ sung khớp với bản hướng dẫn này.</p>
                    )}
                    <small>Đổi bộ hướng dẫn không thay đổi điểm kỹ thuật của video.</small>
                  </details>
                )}
                <details open>
                  <summary>Vì sao?</summary>
                  <p>{names(decision.reasons) || 'Chưa có căn cứ phù hợp để kết luận thêm.'}</p>
                  <small>
                    Hướng dẫn dựa trên căn cứ và dữ kiện đã xác nhận. Không xác minh danh tính hay ý
                    định người gửi.
                  </small>
                </details>
                <details>
                  <summary>Những điều bạn đã xác nhận</summary>
                  {ctx.facts.length ? (
                    ctx.facts.map((f) => (
                      <p key={f.fact_id}>
                        {codes[f.code] ?? f.code} · {values[f.value]}
                      </p>
                    ))
                  ) : (
                    <p>Không có dữ kiện tự khai.</p>
                  )}
                </details>
              </div>
              <div className="result-actions">
                <button
                  className="primary"
                  disabled={disabled}
                  onClick={() => send('reopen', { revision: ctx.revision })}
                >
                  Sửa ngữ cảnh
                </button>
                <a className="secondary" href="#lich-su">
                  Về lịch sử
                </a>
                <button className="link" onClick={() => options.current?.showModal()}>
                  Tùy chọn hồ sơ
                </button>
              </div>
            </div>
          ) : (
            <>
              <div className="conversation" ref={feed} aria-live="polite">
                <p className="bubble">
                  {segment
                    ? 'Cùng xem lại lời nhắn trong video và bổ sung những điều bạn biết.'
                    : 'Mẫu này thiếu tín hiệu để trích dẫn. Mình chỉ hỏi thêm những điều bạn biết.'}
                </p>
                {ctx.facts.map((f) => (
                  <div className="bubble reply" key={f.fact_id}>
                    {codes[f.code] ?? f.code} · {values[f.value]}
                  </div>
                ))}
                {pending ? (
                  <div className="bubble check">
                    <h2>Mình hiểu như thế này</h2>
                    {pending.items.map((f, i) => (
                      <p key={f.code + i}>
                        {codes[f.code] ?? f.code} · {values[f.value]}
                      </p>
                    ))}
                    <small>Chỉ dùng khi bạn xác nhận.</small>
                  </div>
                ) : question && !ctx.stopped ? (
                  <div className="bubble ask">
                    <h2>{data.s.question}</h2>
                    <small>Câu {question.ordinal}/3</small>
                  </div>
                ) : (
                  <div className="bubble check">
                    <h2>Kiểm tra lại ngữ cảnh</h2>
                    <p>
                      {skipQuestions
                        ? 'Đã bỏ qua phần hỏi vì có yêu cầu cung cấp mã xác thực.'
                        : ctx.stopped
                          ? 'Đã dừng hỏi.'
                          : 'Mình đã ghi nhận các câu trả lời của bạn.'}{' '}
                      Bạn có thể bổ sung hoặc rút dữ kiện trước khi xem kết quả.
                    </p>
                    {ctx.facts.map((f) => (
                      <p key={f.fact_id}>
                        {codes[f.code] ?? f.code} · {values[f.value]}{' '}
                        <button
                          className="link"
                          disabled={disabled}
                          onClick={() => send('retract', { fact_id: f.fact_id })}
                        >
                          Rút {codes[f.code] ?? f.code}
                        </button>
                      </p>
                    ))}
                  </div>
                )}
              </div>
              <div className="compose">
                <div className="service-compose-top">
                  {question && (
                    <details>
                      <summary>Vì sao Vee hỏi?</summary>
                      <p>
                        {reasons[question.reason_code] ??
                          'Câu hỏi giúp đối chiếu ngữ cảnh video qua thông tin bạn xác nhận.'}
                      </p>
                    </details>
                  )}
                  <button className="link" onClick={() => options.current?.showModal()}>
                    Tùy chọn hồ sơ
                  </button>
                </div>
                <fieldset disabled={disabled}>
                  {pending ? (
                    <div className="actions">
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
                        Sửa câu trả lời
                      </button>
                    </div>
                  ) : question && !ctx.stopped ? (
                    <div className="actions">
                      {Object.entries(values).map(([value, label]) => (
                        <button
                          key={value}
                          className="secondary"
                          onClick={() =>
                            send('quick', { question_id: question.question_id, value })
                          }
                        >
                          {label}
                        </button>
                      ))}
                    </div>
                  ) : null}
                  {!pending && (
                    <form onSubmit={propose}>
                      <textarea
                        aria-label="Trả lời Vee"
                        value={draft}
                        maxLength={1000}
                        onChange={(e) => setDraft(e.target.value)}
                        placeholder="Nhập câu trả lời ngắn…"
                      />
                      <button aria-label="Gửi câu trả lời" disabled={!draft.trim()}>
                        <Send />
                      </button>
                    </form>
                  )}
                  <small>Trả lời ngắn, không nhập mật khẩu hay mã OTP.</small>
                  {question && !ctx.stopped && !pending ? (
                    <div className="row">
                      <button className="link" onClick={() => send('stop')}>
                        Dừng hỏi
                      </button>
                      <button className="link" onClick={() => send('skip')}>
                        Bỏ qua câu này
                      </button>
                    </div>
                  ) : null}
                  {!question && !pending && (
                    <>
                      <label className="setting">
                        <input
                          type="checkbox"
                          checked={extra}
                          onChange={(e) => explain(e.target.checked)}
                        />
                        Kèm giải thích khi xem kết quả
                      </label>
                      <label className="setting">
                        <input
                          type="checkbox"
                          checked={share && !!eligible}
                          disabled={!eligible}
                          onChange={(e) => setShare(e.target.checked)}
                        />
                        Cho phép góp mã chủ đề khi chốt lần này
                      </label>
                      <small>
                        Chỉ góp mã chủ đề đủ điều kiện. Không chia sẻ video hoặc hội thoại.
                      </small>
                      <button className="primary finish" onClick={finalize}>
                        Xem kết quả
                      </button>
                    </>
                  )}
                </fieldset>
              </div>
            </>
          )}
        </section>
      </div>
      <dialog className="case-options" ref={options} aria-label="Tùy chọn hồ sơ">
        <div className="row">
          <h2>
            <Settings2 />
            Tùy chọn hồ sơ
          </h2>
          <button className="secondary" onClick={() => options.current?.close()}>
            Đóng
          </button>
        </div>
        <CaseOptions workspace={workspace} item={item} view={view} />
      </dialog>
      <ConfirmErase open={remove} close={() => setRemove(false)} workspace={workspace} />
    </main>
  )
}
function CaseOptions({
  workspace,
  item,
  view,
}: {
  workspace: Workspace
  item: WorkspaceCase
  view: VerificationView
}) {
  const [target, setTarget] = useState('ADVICE')
  const [reason, setReason] = useState('USEFUL')
  const ctx = view.data?.c
  const segment = item.manifest?.evidence[0]
  const report = ctx?.finalized
    ? {
        request_id: item.request_id,
        simulated: item.simulated,
        model_version: item.technical?.model_version ?? null,
        p1: item.technical?.p1 ?? null,
        revision: ctx.revision,
        action: view.data?.report.decision?.action,
        reason_codes: view.data?.report.decision?.reasons ?? [],
      }
    : undefined
  function download() {
    if (!report) return
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' }),
    )
    const a = document.createElement('a')
    a.href = url
    a.download = 'vetra-' + item.request_id.slice(0, 8) + '.json'
    a.click()
    setTimeout(() => URL.revokeObjectURL(url), 1000)
  }
  return (
    <>
      <details>
        <summary>Chi tiết kỹ thuật</summary>
        <p>
          {item.technical?.p1 === null || !item.technical
            ? 'Chưa đủ tín hiệu để đánh giá.'
            : 'Điểm kỹ thuật mẫu ' + item.technical.p1.toLocaleString('vi-VN')}
        </p>
        <p>
          {item.technical?.mode} · {item.technical?.model_version}
        </p>
        <small>
          Điểm này mô tả tín hiệu kỹ thuật của mẫu, không xác minh danh tính hay mức an toàn.
        </small>
        <p>Mã hồ sơ · {item.request_id}</p>
      </details>
      <h3>Quyền riêng tư của hồ sơ</h3>
      <p>Các quyền đều là tùy chọn. Bật quyền không khôi phục dữ liệu đã hết hạn.</p>
      {(Object.keys(scopes) as (keyof typeof scopes)[]).map((scope) => (
        <label className="setting" key={scope}>
          <input
            type="checkbox"
            checked={item.grants.scopes[scope]}
            disabled={workspace.busy}
            onChange={() => void workspace.toggle(scope)}
          />
          {scopes[scope]}
        </label>
      ))}
      {item.grants.scopes.share_codes && (
        <button
          className="link"
          disabled={workspace.busy}
          onClick={() => void workspace.toggle('share_codes')}
        >
          Rút quyền góp mã
        </button>
      )}
      <details>
        <summary>Lịch sử quyền · {item.grants.version}</summary>
        {item.grants.history.map((h) => (
          <p key={h.receipt_id}>
            {h.enabled ? 'Đã bật' : 'Đã tắt'} ·{' '}
            {h.scope === 'share_codes' ? 'Góp mã' : scopes[h.scope]} ·{' '}
            {new Date(h.changed_at).toLocaleString('vi-VN')}
          </p>
        ))}
      </details>
      {ctx && (
        <details>
          <summary>Lịch sử hướng dẫn · {ctx.revision} bản</summary>
          {view.past.items.map((r) => (
            <div className="revision" key={r.revision}>
              <b>
                Bản {r.revision} · {r.finalized_at ? actions[r.action] : 'Đang bổ sung'}
              </b>
              {r.finalized_at && (
                <p>Đã chốt · {new Date(r.finalized_at).toLocaleString('vi-VN')}</p>
              )}
              <p>Thay đổi · {names(r.changed_fact_codes) || 'Không có dữ kiện thay đổi'}</p>
              <p>Căn cứ · {names(r.reason_codes) || 'Chưa có bằng chứng dương'}</p>
            </div>
          ))}
          {view.past.next_cursor && (
            <button className="link" onClick={view.more} disabled={view.disabled}>
              Xem bản trước
            </button>
          )}
        </details>
      )}
      {report && (
        <details>
          <summary>Xem trước bản rút gọn</summary>
          <p>Chỉ gồm mã hồ sơ và kết quả có cấu trúc. Không có video, tên tệp hay lời bạn nhập.</p>
          <pre>{JSON.stringify(report, null, 2)}</pre>
          <button className="secondary" onClick={download}>
            Tải bản rút gọn
          </button>
        </details>
      )}
      {ctx && (
        <details>
          <summary>Phản hồi về bản {ctx.revision}</summary>
          <select
            aria-label="Mục phản hồi"
            value={target}
            onChange={(e) => setTarget(e.target.value)}
          >
            <option value="ADVICE">Hướng dẫn</option>
            <option value="QUESTION">Câu hỏi</option>
            <option value="TECHNICAL">Kết quả kỹ thuật</option>
            {segment && <option value="SEGMENT">Đoạn minh họa · {segment.source}</option>}
          </select>
          <select
            aria-label="Lý do phản hồi"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
          >
            <option value="USEFUL">Hữu ích</option>
            <option value="WRONG">Chưa đúng</option>
            <option value="MISSING">Còn thiếu</option>
            <option value="MISLEADING">Dễ hiểu nhầm</option>
          </select>
          <button
            className="secondary"
            disabled={view.disabled}
            onClick={() =>
              view.send('feedback', {
                revision: ctx.revision,
                target,
                reason,
                ...(target === 'SEGMENT' && segment ? { evidence_id: segment.id } : {}),
              })
            }
          >
            Gửi phản hồi
          </button>
          {view.sent && <p role="status">{view.sent}</p>}
        </details>
      )}
      {ctx && (
        <ReviewRequest
          rid={item.request_id}
          user={workspace.user!}
          version={ctx.version}
          grantsVersion={item.grants.version}
        />
      )}
    </>
  )
}

function ConfirmErase({
  open,
  close,
  workspace,
}: {
  open: boolean
  close: () => void
  workspace: Workspace
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    if (open) dialog.current?.showModal()
    else dialog.current?.close()
  }, [open])
  return (
    <dialog
      className="service-confirm"
      ref={dialog}
      role="alertdialog"
      aria-label="Xóa hồ sơ"
      onCancel={close}
    >
      <h2>Xóa hồ sơ và thu hồi mọi quyền?</h2>
      <p>Hồ sơ sẽ không còn trong lịch sử. Tiến trình đang chờ cũng được dừng.</p>
      <button className="danger" disabled={workspace.busy} onClick={() => void workspace.erase()}>
        Xác nhận xóa
      </button>
      <button className="secondary" onClick={close}>
        Giữ lại
      </button>
    </dialog>
  )
}
