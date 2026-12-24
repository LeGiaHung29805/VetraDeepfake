import type { VeeMetrics } from './api'
import { Activity, BookOpen, MessageCircle, ShieldCheck } from 'lucide-react'

const display = (x?: number | null) => (x == null ? '—' : x.toLocaleString('vi-VN'))
const explanations: Record<string, string> = {
  pause_pending: 'Hồ sơ PAUSE khi chờ P1',
  work_PAUSE: 'Việc PAUSE',
  work_VERIFY: 'Việc VERIFY',
  work_INSUFFICIENT: 'Việc thiếu căn cứ',
  work_NO_MATCH: 'Việc không khớp',
  pinned_cases: 'Hồ sơ ghim',
  saved_cases: 'Hồ sơ đã lưu',
  scored_records: 'Bản có điểm',
  records: 'Bản ghi',
  revisions: 'Phiên bản dữ kiện',
  matched_cases: 'Hồ sơ khớp',
  cards: 'Thẻ',
  eligible: 'Đủ điều kiện',
  deferred: 'Lượt hoãn',
  GUIDANCE: 'Hướng dẫn',
  PAUSE_EXTRA: 'Đọc bổ sung',
  QUESTION_GATE: 'Kiểm tra trước hỏi',
  EXPLAIN_GATE: 'Kiểm tra EXPLAIN',
  reserved: 'Đã đặt',
  dispatched: 'Đã giao',
  accepted_now: 'Đang được chấp nhận',
  returned: 'Đã trả',
  fallback_now: 'Đang dự phòng',
  reserved_now: 'Đang chờ giao',
  dispatched_now: 'Đang chờ kết quả',
  overdue: 'Quá hạn',
  provider_calls: 'Gọi ngoài',
  PAUSE: 'Dừng để cảnh báo',
  USER_STOP: 'Người xem dừng',
  LIMIT_REACHED: 'Đủ ba câu',
  NO_ELIGIBLE_QUESTION: 'Không còn câu phù hợp',
  CONFLICT: 'Mâu thuẫn',
  CARD_GATE_CLOSED: 'Điều kiện thẻ thay đổi',
  answers: 'Câu trả lời / câu chủ động',
  matches: 'Khớp / lượt đủ căn cứ',
  shadow: 'Đã lưu / hồ sơ ghim',
  sessions: 'Có phiên / hồ sơ',
  observations: 'Đủ quan sát / phiên',
  reservations: 'Đặt chỗ / đánh giá P1',
  eligible_reservations: 'Đặt chỗ / đánh giá đủ điều kiện',
}
function list(values: Record<string, number | null> | null) {
  if (!values) return 'Thiếu nguồn đo'
  return (
    Object.entries(values)
      .filter(([, n]) => n != null && n > 0)
      .map(([k, n]) => `${k === 'matches' ? 'Lượt khớp' : (explanations[k] ?? k)} ${n}`)
      .join(' · ') || 'Không có lượt'
  )
}
export function VeeOverview({ v }: { v: VeeMetrics }) {
  const { questions: q, knowledge: k, shadow: s, explain: e } = v
  const cards = [
    {
      icon: MessageCircle,
      title: 'Hội thoại',
      main: `${display(q?.answered)} / ${display(q?.issued)}`,
      unit: 'trả lời / câu chủ động',
      detail: `Tự mở ${display(q?.context_issued)} · Bỏ qua ${display(q?.skipped)}`,
    },
    {
      icon: BookOpen,
      title: 'Kho ghim',
      main: display(k?.matches),
      unit: 'lượt khớp thẻ',
      detail: `${display(k?.matched_cases)} hồ sơ · Hoãn đọc ${display(k?.deferred)}`,
    },
    {
      icon: ShieldCheck,
      title: 'Risk Shadow',
      main: display(s?.records),
      unit: 'bản đã lưu',
      detail: `Có điểm ${display(s?.scored_records)} · Phiên bản dữ kiện ${display(s?.revisions)}`,
    },
    {
      icon: Activity,
      title: 'EXPLAIN',
      main: display(e?.reserved),
      unit: 'lượt đặt chỗ',
      detail: `Giao giả lập ${display(e?.dispatched)} · Gọi ngoài ${display(e?.provider_calls)}`,
    },
  ]
  return (
    <section className="panel block vee-panel" aria-label="Giám sát Vee V2">
      <div className="vee-title">
        <h2>Vee V2</h2>
        <span>
          {v.availability === 'AVAILABLE'
            ? 'Đủ nguồn đo'
            : v.availability === 'NO_DATA'
              ? 'Chưa có phiên'
              : 'Thiếu dữ liệu'}
        </span>
        <a
          href="#vee-cases"
          onClick={(event) => {
            event.preventDefault()
            document.getElementById('vee-cases')?.focus()
          }}
        >
          Truy vết hồ sơ ↓
        </a>
      </div>
      <div className="vee-numbers">
        {(
          [
            ['Phiên', v.sessions],
            ['Từng chốt', v.finalized_cases],
            ['Hiện đã chốt', v.finalized_now],
            ['Lượt chốt', v.finalizations],
            ['Mở lại', v.reopens],
            ['Chưa từng chốt', v.never_finalized],
          ] as const
        ).map(([name, value]) => (
          <div key={name}>
            <strong data-vee={name}>{display(value)}</strong>
            <span>{name}</span>
          </div>
        ))}
      </div>
      <div className="vee-grid">
        {cards.map(({ icon: Icon, title, main, unit, detail }) => (
          <article key={title}>
            <h3>
              <Icon size={17} aria-hidden="true" />
              {title}
            </h3>
            <strong>{main}</strong> {unit}
            <p>{detail}</p>
          </article>
        ))}
      </div>
      <p>
        <b>Lý do dừng hỏi</b> · {list(v.stop_reasons)}
      </p>
      <details>
        <summary>Xem luật, cấu hình, mẫu số và thời lượng</summary>
        <p>
          Quan sát Vee gần nhất ·{' '}
          {v.observed_through ? new Date(v.observed_through).toLocaleString('vi-VN') : 'Chưa có'}
        </p>
        <p>
          Cấu hình tiến trình hiện tại · Vee {v.runtime.v2} · Kho {v.runtime.knowledge} · Risk cấu
          hình {v.runtime.risk_configured} · Hiệu lực {v.runtime.risk} · EXPLAIN {v.runtime.explain}{' '}
          · Đo {v.runtime.monitoring}
        </p>
        <p>
          Đang mở {display(v.active)} · Dừng hỏi {display(v.stopped)} · Sửa {display(q?.edited)} ·
          Rút {display(q?.retracted)} · Trả lời tự mở {display(q?.context_answered)}
        </p>
        <p>Quyết định trong lứa · {list(v.decisions)}</p>
        <p>Kho · {list(k)}</p>
        <p>Shadow · {list(s)}</p>
        <p>EXPLAIN · {list(e)}</p>
        <div className="vee-ratios">
          {Object.entries(v.coverage).map(([key, val]) => (
            <p key={key}>
              {explanations[key] ?? key} · {display(val.numerator)}/{display(val.denominator)} ·{' '}
              {val.ratio == null ? 'Chưa tính' : display(Math.round(1000 * val.ratio) / 10) + '%'}
            </p>
          ))}
        </div>
        {Object.entries(v.latency ?? {}).map(([key, d]) => (
          <p key={key}>
            {key === 'rule' ? 'Áp luật' : key === 'PAUSE_EXTRA' ? 'Đọc bổ sung' : 'Tra thẻ'} · P50{' '}
            {display(d.p50_ms)} ms · P95 {display(d.p95_ms)} ms · n={d.n} · Thiếu {d.missing}
          </p>
        ))}
        {Object.entries(v.missing_fields).map(([key, reason]) => (
          <small key={key}>
            {key} · {reason}{' '}
          </small>
        ))}
      </details>
      <small>
        Dấu — biểu thị số liệu chưa có. Đếm lệnh chốt đã lưu. Shadow không quyết định cảnh báo.
      </small>
    </section>
  )
}
