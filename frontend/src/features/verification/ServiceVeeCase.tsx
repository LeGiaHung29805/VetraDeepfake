import { useEffect, useRef, useState, type FormEvent } from 'react'
import type { Workspace, WorkspaceCase } from '../../shared/workspace'
import { RetentionDetails } from '../../shared/retention'
import { Status } from '../../shared/Status'
import { ServicePlayer } from '../evidence/ServicePlayer'
import { InferenceSignals } from '../evidence/InferenceSignals'
import { hasDirectAuth } from '../history/server'
import { scopes } from './Consent'
import { Vee } from './Vee'
import { VeeLookup } from './VeeLookup'
import { VeeMemory } from './VeeMemory'
import { VeeDraft } from './VeeDraft'
import { canSuggest, type Edit } from './veeContext'
import { resultState } from './veeStates'
import { useVeeSession, type ExplainScenario, type VeeQuestion, type VeeTopic } from './veeSession'
import './service-vee.css'

const actionLabel = {
  PAUSE: 'Tạm dừng',
  VERIFY: 'Cần xác minh',
  INSUFFICIENT: 'Chưa đủ dữ kiện',
  NO_MATCH: 'Chưa thấy dấu hiệu thuộc quy tắc cảnh báo',
}
const explainFallback: Record<string, string> = {
  INVALID_GROUNDING: 'Lời giải thích không khớp căn cứ. Vee giữ hướng dẫn hiện tại.',
  SCHEMA_INVALID: 'Lời giải thích không đúng định dạng. Vee giữ hướng dẫn hiện tại.',
  TIMEOUT: 'Đã hết thời gian chờ giải thích thêm. Vee giữ hướng dẫn hiện tại.',
  SOURCE_REVOKED: 'Căn cứ giải thích đã được thu hồi. Vee giữ hướng dẫn hiện tại.',
  STALE_REVISION: 'Dữ kiện đã thay đổi. Vee giữ hướng dẫn hiện tại.',
  ADAPTER_ERROR: 'Vee chưa tạo được lời giải thích. Bạn vẫn có thể dùng hướng dẫn hiện tại.',
  DISABLED: 'Giải thích thêm đang tắt. Vee giữ hướng dẫn hiện tại.',
}

const topics: [VeeTopic | '', string][] = [
  ['', 'Tiếp tục với dữ kiện hiện có'],
  ['AUTH', 'Mã xác thực hoặc mật khẩu'],
  ['PAYMENT', 'Thanh toán hoặc chuyển tiền'],
  ['INSTALL', 'Cài đặt ứng dụng'],
  ['SCREEN', 'Chia sẻ màn hình khi được hỗ trợ'],
]

export function ServiceVeeCase({
  workspace,
  item,
  askByDefault,
}: {
  workspace: Workspace
  item: WorkspaceCase
  askByDefault: boolean
}) {
  const enabled = item.vee_protocol === 'V2'
  const session = useVeeSession(item.request_id, workspace.user!, enabled, item.state)
  const [topic, setTopic] = useState<VeeTopic | ''>('')
  const [erase, setErase] = useState(false)
  const [explainFor, setExplainFor] = useState<string>()
  const [explainScenario, setExplainScenario] = useState<ExplainScenario>('SUCCESS')
  const wantsExplain = explainFor === item.request_id
  const [editIssue, setEditIssue] = useState<number>()
  const player = useRef<HTMLVideoElement>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  const retryAction = useRef<HTMLButtonElement>(null)
  const reloadAction = useRef<HTMLButtonElement>(null)
  const editTrigger = useRef<HTMLButtonElement>(null)
  const startedFocus = session.focus
  useEffect(() => {
    if (startedFocus) (retryAction.current ?? reloadAction.current ?? heading.current)?.focus()
  }, [startedFocus])

  if (session.phase === 'denied')
    return (
      <main className="wrap inner">
        <h1 ref={heading} tabIndex={-1}>Hồ sơ không còn khả dụng</h1>
        <p role="alert">Phiên đã hết hạn hoặc bạn cần đăng nhập lại để xác minh quyền xem.</p>
        <a href="#lich-su">Về lịch sử hồ sơ</a>
        <button className="link" onClick={() => location.reload()}>
          Kiểm tra lại quyền truy cập
        </button>
      </main>
    )

  const data = session.data
  const emergency = hasDirectAuth(item.events) || data?.decision.action === 'PAUSE'
  const draft = session.draft
  const picking = draft?.mode === 'PICK'
  const hideDetails = !!data?.context && (!!draft || session.busy)
  const explanation = emergency || hideDetails ? null : data?.explanation
  const originalQuestion = data?.question
  const editing = data?.answers.find((answer) => answer.issue === (picking ? draft.issue : editIssue))
  const editQuestion = editing?.edit_question
  const question =
    editQuestion ??
    (originalQuestion && (!originalQuestion.active || (!emergency && askByDefault))
      ? originalQuestion
      : null)
  const technical = item.technical
  const earlyMessage =
    'Tạm dừng. Đừng cung cấp mã xác thực hoặc mật khẩu. Xác minh qua kênh bạn đã biết.'
  const action = emergency ? 'PAUSE' : data?.decision.action
  const disabled = workspace.busy || session.busy
  return (
    <main className="wrap inner service-case service-vee-v2">
      <div className="case-title">
        <a className="link" href="#lich-su">
          ← Về lịch sử
        </a>
        <h1>Cùng Vee xác minh hồ sơ mẫu</h1>
        <p>Mã hồ sơ · {item.request_id.slice(0, 8)}</p>
      </div>
      {emergency && (
        <div className="vee-v2-pause" role="alert">
          <strong>Tạm dừng</strong>
          <p>{data?.decision.action === 'PAUSE' ? data.decision.text : earlyMessage}</p>
        </div>
      )}
      <div className="vee-v2-columns">
        <div className="vee-v2-column">
          <section className="panel block" aria-labelledby="vee-v2-technical">
            <h2 id="vee-v2-technical">Kết quả kỹ thuật</h2>
            <p className="badge">Hồ sơ mô phỏng</p>
            {technical ? (
              <>
                <p>
                  {technical.p1 == null ? (
                    'Chưa đủ tín hiệu để hiển thị điểm tổng hợp.'
                  ) : (
                    <>
                      Điểm kỹ thuật ·{' '}
                      <strong>
                        {new Intl.NumberFormat('vi-VN', {
                          style: 'percent',
                          maximumFractionDigits: 2,
                        }).format(technical.p1)}
                      </strong>
                    </>
                  )}
                </p>
                {technical.mode === 'B1' && <p>Chỉ có kết quả từ kênh hình ảnh.</p>}
                {technical.mode === 'B2' && <p>Chỉ có kết quả từ kênh âm thanh.</p>}
                {technical.status === 'ABSTAIN' && (
                  <p>Hệ thống dừng chấm điểm do thiếu tín hiệu phù hợp.</p>
                )}
                <p>Phiên bản mô hình · {technical.model_version}</p>
                <details>
                  <summary>Chi tiết từng kênh</summary>
                  <InferenceSignals
                    user={workspace.user!}
                    requestId={item.request_id}
                    lost={workspace.refresh}
                  />
                </details>
              </>
            ) : (
              <Status
                message={
                  ['QUEUED', 'RUNNING'].includes(item.state)
                    ? 'Đang chờ kết quả phân tích video.'
                    : 'Chưa có kết quả kỹ thuật cho hồ sơ này.'
                }
              />
            )}
          </section>
          {item.manifest && (
            <ServicePlayer
              manifest={item.manifest}
              user={workspace.user!}
              player={player}
              onLostAccess={workspace.refresh}
            />
          )}
        </div>
        <section className="panel block vee-v2-column" aria-labelledby="vee-v2-advice">
          <h2 ref={heading} tabIndex={-1} id="vee-v2-advice">
            Hướng dẫn xác minh
          </h2>
          <Vee state={action ? resultState(action) : 'READY'} />
          {!enabled ? (
            <p>Phiên Vee v2 đang tạm tắt. Bạn vẫn có thể xem kết quả kỹ thuật của hồ sơ.</p>
          ) : session.phase === 'loading' ? (
            <Status message="Đang kiểm tra phiên Vee…" />
          ) : (
            <>
              {session.error && <p id="vee-v2-error" role="alert">{session.error}</p>}
              {session.phase === 'error' && (
                <div className="actions">
                  {session.pending && (
                    <button
                      ref={retryAction}
                      className="primary"
                      aria-describedby="vee-v2-error"
                      disabled={disabled}
                      onClick={session.retry}
                    >
                      Thử lại thao tác
                    </button>
                  )}
                  <button
                    ref={reloadAction}
                    className="secondary"
                    aria-describedby="vee-v2-error"
                    disabled={disabled}
                    onClick={session.read}
                  >
                    Tải lại phiên Vee
                  </button>
                </div>
              )}
              {session.phase === 'new' && (
                <form
                  className="vee-v2-form"
                  onSubmit={(e) => {
                    e.preventDefault()
                    session.start(askByDefault && !emergency ? topic || null : null)
                  }}
                >
                  {askByDefault && !emergency && (
                    <label>
                      Chủ đề cần xác minh
                      <select
                        value={topic}
                        disabled={disabled}
                        onChange={(e) => setTopic(e.target.value as VeeTopic | '')}
                      >
                        {topics.map(([id, name]) => (
                          <option key={id} value={id}>
                            {name}
                          </option>
                        ))}
                      </select>
                    </label>
                  )}
                  <button className="primary" disabled={disabled}>
                    Bắt đầu cùng Vee
                  </button>
                  {session.error && (
                    <button type="button" className="link" onClick={workspace.refresh}>
                      Tải lại hồ sơ
                    </button>
                  )}
                </form>
              )}
              {data && (
                <>
                  <div className="vee-v2-decision" aria-live="polite">
                    <strong>{actionLabel[emergency ? 'PAUSE' : data.decision.action]}</strong>
                    {!emergency && <p>{data.decision.text}</p>}
                    <small>Đã hỏi {data.asked_count}/3 câu</small>
                    {data.state === 'FINALIZED' && <p>Đã chốt hướng dẫn.</p>}
                    {data.state === 'STOPPED' && <p>Đã dừng hỏi thêm.</p>}
                  </div>
                  {!emergency && !hideDetails && session.refreshNeeded ? (
                    <div className="vee-v2-explanation">
                      <p role="status">
                        Chưa có cập nhật về lời giải thích. Bạn vẫn có thể dùng hướng dẫn hiện tại.
                      </p>
                      <button
                        type="button"
                        className="secondary"
                        disabled={disabled}
                        onClick={session.refreshExplanation}
                      >
                        Cập nhật lời giải thích
                      </button>
                    </div>
                  ) : explanation?.status === 'PENDING' && (
                    <div className="vee-v2-explanation">
                      <p role="status">Đang chuẩn bị giải thích thêm.</p>
                      {data.state !== 'FINALIZED' && <p>Bạn có thể chốt hướng dẫn ngay.</p>}
                      <button
                        type="button"
                        className="link"
                        disabled={disabled}
                        onClick={session.withdrawExplanation}
                      >
                        Rút căn cứ giải thích
                      </button>
                    </div>
                  )}
                  {explanation?.status === 'READY' && (
                    <section
                      className="vee-v2-decision vee-v2-explanation"
                      aria-labelledby="vee-explain-heading"
                    >
                      <h3 id="vee-explain-heading">Vì sao Vee đề nghị xác minh?</h3>
                      <small role="status">Giải thích mô phỏng</small>
                      {explanation.sentences.map((line) => <p key={line}>{line}</p>)}
                      <button
                        className="secondary"
                        disabled={disabled}
                        onClick={session.withdrawExplanation}
                      >
                        Rút căn cứ giải thích
                      </button>
                    </section>
                  )}
                  {explanation?.status === 'FALLBACK' && (
                    <p role="status">
                      {explainFallback[explanation.reason] ?? 'Vee dùng hướng dẫn hiện tại.'}
                    </p>
                  )}
                  {!hideDetails && data.source_hint && <p>{data.source_hint}</p>}
                  {!hideDetails && data.knowledge && (
                    <section className="vee-v2-decision" aria-labelledby="vee-knowledge-heading">
                      <h3 id="vee-knowledge-heading">
                        {data.knowledge.simulated ? 'Tri thức mô phỏng' : 'Tri thức đã duyệt'}
                      </h3>
                      {data.knowledge.cards.map((card) => (
                        <div key={card.id}>
                          <strong>{card.title}</strong>
                          <p>{card.guidance}</p>
                          <small>
                            {card.id} · Bản {card.version}
                            {data.knowledge?.simulated && ` · ${data.knowledge.release}`}
                          </small>
                          {'references' in card && card.references.length > 0 && (
                            <div className="vee-v2-references">
                              <p id={`vee-references-${card.id}`}>Nguồn để đối chiếu</p>
                              <ul aria-labelledby={`vee-references-${card.id}`}>
                                {card.references.map((source) => (
                                  <li key={source.id}>
                                    <a href={source.url} target="_blank" rel="noopener noreferrer">
                                      {source.publisher} · {source.title}
                                    </a>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}
                          {'citations' in card && (
                            <ul aria-label="Nguồn tham khảo">
                              {card.citations.map((source) => (
                                <li key={source.id}>
                                  {source.publisher} · {source.title} · {source.locator}
                                </li>
                              ))}
                            </ul>
                          )}
                        </div>
                      ))}
                    </section>
                  )}
                  {data.rag && data.context && !hideDetails && !emergency && !disabled && !editQuestion
                    && session.phase === 'ready' && data.state === 'ACTIVE' && (
                      <VeeLookup
                        key={[data.request_id, data.version, data.context.binding, data.rag.release].join('/')}
                        view={data} offer={data.rag} user={workspace.user!} />
                    )}
                  {draft && !picking ? (
                    <VeeDraft session={data} draft={draft} disabled={disabled}
                      touch={session.touchDraft}
                      choose={(issue) => session.beginDraft('PICK', issue)}
                      openQuestion={originalQuestion && (!originalQuestion.active || (!emergency && askByDefault))
                        ? originalQuestion.issue : undefined}
                      cancel={session.cancelDraft}
                      preview={(text) => void session.preview({ mode: 'TEXT', text, issue: draft.issue })}
                      confirm={session.confirmDraft} />
                  ) : (
                    <>
                      {question && (
                        <Question
                          key={editQuestion ? 'edit-' + question.issue : question.issue}
                          question={question}
                          disabled={disabled}
                          review={!!data.context}
                          touch={picking ? session.touchDraft : undefined}
                          initial={editQuestion && !data.context ? editing?.selections : undefined}
                          previous={picking ? data.context?.facts.find((f) => f.issue === draft.issue)?.value : undefined}
                          cancel={editQuestion || picking ? () => {
                            if (picking) session.cancelDraft()
                            else {
                              setEditIssue(undefined)
                              editTrigger.current?.focus()
                            }
                          } : undefined}
                          answer={(selections) => {
                            const edit: Edit = {
                              op: editQuestion ? 'replace' : 'answer',
                              issue: question.issue,
                              selections,
                            }
                            if (data.context) void session.preview({ mode: 'CHOICE', ...edit })
                            else {
                              setEditIssue(undefined)
                              session.send(edit)
                            }
                          }}
                        />
                      )}
                      {canSuggest(data, editQuestion?.issue) && (question || data.answers.length > 0) && (
                        <button type="button" className="secondary" disabled={disabled}
                          onClick={() => session.beginDraft('TEXT', editQuestion?.issue)}>
                          {editQuestion ? 'Viết lời đính chính' : 'Diễn đạt bằng lời của bạn'}
                        </button>
                      )}
                    </>
                  )}
                  {!draft && !question && !!data.context_options?.length && (
                    <details>
                      <summary>Tự bổ sung ngữ cảnh</summary>
                      <div className="actions">
                        {data.context_options.map(({ label, ...option }) => (
                          <button
                            type="button"
                            className="secondary"
                            disabled={disabled}
                            key={option.question_id + option.action_ref + option.operation}
                            onClick={() => session.send({ op: 'open_context', ...option })}
                          >
                            {label}
                          </button>
                        ))}
                      </div>
                    </details>
                  )}
                  {data.context && (
                    <VeeMemory memory={data.context} disabled={disabled || !!draft}
                      edit={(issue) => session.beginDraft('PICK', issue)}
                      retract={(issue) => void session.preview({ mode: 'CHOICE', op: 'retract', issue })}
                    />
                  )}
                  {!data.context && data.answers.length > 0 && (
                    <section aria-label="Câu trả lời đã lưu">
                      <h3>Câu trả lời đã lưu</h3>
                      <ul className="vee-v2-answers">
                        {data.answers.map((answer) => (
                          <li key={answer.issue}>
                            <span>{answer.question_id} · Đã ghi lựa chọn</span>
                            {answer.edit_question && (
                              <button
                                type="button"
                                className="link"
                                disabled={disabled}
                                onClick={(event) => {
                                  editTrigger.current = event.currentTarget
                                  setEditIssue(answer.issue)
                                }}
                              >
                                Sửa câu trả lời {answer.question_id}
                              </button>
                            )}
                            {data.state !== 'FINALIZED' && (
                              <button
                                className="link"
                                disabled={disabled}
                                onClick={() => session.send({ op: 'retract', issue: answer.issue })}
                              >
                                Rút câu trả lời {answer.question_id}
                              </button>
                            )}
                          </li>
                        ))}
                      </ul>
                    </section>
                  )}
                  <div className="actions">
                    {data.state === 'ACTIVE' && (
                      <button
                        className="secondary"
                        disabled={disabled}
                        onClick={() => session.send({ op: 'stop' })}
                      >
                        Dừng hỏi
                      </button>
                    )}
                    {explanation?.status === 'AVAILABLE' && (
                      <fieldset className="vee-v2-explain-options" disabled={disabled}>
                        <legend>Giải thích thêm · mô phỏng local</legend>
                        <label>
                          <input
                            type="checkbox"
                            checked={wantsExplain}
                            onChange={(event) => {
                              setExplainFor(event.target.checked ? item.request_id : undefined)
                              setExplainScenario('SUCCESS')
                            }}
                          />
                          Giải thích thêm khi chốt
                        </label>
                        {wantsExplain && (
                          <label>
                            Ca thử EXPLAIN
                            <select
                              value={explainScenario}
                              onChange={(event) => setExplainScenario(event.target.value as ExplainScenario)}
                            >
                              <option value="SUCCESS">Thành công</option>
                              <option value="BAD_GROUNDING">Sai căn cứ</option>
                              <option value="TIMEOUT">Hết thời gian</option>
                            </select>
                          </label>
                        )}
                      </fieldset>
                    )}
                    {data.state === 'FINALIZED' ? (
                      <button
                        className="secondary"
                        disabled={disabled}
                        onClick={() => session.send({ op: 'reopen' })}
                      >
                        Mở lại để chỉnh sửa
                      </button>
                    ) : (
                      <button
                        className="primary"
                        disabled={disabled || !!draft}
                        onClick={() =>
                          session.send({
                            op: 'finalize',
                            ...(explanation?.status === 'AVAILABLE' && wantsExplain
                              ? { explain: explainScenario }
                              : {}),
                          })
                        }
                      >
                        Chốt hướng dẫn
                      </button>
                    )}
                  </div>
                </>
              )}
            </>
          )}
        </section>
      </div>
      <details className="panel block">
        <summary>Tùy chọn hồ sơ</summary>
        <RetentionDetails value={item.retention} />
        <h3>Quyền riêng tư của hồ sơ</h3>
        {(Object.keys(scopes) as (keyof typeof scopes)[]).map((scope) => (
          <label className="setting" key={scope}>
            <input
              type="checkbox"
              checked={item.grants.scopes[scope]}
              disabled={disabled}
              onChange={() => void workspace.toggle(scope)}
            />
            {scopes[scope]}
          </label>
        ))}
        {item.grants.scopes.share_codes && (
          <button
            className="link"
            disabled={disabled}
            onClick={() => void workspace.toggle('share_codes')}
          >
            Rút quyền góp mã
          </button>
        )}
        {erase ? (
          <div role="group" aria-label="Xác nhận xóa hồ sơ" className="actions">
            <button className="danger" disabled={disabled} onClick={() => void workspace.erase()}>
              Xác nhận xóa
            </button>
            <button className="link" onClick={() => setErase(false)}>
              Giữ lại
            </button>
          </div>
        ) : (
          <button className="danger" disabled={disabled} onClick={() => setErase(true)}>
            Xóa hồ sơ
          </button>
        )}
      </details>
    </main>
  )
}

function Question({
  question,
  disabled,
  answer,
  initial,
  cancel,
  review,
  previous,
  touch,
}: {
  review: boolean
  previous?: string
  touch?: () => void
  question: VeeQuestion
  disabled: boolean
  answer: (codes: string[]) => void
  initial?: string[]
  cancel?: () => void
}) {
  const [codes, setCodes] = useState<string[]>(initial ?? [])
  const group = useRef<HTMLFieldSetElement>(null)
  const isEditing = !!cancel
  useEffect(() => {
    if (isEditing) group.current?.focus()
  }, [isEditing])
  const single = question.max_choices === 1
  function change(code: string, checked: boolean) {
    touch?.()
    if (!checked) {
      setCodes(codes.filter((value) => value !== code))
    } else if (single || question.exclusive.includes(code)) {
      setCodes([code])
    } else {
      const others = codes.filter((value) => !question.exclusive.includes(value))
      setCodes([...others, code].slice(0, question.max_choices))
    }
  }
  function submit(event: FormEvent) {
    event.preventDefault()
    if (codes.length >= question.min_choices && codes.length <= question.max_choices) answer(codes)
  }
  return (
    <form className="vee-v2-form" onSubmit={submit}>
      <fieldset
        ref={group}
        tabIndex={-1}
        disabled={disabled}
        aria-describedby="vee-v2-why vee-v2-help"
      >
        <legend>{question.prompt}</legend>
        {review && cancel && (
          <p className="vee-choice-current">
            <strong>Chưa xác nhận</strong>
            {previous && <span>Hiện tại · {previous}</span>}
          </p>
        )}
        <p>
          {question.action_ref === 'ACT_CONTEXT'
            ? 'Về yêu cầu bạn chọn để xác minh.'
            : 'Về yêu cầu đang được xét trong hồ sơ.'}
        </p>
        <p id="vee-v2-why">{question.reason}</p>
        <p id="vee-v2-help">{question.help}</p>
        {question.options.map((option) => (
          <label className="vee-v2-choice" key={option.code}>
            <input
              type={single ? 'radio' : 'checkbox'}
              name="vee-choice"
              checked={codes.includes(option.code)}
              disabled={
                !single &&
                codes.length >= question.max_choices &&
                !codes.includes(option.code) &&
                !question.exclusive.includes(option.code)
              }
              onChange={(event) => change(option.code, event.target.checked)}
            />
            {option.label}
          </label>
        ))}
      </fieldset>
      <div className="actions">
        <button className="primary" disabled={disabled || codes.length < question.min_choices}>
          {review ? 'Xem trước thay đổi' : cancel ? 'Lưu câu trả lời đã sửa' : 'Gửi câu trả lời'}
        </button>
        <button
          type="button"
          className="secondary"
          disabled={disabled}
          onClick={cancel ?? (() => answer(['SKIP']))}
        >
          {cancel ? (review ? 'Hủy nháp' : 'Hủy sửa') : 'Bỏ qua'}
        </button>
      </div>
    </form>
  )
}
