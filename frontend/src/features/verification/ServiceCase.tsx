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
import { InferenceSignals } from '../evidence/InferenceSignals'
import { Vee, useEvidenceFocus } from './Vee'
import { knownVeeState, resultState, veeStates, type VeeState } from './veeStates'
import { scopes } from './Consent'
import { ReviewRequest } from '../human-review/ReviewRequest'
import { clock } from '../evidence/manifest'
import { Status } from '../../shared/Status'
import './review.css'
import './service-case.css'
import { RetentionDetails } from '../../shared/retention'
import { ServiceVeeCase } from './ServiceVeeCase'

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
  if (item.vee_protocol && user)
    return <ServiceVeeCase key={item.vee_protocol} workspace={workspace} item={item} askByDefault={askByDefault} />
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
          <RetentionDetails value={item.retention} />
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
      autoStart
      manualOnly={!askByDefault}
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
  const { data, disabled, busy, error, expired, send, skipQuestions } = view
  const ctx = data?.c
  const decision = data?.report.decision
  const question = skipQuestions ? undefined : ctx?.current_question
  const pending = ctx?.pending_proposal
  const done = !!ctx?.finalized
  const step = done ? 3 : !ctx ? 0 : question && !ctx.stopped ? 1 : 2
  const player = useRef<HTMLVideoElement>(null)
  const options = useRef<HTMLDialogElement>(null)
  const feed = useRef<HTMLDivElement>(null)
  const phaseHeading = useRef<HTMLHeadingElement>(null)
  const whyQuestion = useRef<HTMLDialogElement>(null)
  const addContext = useRef<HTMLDialogElement>(null)
  const [videoReady, setVideoReady] = useState(false)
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
    feed.current?.scrollTo({ top: 0 })
    if (step > 0) phaseHeading.current?.focus({ preventScroll: true })
  }, [step, question?.question_id, pending?.proposal_id])
  useEffect(() => setShare(false), [item.grants.version, ctx?.version])
  function propose(e: FormEvent) {
    e.preventDefault()
    if (!draft.trim() || disabled) return
    addContext.current?.close()
    send('propose', { text: draft.trim() })
  }
  const reply = (
    <form className="vee-reply-form" onSubmit={propose}>
      <textarea
        aria-label="Trả lời Vee"
        aria-describedby="vee-reply-hint"
        value={draft}
        maxLength={350}
        onChange={(event) => setDraft(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
            event.preventDefault()
            event.currentTarget.form?.requestSubmit()
          }
        }}
        placeholder="Nhập câu trả lời ngắn…"
      />
      <button aria-label="Gửi câu trả lời" disabled={!draft.trim()}>
        <Send />
      </button>
    </form>
  )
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
            <p>Hãy liên lạc qua kênh chính thức để kiểm tra yêu cầu.</p>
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
              onReady={setVideoReady}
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
              aria-label={'Xem lời nhắn tại ' + clock(segment.start_ms)}
              disabled={!videoReady}
              onClick={() => {
                const el = player.current
                if (el?.src) {
                  el.pause()
                  el.currentTime = segment.start_ms / 1000
                  el.focus({ preventScroll: true })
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
          {(!ctx || expired) && (
            <div className="service-compose-top">
              <button className="link" onClick={() => options.current?.showModal()}>
                Tùy chọn hồ sơ
              </button>
            </div>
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
                  <small>Khuyến cáo</small>
                  <h2 ref={phaseHeading} tabIndex={-1}>
                    {actions[decision.action]}
                  </h2>
                </div>
              </div>
              <div
                className="result-details"
                role="region"
                aria-label="Giải thích và khuyến cáo"
                tabIndex={0}
              >
                <p className="service-advice">
                  {advice[decision.action] ?? 'Hãy xác minh yêu cầu trước khi làm theo.'}
                </p>
                <details open>
                  <summary>Vì sao?</summary>
                  <p>{names(decision.reasons) || 'Chưa có căn cứ phù hợp để kết luận thêm.'}</p>
                  <small>
                    Hướng dẫn dựa trên căn cứ và dữ kiện đã xác nhận. Không xác minh danh tính hay ý
                    định người gửi.
                  </small>
                </details>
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
                    {data.report.explanation?.text_vi && <p>{data.report.explanation.text_vi}</p>}
                  </details>
                )}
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
                  className="secondary"
                  disabled={disabled}
                  onClick={() => send('reopen', { revision: ctx.revision })}
                >
                  Sửa ngữ cảnh
                </button>
                <a className="primary" href="#lich-su">
                  Về lịch sử
                </a>
                <button className="link" onClick={() => options.current?.showModal()}>
                  Tùy chọn hồ sơ
                </button>
              </div>
            </div>
          ) : (
            <>
              <div
                className="conversation"
                ref={feed}
                aria-label={step === 2 ? 'Dữ kiện đã ghi nhận' : 'Hội thoại'}
              >
                {pending ? (
                  <div className="bubble check">
                    <h2 ref={phaseHeading} tabIndex={-1}>
                      Mình hiểu như thế này
                    </h2>
                    {pending.items.map((fact) => (
                      <p key={fact.code}>
                        {codes[fact.code] ?? fact.code} · {values[fact.value]}
                      </p>
                    ))}
                    <small>Chỉ dùng khi bạn xác nhận.</small>
                  </div>
                ) : question && !ctx.stopped ? (
                  <div className="bubble ask">
                    <small>Câu {question.ordinal}</small>
                    <h2 ref={phaseHeading} tabIndex={-1}>
                      {data.s.question ?? 'Câu hỏi đã thay đổi. Hãy tải lại phiên.'}
                    </h2>
                  </div>
                ) : (
                  <div className="service-confirmation">
                    <h2 ref={phaseHeading} tabIndex={-1}>
                      Kiểm tra lại ngữ cảnh
                    </h2>
                    {ctx.facts.length ? (
                      <ul>
                        {ctx.facts.map((fact) => (
                          <li key={fact.fact_id}>
                            <span>
                              {codes[fact.code] ?? fact.code} <strong>{values[fact.value]}</strong>
                            </span>
                            <button
                              className="link"
                              aria-label={'Rút ' + (codes[fact.code] ?? fact.code)}
                              disabled={disabled}
                              onClick={() => send('retract', { fact_id: fact.fact_id })}
                            >
                              Rút
                            </button>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p>Chưa có thông tin bạn xác nhận. Vee sẽ dùng căn cứ sẵn có trong video.</p>
                    )}
                  </div>
                )}
                {step === 1 && ctx.facts.length > 0 && (
                  <details className="service-previous">
                    <summary>Đã trả lời · {ctx.facts.length}</summary>
                    {ctx.facts.map((fact) => (
                      <p key={fact.fact_id}>
                        {codes[fact.code] ?? fact.code} · {values[fact.value]}
                      </p>
                    ))}
                  </details>
                )}
              </div>
              <div className="compose">
                <div className="service-compose-top">
                  {question && !pending && (
                    <button
                      className="link"
                      aria-haspopup="dialog"
                      onClick={() => whyQuestion.current?.showModal()}
                    >
                      Vì sao Vee hỏi?
                    </button>
                  )}
                  <button
                    className="link"
                    aria-haspopup="dialog"
                    onClick={() => options.current?.showModal()}
                  >
                    Tùy chọn hồ sơ
                  </button>
                </div>
                <fieldset disabled={disabled}>
                  {pending ? (
                    <div className="actions">
                      <button
                        className="primary"
                        onClick={() => {
                          setDraft('')
                          send('confirm', { proposal_id: pending.proposal_id })
                        }}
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
                  ) : step === 1 && question ? (
                    <>
                      <div className="actions">
                        {Object.entries(values).map(([value, label]) => (
                          <button
                            key={value}
                            className="secondary"
                            disabled={!data.s.question}
                            onClick={() => {
                              setDraft('')
                              send('quick', { question_id: question.question_id, value })
                            }}
                          >
                            {label}
                          </button>
                        ))}
                      </div>
                      {reply}
                      <small id="vee-reply-hint">Đừng nhập mật khẩu hoặc mã OTP.</small>
                      <div className="row">
                        <button
                          className="link"
                          onClick={() => {
                            setDraft('')
                            send('stop')
                          }}
                        >
                          Dừng hỏi
                        </button>
                        <button
                          className="link"
                          onClick={() => {
                            setDraft('')
                            send('skip')
                          }}
                        >
                          Bỏ qua câu này
                        </button>
                      </div>
                    </>
                  ) : (
                    <div className="actions confirm-actions">
                      <button
                        className="secondary"
                        aria-haspopup="dialog"
                        onClick={() => addContext.current?.showModal()}
                      >
                        Bổ sung thông tin
                      </button>
                      <button className="primary" onClick={finalize}>
                        Xem kết quả
                      </button>
                    </div>
                  )}
                </fieldset>
              </div>
            </>
          )}
        </section>
      </div>
      <dialog className="case-options" ref={whyQuestion} aria-labelledby="vee-why-title">
        <h2 id="vee-why-title">Vì sao Vee hỏi?</h2>
        <p>
          {question &&
            (reasons[question.reason_code] ??
              'Câu hỏi giúp đối chiếu ngữ cảnh video qua thông tin bạn xác nhận.')}
        </p>
        <button className="primary" onClick={() => whyQuestion.current?.close()}>
          Tiếp tục trả lời
        </button>
      </dialog>
      {step === 2 && !pending && (
        <dialog className="case-options" ref={addContext} aria-labelledby="vee-add-title">
          <h2 id="vee-add-title">Bổ sung thông tin</h2>
          <p id="vee-reply-hint">Gõ điều bạn biết về lời nhắn. Đừng nhập mật khẩu hoặc mã OTP.</p>
          <fieldset disabled={disabled}>{reply}</fieldset>
          <button className="secondary" onClick={() => addContext.current?.close()}>
            Đóng
          </button>
        </dialog>
      )}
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
        <RetentionDetails value={item.retention} />
        {ctx && !done && (
          <details className="result-preferences">
            <summary>Tùy chọn kết quả</summary>
            <label className="setting">
              <input type="checkbox" checked={extra} onChange={(e) => explain(e.target.checked)} />
              Kèm giải thích khi xem kết quả
            </label>
            {eligible && (
              <>
                <label className="setting">
                  <input
                    type="checkbox"
                    checked={share}
                    onChange={(e) => setShare(e.target.checked)}
                  />
                  Cho phép góp mã chủ đề khi chốt lần này
                </label>
                <p>Chỉ góp mã chủ đề. Video và hội thoại không được gửi kèm.</p>
              </>
            )}
          </details>
        )}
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
        {item.state === 'COMPLETED' && workspace.user ? (
          <InferenceSignals
            user={workspace.user}
            requestId={item.request_id}
            lost={() => void workspace.refresh()}
          />
        ) : (
          <p>Chưa có kết quả kỹ thuật đã lưu.</p>
        )}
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
          <p>
            {actions[report.action ?? ''] ?? 'Chưa có hướng dẫn'} · Bản {report.revision}
          </p>
          {report.reason_codes.length > 0 && <p>{names(report.reason_codes)}</p>}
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
