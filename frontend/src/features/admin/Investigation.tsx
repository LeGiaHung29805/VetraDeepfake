import { useEffect, useRef, useState, type ReactNode } from 'react'
import { LockKeyhole, FileDown } from 'lucide-react'
import type { CheckRequest, Session } from '../../shared/context'
import { CaseMedia } from '../evidence/CaseEvidence'
import { questions } from '../verification/flow'
import { date, actions, states, type CaseDetail } from './operatorApi'
const tabs = ['Tổng quan', 'Video', 'Âm thanh', 'Hội thoại', 'AI Trace']
export function OperatorInvestigation({
  item,
  close,
  save,
  busy,
}: {
  item: CaseDetail
  close: () => void
  save: () => void
  busy: boolean
}) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [tab, open] = useState(tabs[0])
  useEffect(() => {
    const el = dialog.current!
    el.showModal()
    return () => el.close()
  }, [])
  return (
    <dialog ref={dialog} className="op-detail" aria-labelledby="op-title" onCancel={close}>
      <div className="op-bar">
        <h2 id="op-title">Hồ sơ · {item.case_ref.slice(0, 8)}</h2>
        <button className="secondary" onClick={close}>
          Đóng
        </button>
      </div>
      <p>
        {item.synthetic ? 'Dữ liệu mẫu' : 'Hồ sơ phân tích'} · {date(item.opened_at)} ·{' '}
        {states[item.state]}
      </p>
      <div className="filters">
        {tabs.map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => open(t)}>
            {t}
          </button>
        ))}
      </div>
      {tab === 'Tổng quan' ? (
        <dl>
          {Object.entries({
            'Mã hồ sơ': item.case_ref,
            'Mã người dùng': item.subject_ref,
            'Tình huống': item.scenario_code ?? 'Chưa ghi nhận',
            'Điểm P1': item.p1 === null ? 'Chưa có điểm kỹ thuật' : item.p1.toLocaleString('vi-VN'),
            'Hướng dẫn': item.action_risk ? actions[item.action_risk] : 'Chưa có quyết định',
            'Số câu đã trả lời': item.answer_count,
            'Quá thời gian': item.has_timeout ? 'Có' : 'Không',
            'Gói mô hình': item.model_version + ' · ' + item.model_id,
            'Hiệu chuẩn': item.calibration_id ?? 'Chưa có',
            'Chính sách': item.policy_id,
            'Bản phát hành': item.release_id ?? 'Chưa có',
            'Mã truy vết': item.trace_id,
          }).map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      ) : tab === 'AI Trace' ? (
        <>
          <h3>Lịch sử hướng dẫn</h3>
          {!item.revisions.length && <p>Chưa có bản hướng dẫn.</p>}
          {item.revisions.map((r) => (
            <article key={r.revision} className="line">
              <strong>
                Bản {r.revision} · {actions[r.decision]}
              </strong>
              <p>
                Tạo {date(r.created_at)} ·{' '}
                {r.finalized_at ? 'Đã chốt ' + date(r.finalized_at) : 'Chưa chốt'}
              </p>
              <p>
                {r.policy_id} ·{' '}
                {r.method === 'template' ? 'Mẫu cố định' : (r.method ?? 'Chưa có phương thức')} ·{' '}
                {r.calls ?? 'Chưa rõ'} lượt gọi · {r.card_id ?? 'Không có thẻ'}
              </p>
              <small>Truy vết · {r.trace_id}</small>
            </article>
          ))}
        </>
      ) : (
        <p className="op-locked" role="status">
          <LockKeyhole />
          Vai trò vận hành chỉ xem tóm tắt. Nội dung {tab.toLowerCase()} được bảo vệ.
        </p>
      )}
      <button className="primary" onClick={save} disabled={busy}>
        <FileDown />
        Tải tóm tắt JSON
      </button>
    </dialog>
  )
}

export type ChangeReview = (id: string, revision: number, next: CheckRequest) => void
export function currentCheck(x: Session) {
  return x.phase === 'done' ? x.checks?.find((c) => c.revision === x.traces.length) : undefined
}
export function Investigation({
  item,
  specialist,
  change,
  children,
}: {
  item: Session
  specialist: boolean
  change: ChangeReview
  children: ReactNode
}) {
  const [tab, open] = useState('Tổng quan')
  const [outcome, setOutcome] = useState(''),
    [reason, setReason] = useState('')
  const check = currentCheck(item)
  const assigned = specialist && check?.state === 'assigned'
  const chat = tab === 'Hội thoại'
  const permission = chat ? 'chat' : 'media'
  const allowed = assigned && item.grants?.[permission]
  const report = {
    demo: true,
    case: item.id.slice(0, 8),
    scenario: item.scenario.id,
    model: item.model,
    release: item.version,
    score: item.scenario.score,
    revision: item.traces.length,
    decision: item.phase === 'done' ? item.traces.at(-1)?.decision : null,
    review: check?.state ?? null,
  }
  const transition = (state: 'assigned' | 'closed') => {
    if (!check || !specialist) return
    change(item.id, check.revision, {
      ...check,
      state,
      at: new Date().toLocaleTimeString('vi-VN'),
      ...(state === 'closed' ? { outcome, reason } : {}),
    })
    open('Tổng quan')
  }
  return (
    <>
      <div className="filters">
        {tabs.map((t) => (
          <button key={t} aria-pressed={tab === t} onClick={() => open(t)}>
            {t}
          </button>
        ))}
      </div>
      <div className="case-columns">
        <div>
          {tab === 'Tổng quan' ? (
            children
          ) : tab === 'AI Trace' ? (
            <>
              <h3>Diễn biến theo lần chốt</h3>
              <p>
                Gói {item.model} · R{item.version} · P1 {item.scenario.score ?? 'Thiếu tín hiệu'}
              </p>
              {item.traces.length ? (
                item.traces.map((t, i) => (
                  <div className="line" key={i}>
                    <b>
                      {i + 1} · {t.decision} · {t.at}
                    </b>
                    <p>
                      {t.method} · {t.questions} câu · {t.calls} lượt gọi ·{' '}
                      {t.card ?? 'Không có thẻ'}
                    </p>
                  </div>
                ))
              ) : (
                <p>Chưa có lượt chốt.</p>
              )}
            </>
          ) : !allowed ? (
            <div className="locked" role="status">
              <LockKeyhole />
              <h3>Nội dung được bảo vệ</h3>
              <p>
                {!specialist
                  ? 'Vai trò vận hành chỉ xem tóm tắt.'
                  : !assigned
                    ? 'Chỉ mở khi chuyên viên đang xử lý yêu cầu.'
                    : 'Người dùng chưa cho phép xem phần này.'}
              </p>
            </div>
          ) : chat ? (
            <>
              <h3>Hội thoại đã xác nhận</h3>
              {item.answers.length ? (
                item.answers.map((a) => (
                  <div className="line" key={a.key}>
                    <p>{questions[a.key].text}</p>
                    <b>{a.value}</b>
                  </div>
                ))
              ) : (
                <p>Không có câu trả lời.</p>
              )}
            </>
          ) : (
            <CaseMedia key={tab} item={item} audio={tab === 'Âm thanh'} />
          )}
        </div>
        <aside>
          <h3>Kiểm tra độc lập</h3>
          <p role="status">
            {check
              ? {
                  pending: 'Chờ tiếp nhận',
                  assigned: 'Đang kiểm tra',
                  closed: 'Đã phản hồi',
                  cancelled: 'Đã hủy',
                }[check.state]
              : 'Chưa có yêu cầu'}
          </p>
          {specialist && check?.state === 'pending' && (
            <button className="primary" onClick={() => transition('assigned')}>
              Tiếp nhận yêu cầu
            </button>
          )}
          {assigned && (
            <form
              onSubmit={(e) => {
                e.preventDefault()
                if (outcome && reason) transition('closed')
              }}
            >
              <label>
                Nhận định
                <select
                  aria-label="Nhận định"
                  required
                  value={outcome}
                  onChange={(e) => setOutcome(e.target.value)}
                >
                  <option value="">Chọn nhận định</option>
                  {['Đồng ý với hướng dẫn', 'Đánh dấu sai lệch', 'Chưa đủ bằng chứng'].map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
              <label>
                Căn cứ
                <select
                  aria-label="Căn cứ"
                  required
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                >
                  <option value="">Chọn căn cứ</option>
                  {[
                    'Cần xác minh nguồn',
                    'Thiếu tín hiệu',
                    'Sai ngữ cảnh',
                    'Yêu cầu cung cấp mã',
                    'Yêu cầu giao dịch',
                  ].map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
              <small>
                Chủ hồ sơ sẽ thấy hai lựa chọn này. Giữ nguyên điểm và quyết định tự động.
              </small>
              <button className="primary" disabled={!outcome || !reason}>
                Gửi phản hồi chuyên viên
              </button>
            </form>
          )}
          {check?.state === 'closed' && (
            <p>
              {check.outcome} · {check.reason}
            </p>
          )}
          <details>
            <summary>Xem trước bản xuất</summary>
            <pre>{JSON.stringify(report, null, 2)}</pre>
            <a
              className="link"
              download={'vet-' + report.case + '.json'}
              href={
                'data:application/json;charset=utf-8,' +
                encodeURIComponent(JSON.stringify(report, null, 2))
              }
            >
              <FileDown />
              Tải tóm tắt
            </a>
          </details>
        </aside>
      </div>
    </>
  )
}
