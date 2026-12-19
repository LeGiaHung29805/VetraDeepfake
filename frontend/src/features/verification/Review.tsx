import { feeEvidence } from '../../shared/context'
import { useState, useRef, useEffect } from 'react'
import {
  ArrowLeft,
  Trash2,
  Send,
  Play,
  ShieldAlert,
  ShieldCheck,
  ShieldQuestionMark,
  Check,
  RotateCcw,
} from 'lucide-react'
import {
  suggestion,
  finalize,
  type Advice,
  type Settings,
  type Session,
  type View,
} from '../../shared/context'
import { assess, interpret, next, questions, summary, type Choice } from './flow'
import { Pause, PlayCircle } from 'lucide-react'
import { Vee, useEvidenceFocus, type EvidenceFocus } from './Vee'
import type { VeeState } from './veeStates'
import { FeedbackForm } from './FeedbackForm'
import { Update } from './Update'
import { Consent } from './Consent'
import { CaseEvidence, mediaPath } from '../evidence/CaseEvidence'
import './review.css'

function Player({
  feedback,
  item,
  player,
  active,
  onInspect,
}: {
  item: Session
  player: React.RefObject<HTMLVideoElement | null>
  feedback: (target: string) => void
  active: boolean
  onInspect: (focus: EvidenceFocus) => void
}) {
  const s = item.scenario
  const [error, setError] = useState(false)
  const first = s.id === '02'
  return (
    <section className="watch panel">
      <video
        ref={player}
        controls
        playsInline
        preload="metadata"
        aria-label={'Video minh họa ' + s.title}
        src={mediaPath(s.id)}
        poster={'/samples/' + s.id + '.jpg'}
        onPlay={({ currentTarget }) => {
          if (
            currentTarget.closest('.context-step') &&
            currentTarget.getBoundingClientRect().top < 0
          ) {
            currentTarget.scrollIntoView({ block: 'nearest' })
          }
        }}
        onError={() => setError(true)}
      />
      <div className="video-details">
        <small>
          Video minh họa · 18 giây ·{' '}
          {s.quote ? 'Phụ đề và giọng đọc tổng hợp' : 'Không có âm thanh'}
        </small>
        {error && <p role="alert">Chưa phát được video. Bạn có thể đọc lời thoại bên dưới.</p>}
        {s.quote ? (
          <>
            <div className="row">
              <h2>Đoạn cần chú ý</h2>
              <button
                className="seek"
                disabled={error}
                onClick={() => {
                  const el = player.current
                  if (!el) return
                  el.currentTime = first ? 0 : 6
                  void el.play().catch((cause: unknown) => {
                    if (cause instanceof DOMException && cause.name === 'AbortError') return
                    setError(true)
                  })
                }}
              >
                <Play />
                {first ? '00:00 – 00:06' : '00:06 – 00:12'}
              </button>
            </div>

            {active && <small>Đang xem đoạn được trích dẫn</small>}
          </>
        ) : (
          <p>Đoạn mẫu không có lời nói đủ rõ.</p>
        )}
        <CaseEvidence onInspect={onInspect} player={player} item={item} feedback={feedback} />
      </div>
    </section>
  )
}
type Props = {
  goBack: () => void
  item: Session
  update: (data: Partial<Session>) => void
  advice: Advice
  settings: Settings
  remember: (view: View) => void
  remove: () => void
  again: () => void
}
export function Review({ goBack, item, update, advice, settings, remember, remove, again }: Props) {
  const { scenario: s, answers, phase } = item
  const options = useRef<HTMLDialogElement>(null)
  const info = useRef<HTMLDialogElement>(null)
  const player = useRef<HTMLVideoElement>(null)
  const [active, setActive] = useState(false)
  const extra = !!item.extra && settings.explain
  const includeCode = !!item.includeCode
  const start = s.id === '02' ? 0 : 6
  useEffect(() => {
    const el = player.current
    if (!el) return
    function sync() {
      const time = el?.currentTime ?? 0
      setActive(time >= start && time < start + 6)
    }
    sync()
    el.addEventListener('timeupdate', sync)
    return () => el.removeEventListener('timeupdate', sync)
  }, [start])

  const [view, setView] = useState<View>(settings.remember ? settings.view : 'Vì sao?')
  const [draft, setDraft] = useState(''),
    [pending, setPending] = useState<Choice>(),
    [hint, setHint] = useState('')
  const [busy, setBusy] = useState<'open' | 'think' | 'finish' | null>(
    phase === 'ask' && !answers.length ? 'open' : null,
  )
  const feed = useRef<HTMLDivElement>(null)
  const returnFocus = useRef(false)
  const compose = useRef<HTMLDivElement>(null)
  const feeObserved = feeEvidence(advice, item)
  const question = feeObserved ? undefined : next(s.id, answers)
  const done = phase === 'done' && !busy
  const asking = phase === 'ask' && settings.assistant && !item.stopped && !!question
  const step = busy === 'open' ? 0 : busy === 'think' || asking ? 1 : done ? 3 : 2

  const card = suggestion(advice, item)
  const result = done ? assess(item, feeObserved) : null
  useEffect(() => {
    if (!busy) return
    const timer = setTimeout(
      () => setBusy(null),
      matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : busy === 'finish' ? 1200 : 800,
    )
    return () => clearTimeout(timer)
  }, [busy])
  useEffect(() => {
    const el = feed.current
    if (!el) return
    const showLatest = () => {
      el.scrollTop = el.scrollHeight
    }
    showLatest()
    const observer = new ResizeObserver(showLatest)
    observer.observe(el)
    return () => observer.disconnect()
  }, [busy, answers, pending, hint, phase])
  useEffect(() => {
    if (!busy && returnFocus.current) {
      returnFocus.current = false
      if (document.activeElement === document.body) compose.current?.focus({ preventScroll: true })
    }
  }, [busy, phase, pending, answers])
  function clear() {
    setDraft('')
    setPending(undefined)
    setHint('')
  }
  function answer(value: Choice) {
    if (!question || busy) return
    returnFocus.current = true
    const a = { key: question, value }
    const list = [...answers, a]
    update({
      answers: list,
      phase: next(s.id, list) ? 'ask' : 'check',
      changes: [...item.changes, summary(a)],
    })
    clear()
    setBusy('think')
  }
  function edit(index: number) {
    returnFocus.current = true
    const old = answers[index]
    update({
      answers: answers.slice(0, index),
      stopped: false,
      phase: 'ask',
      changes: [
        ...item.changes,
        'Đã gỡ: ' + summary(old) + (answers.length > index + 1 ? ' và các câu sau' : ''),
      ],
    })
    clear()
    setView('Vì sao?')
  }
  function submit() {
    if (!question || !draft.trim()) return
    const value = interpret(draft.replace(/\s+/g, ' '), question)
    setDraft('')
    if (!value) {
      setHint(
        'Mình chưa hiểu chắc ý bạn. Hãy chọn Có, Không hoặc Chưa rõ. Đừng nhập mã hay thông tin riêng.',
      )
      return
    }
    setHint('')
    returnFocus.current = true
    setPending(value)
  }
  const choices: Choice[] = ['Có', 'Không', 'Chưa rõ']
  const stage = ['Mở video', 'Bổ sung', 'Xác nhận', 'Kết quả']
  const media =
    s.id === '02'
      ? 'Tác giả công bố có dùng AI'
      : s.id === '01' || s.id === '10'
        ? 'Có độ lệch hình và tiếng trong kịch bản'
        : 'Chưa thể xác minh thật giả'
  const brief = result
    ? [
        'Vệt · Tình huống mẫu',
        s.title,
        includeCode ? 'Mã tình huống ' + s.id : '',
        'Rủi ro khi làm theo yêu cầu · ' + result.level,
        result.tip,
        media,
        'Không thể xác nhận danh tính từ mẫu này.',
      ]
        .filter(Boolean)
        .join('\n')
    : ''
  const [paused, setPaused] = useState(false)
  const state: VeeState = result
    ? result.tone === 'high'
      ? 'PAUSE'
      : result.tone === 'medium'
        ? 'VERIFY'
        : result.tone === 'low'
          ? 'NO_MATCH'
          : 'INCONCLUSIVE'
    : busy === 'open'
      ? 'READY'
      : busy === 'finish'
        ? 'RECOMPUTE_ADVICE'
        : busy
          ? 'CONTEXT_ACK'
          : pending
            ? 'VERIFY'
            : hint
              ? 'INCONCLUSIVE'
              : asking
                ? draft.trim()
                  ? 'WAITING'
                  : 'ASK_CONTEXT'
                : s.id === '08'
                  ? 'EVIDENCE_UNAVAILABLE'
                  : 'EXPLAIN_EVIDENCE'
  const { focus, setFocus } = useEvidenceFocus(state)
  const both = answers.length > 1
  const resultBox = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (done) resultBox.current?.focus({ preventScroll: true })
  }, [done])
  const historyContent = (
    <>
      <h3>Những lần cập nhật</h3>
      {done &&
        item.traces.map((trace, i) => (
          <p key={'round' + i}>
            Lần {i + 1} · {trace.at} · {i > 0 ? item.traces[i - 1].decision + ' → ' : ''}
            {trace.decision} · {trace.questions} lượt trả lời
          </p>
        ))}
      {item.changes.length ? (
        item.changes.map((a, i) => <p key={i}>{a}</p>)
      ) : (
        <p>Chưa có thay đổi từ bạn.</p>
      )}
    </>
  )
  const evidenceDetails = (
    <>
      <details>
        <summary>Hình ảnh và giọng nói</summary>
        <p>{s.signal}</p>
        <p>
          Hãy dựa vào hành động và nguồn tin. Tránh suy đoán từ tuổi, giọng vùng miền hay ngoại
          hình.
        </p>
        <p>
          Video hoạt họa không có bản đồ khuôn mặt thật. Bạn có thể xem một ví dụ riêng trên clip
          dựng 5 giây.
        </p>
        <a className="link" href="#phan-tich">
          Mở phân tích mẫu riêng →
        </a>
      </details>
      <details>
        <summary>Nguồn hướng dẫn</summary>
        <p>
          Thư viện tình huống Vệt · {s.title}. Hình ảnh trong video được dựng lại để minh họa lời
          thoại.
        </p>
      </details>
    </>
  )
  return (
    <section className="wrap case-view in-context">
      <div className="row case-actions">
        <button className="link" aria-label="Quay lại" onClick={goBack}>
          <ArrowLeft />
          Quay lại
        </button>
        <button className="danger" aria-label="Xóa hồ sơ" onClick={remove}>
          <Trash2 />
          Xóa hồ sơ
        </button>
      </div>
      <div className="row case-title">
        <h1>{s.title}</h1>
        <span className="badge">Mô phỏng</span>
      </div>
      <ol className="steps">
        {stage.map((name, i) => (
          <li
            key={name}
            className={step >= i ? 'active' : ''}
            aria-current={step === i ? 'step' : undefined}
          >
            <span>{step > i ? <Check /> : i + 1}</span>
            {name}
          </li>
        ))}
      </ol>

      <div className="work context-step">
        <div className="case-player">
          <Player
            item={item}
            player={player}
            active={active}
            onInspect={setFocus}
            feedback={(target) =>
              update({
                feedback: [...item.feedback, { target, reason: 'Đoạn chưa đúng' }],
              })
            }
          />
        </div>
        <section className={'panel chat ' + (result?.tone ?? '')} aria-label="Trò chuyện với Vee">
          <div className="companion" data-paused={paused}>
            <Vee state={state} focus={focus} />
            <button
              className="vee-toggle"
              aria-label={paused ? 'Phát hoạt họa Vee' : 'Tạm dừng hoạt họa Vee'}
              title={paused ? 'Phát hoạt họa Vee' : 'Tạm dừng hoạt họa Vee'}
              onClick={() => setPaused(!paused)}
            >
              {paused ? <PlayCircle /> : <Pause />}
            </button>
          </div>
          {s.quote && (
            <button
              aria-label={
                (active ? 'Đang ở đoạn trích' : 'Đối chiếu lời nhắn') +
                (start === 0 ? ' · 00:00' : ' · 00:06')
              }
              className={'quote-link ' + (active ? 'selected' : '')}
              onClick={() => {
                const el = player.current
                if (!el) return
                el.pause()
                el.currentTime = start
                el.focus()
                el.scrollIntoView({ block: 'nearest' })
              }}
            >
              <Play />
              <span className="quote-label">
                {active ? 'Đang ở đoạn trích' : 'Đối chiếu lời nhắn'} ·{' '}
              </span>
              {start === 0 ? '00:00' : '00:06'}
            </button>
          )}
          {done && result ? (
            <div className="conclusion">
              <div className="rating" tabIndex={-1} ref={resultBox} aria-live="polite">
                {result.tone === 'low' ? (
                  <ShieldCheck />
                ) : result.tone === 'unknown' ? (
                  <ShieldQuestionMark />
                ) : (
                  <ShieldAlert />
                )}
                <div>
                  <small>Rủi ro khi làm theo yêu cầu</small>
                  <h2>{result.level}</h2>
                </div>
              </div>
              <div
                className="result-details"
                tabIndex={0}
                role="region"
                aria-label="Giải thích và khuyến cáo"
              >
                <Update item={item} advice={advice} again={again} />
                <div className="result-advice">
                  <h3>Bạn nên làm gì?</h3>
                  <p>{result.tip}</p>
                  <h3>Vì sao?</h3>
                  <p>{result.why}</p>
                </div>
                <div className="media-answer">
                  <b>Khả năng giả mạo video</b>
                  <p>
                    {media}. {extra && settings.explain ? s.signal : ''}
                  </p>
                  <small>Hình ảnh có vẻ thật vẫn có thể đi kèm yêu cầu lừa đảo.</small>
                </div>
                {card && (
                  <p>
                    {card.body}{' '}
                    <small>
                      Thẻ {card.id} · R{item.version}
                    </small>
                  </p>
                )}
                {item.traces.at(-1)?.method === 'TIMEOUT → RULE' && (
                  <small>Hết thời gian diễn giải. Đang dùng hướng dẫn theo quy tắc.</small>
                )}
                {item.shareTopic && (
                  <p>
                    Đã góp mã chủ đề {s.id}.{' '}
                    <button className="link" onClick={() => update({ shareTopic: false })}>
                      Rút mã chủ đề
                    </button>
                  </p>
                )}
                <details className="brief">
                  <summary>Xem trước bản rút gọn</summary>
                  <p>{brief}</p>
                  <small>Bản tải không chứa video, nội dung bạn gõ hoặc mã hồ sơ.</small>
                  <a
                    className="link"
                    href={'data:text/plain;charset=utf-8,' + encodeURIComponent(brief)}
                    download="vet-tom-tat.txt"
                  >
                    Tải bản rút gọn
                  </a>
                </details>
                <section className="block notes">
                  <div className="tabs">
                    {(['Vì sao?', 'Thay đổi'] as const).map((t) => (
                      <button
                        key={t}
                        aria-pressed={view === t}
                        onClick={() => {
                          setView(t)
                          remember(t)
                        }}
                      >
                        {t}
                      </button>
                    ))}
                  </div>
                  {view === 'Thay đổi' ? (
                    historyContent
                  ) : (
                    <>
                      <p>
                        {answers.length
                          ? 'Kết quả dựa trên tình huống mẫu và những câu bạn đã xác nhận.'
                          : 'Kết quả chỉ dựa trên tình huống mẫu.'}
                      </p>
                      {done && settings.explain && extra && <p>Ngữ cảnh mẫu · {s.signal}</p>}
                      {evidenceDetails}
                    </>
                  )}
                  <FeedbackForm item={item} update={update} />
                </section>
              </div>
              <div className="result-actions">
                {item.checks?.some((x) => ['assigned', 'pending'].includes(x.state)) && (
                  <small>Mở lại câu trả lời sẽ hủy yêu cầu chuyên viên đang xử lý.</small>
                )}
                <button className="secondary" onClick={() => options.current?.showModal()}>
                  {item.checks?.some(
                    (x) => x.revision === item.traces.length && x.state === 'closed',
                  )
                    ? 'Phản hồi chuyên viên'
                    : 'Quyền riêng tư và kiểm tra lại'}
                </button>
                <button
                  className="primary"
                  onClick={() => {
                    returnFocus.current = true
                    update({
                      phase: 'check',
                      checks: item.checks?.map((x) =>
                        x.state === 'pending' || x.state === 'assigned'
                          ? { ...x, state: 'cancelled' }
                          : x,
                      ),
                      events: item.checks?.some(
                        (x) => x.state === 'pending' || x.state === 'assigned',
                      )
                        ? [
                            new Date().toLocaleTimeString('vi-VN') +
                              ' · Đã hủy yêu cầu do mở lại kết quả',
                            ...(item.events ?? []),
                          ]
                        : item.events,
                    })
                    clear()
                  }}
                >
                  <RotateCcw />
                  Xem lại câu trả lời
                </button>
              </div>
            </div>
          ) : (
            <>
              {(busy || asking) && (
                <div
                  className="conversation"
                  ref={feed}
                  role="log"
                  aria-label="Hội thoại"
                  tabIndex={0}
                >
                  <Update item={item} advice={advice} again={again} />
                  <p className="bubble">
                    {s.id === '03'
                      ? 'Người gọi đang xin mã xác thực. Bạn không cần trả lời thêm.'
                      : s.id === '08'
                        ? 'Mẫu này thiếu âm thanh. Bạn có thể tiếp tục với thông tin hiện có hoặc xin bản rõ hơn.'
                        : s.id === '01'
                          ? 'Ở giây thứ 6, người gọi nhờ bạn chuyển tiền. Mình cùng xem lại căn cứ nhé.'
                          : 'Mình là Vee. Cùng xem lại ngữ cảnh của đoạn video nhé.'}
                  </p>
                  {answers.map((a) => (
                    <div key={a.key}>
                      <p className="bubble">{questions[a.key].text}</p>
                      <p className="bubble reply">{a.value}</p>
                    </div>
                  ))}
                  {busy ? (
                    <p className="bubble dots" aria-label="Đang suy nghĩ">
                      <i />
                      <i />
                      <i />
                    </p>
                  ) : asking && question ? (
                    <>
                      <p className="bubble current-question">{questions[question].text}</p>
                      {pending && (
                        <p className="bubble">
                          Mình hiểu là “{summary({ key: question, value: pending })}”. Đúng chứ?
                        </p>
                      )}
                      {hint && <p className="bubble">{hint}</p>}
                    </>
                  ) : null}
                </div>
              )}
              {!busy &&
                (asking ? (
                  <div
                    className="compose"
                    key="question"
                    ref={compose}
                    tabIndex={-1}
                    role="group"
                    aria-label={asking ? 'Chọn câu trả lời' : 'Kiểm tra thông tin'}
                  >
                    <div className="ask-help">
                      <button
                        className="link"
                        onClick={() => info.current?.showModal()}
                        aria-haspopup="dialog"
                      >
                        Vì sao Vee hỏi?
                      </button>
                      <button className="link" onClick={() => options.current?.showModal()}>
                        Tùy chọn hồ sơ
                      </button>
                    </div>
                    <dialog ref={info} aria-labelledby="why-title">
                      <h2 id="why-title">Vì sao Vee hỏi?</h2>
                      <p>{question && questions[question].why}</p>
                      <p>
                        Mình chỉ hiểu một số câu ngắn. Bạn có thể chọn Chưa rõ hoặc dừng bất cứ lúc
                        nào.
                      </p>
                      {evidenceDetails}
                      <button className="primary" onClick={() => info.current?.close()}>
                        Tiếp tục trò chuyện
                      </button>
                    </dialog>
                    {pending ? (
                      <div className="actions">
                        <button className="primary" onClick={() => answer(pending)}>
                          Xác nhận
                        </button>
                        <button className="link" onClick={clear}>
                          Viết lại
                        </button>
                        <button
                          className="link"
                          onClick={() => {
                            clear()
                            setHint('Đã bỏ gợi ý. Bạn có thể chọn câu trả lời khác.')
                          }}
                        >
                          Từ chối
                        </button>
                      </div>
                    ) : (
                      <>
                        <div className="actions">
                          {choices.map((a) => (
                            <button className="secondary" key={a} onClick={() => answer(a)}>
                              {a}
                            </button>
                          ))}
                        </div>
                        <form
                          onSubmit={(e) => {
                            e.preventDefault()
                            submit()
                          }}
                        >
                          <textarea
                            rows={2}
                            onKeyDown={(e) => {
                              if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
                                e.preventDefault()
                                e.currentTarget.form?.requestSubmit()
                              }
                            }}
                            maxLength={160}
                            autoComplete="off"
                            aria-label="Trả lời Vee"
                            placeholder="Nhập câu trả lời ngắn…"
                            value={draft}
                            onChange={(e) => setDraft(e.target.value)}
                          />
                          <button
                            className="primary"
                            disabled={!draft.trim()}
                            aria-label="Gửi câu trả lời"
                          >
                            <Send />
                          </button>
                        </form>
                        <small>Trả lời ngắn, không nhập mật khẩu hay mã OTP.</small>
                      </>
                    )}
                    <div className="row">
                      <button
                        className="link"
                        onClick={() => {
                          clear()
                          returnFocus.current = true
                          update({ stopped: true, phase: 'check' })
                        }}
                      >
                        Dừng hỏi
                      </button>
                      <button className="link" onClick={() => answer('Bỏ qua')}>
                        Bỏ qua
                      </button>
                      {answers.length > 0 && (
                        <button className="link" onClick={() => edit(answers.length - 1)}>
                          Sửa câu trả lời
                        </button>
                      )}
                    </div>
                  </div>
                ) : (
                  <div
                    className="compose confirmation"
                    key="confirmation"
                    ref={compose}
                    tabIndex={-1}
                    role="group"
                    aria-label={asking ? 'Chọn câu trả lời' : 'Kiểm tra thông tin'}
                  >
                    <div className="row review-heading">
                      <h3>Thông tin đã ghi nhận</h3>
                      <button className="link" onClick={() => options.current?.showModal()}>
                        Tùy chọn hồ sơ
                      </button>
                    </div>
                    <div className="review-fields">
                      <Update item={item} advice={advice} again={again} />
                      {s.id === '03' && (
                        <aside role="alert" className="safety">
                          <ShieldAlert />
                          Không chia sẻ mã OTP cho người gọi.
                        </aside>
                      )}

                      {feeObserved && (
                        <p>Trong video · Yêu cầu trả phí trước để lấy lại tài khoản.</p>
                      )}
                      {answers.length ? (
                        answers.map((a, i) => (
                          <div className="row fact" key={a.key}>
                            <span>
                              {a.value === 'Chưa rõ' || a.value === 'Bỏ qua'
                                ? questions[a.key].topic + ' — ' + a.value
                                : summary(a)}
                            </span>
                            <button className="link" onClick={() => edit(i)}>
                              Thu hồi
                            </button>
                          </div>
                        ))
                      ) : (
                        <p>
                          {s.id === '08'
                            ? 'Âm thanh chưa đủ rõ để xác minh lời nói.'
                            : 'Chỉ dùng nội dung của tình huống mẫu.'}
                        </p>
                      )}
                      {both && (
                        <small>
                          Thu hồi một câu sẽ bỏ cả những câu sau để hỏi lại đúng ngữ cảnh.
                        </small>
                      )}
                      {question && settings.assistant && (
                        <button
                          className="link"
                          onClick={() => {
                            returnFocus.current = true
                            update({ phase: 'ask', stopped: false })
                          }}
                        >
                          Mở lại câu hỏi
                        </button>
                      )}
                      <details open className="brief">
                        <summary>Tùy chọn kết quả</summary>
                        {settings.explain && (
                          <label>
                            <input
                              type="checkbox"
                              checked={extra}
                              onChange={(e) => update({ extra: e.target.checked })}
                            />{' '}
                            Thêm diễn giải cho hồ sơ này
                          </label>
                        )}
                        <label>
                          <input
                            type="checkbox"
                            checked={includeCode}
                            onChange={(e) => update({ includeCode: e.target.checked })}
                          />{' '}
                          Kèm mã tình huống mẫu khi tải bản rút gọn
                        </label>
                        <label>
                          <input
                            type="checkbox"
                            checked={!!item.shareTopic}
                            onChange={(e) => update({ shareTopic: e.target.checked })}
                          />
                          Góp mã chủ đề {s.id} vào thống kê phản hồi của bản mẫu
                        </label>
                        <small>Các lựa chọn này không gửi dữ liệu ra ngoài.</small>
                      </details>
                    </div>
                    <button
                      className="primary finish"
                      onClick={() => {
                        setBusy('finish')
                        update({
                          phase: 'done',
                          recommendation: assess(item, feeObserved).tip,
                          traces: finalize(
                            item,
                            advice,
                            settings.explain && extra,
                            assess(item, feeObserved).level,
                          ),
                        })
                      }}
                    >
                      Xem kết quả
                    </button>
                  </div>
                ))}
            </>
          )}
        </section>
        <dialog className="case-options" ref={options} aria-label="Tùy chọn hồ sơ">
          <Consent item={item} update={update} done={done} />
          {step === 2 && settings.assistant && answers.length > 0 && (
            <details className="answer-history">
              <summary>Hội thoại đã xác nhận</summary>
              {answers.map((a) => (
                <p key={a.key}>
                  {questions[a.key].text} <strong>{a.value}</strong>
                </p>
              ))}
            </details>
          )}

          {!done && (
            <div className="chat-tools">
              <details>
                <summary>Thay đổi</summary>
                {historyContent}
              </details>
              <FeedbackForm item={item} update={update} />
            </div>
          )}

          <button className="primary" onClick={() => options.current?.close()}>
            {done ? 'Quay lại kết quả' : asking ? 'Quay lại hội thoại' : 'Quay lại xác nhận'}
          </button>
        </dialog>
      </div>
    </section>
  )
}
