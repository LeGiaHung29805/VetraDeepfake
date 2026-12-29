import { RagOverview } from './RagOverview'
import { reasons } from './VeeTrace'
import type { VeeMetrics } from './api'
import { Activity, BookOpen, MessageCircle, ShieldCheck } from 'lucide-react'

const display = (x?: number | null) => (x == null ? '—' : x.toLocaleString('vi-VN'))
const duration = (value: number | null) =>
  value == null ? 'chưa đo' : value === 0 ? '<1 ms' : display(value) + ' ms'
const explanations: Record<string, string> = {
  ...reasons,
  INSUFFICIENT: 'Thiếu căn cứ',
  VERIFY: 'Cần xác minh',
  NO_MATCH: 'Chưa khớp luật',
  NOT_PILOT: 'Ngoài phiên thử nghiệm',
  UNKNOWN: 'Chưa rõ chế độ',
  SIMULATION: 'Giả lập',
  PAUSE: 'Dừng để cảnh báo',
  SHADOW: 'Shadow nội bộ',
  EXACT: 'Điểm xác định',
  RANGE: 'Khoảng điểm',
  NA: 'Chưa áp dụng',
  BASE_ONLY: 'Chỉ có mức nền',
  NO_VALID_SAMPLES: 'Chưa có mẫu thời gian hợp lệ',
  'explain.tokens': 'Token EXPLAIN',
  'explain.cost': 'Chi phí EXPLAIN',
  'explain.provider_calls': 'Số lần gọi ngoài',
  'latency.pause_first': 'Độ trễ PAUSE đầu',
  'latency.question': 'Chọn câu được phát',
  'latency.QUESTION_GATE': 'Kiểm thẻ trước khi hỏi',
  'latency.EXPLAIN_GATE': 'Tra kho trước EXPLAIN',
  'latency.EXPLAIN': 'Tạo và kiểm diễn giải giả lập',
  'latency.SHADOW': 'Chấm Shadow',
  'latency.rule': 'Thời gian áp luật',
  'latency.GUIDANCE': 'Thời gian tra thẻ',
  'latency.PAUSE_EXTRA': 'Thời gian đọc bổ sung',
  EMPTY_DENOMINATOR: 'Chưa có mẫu để tính tỷ lệ',
  SOURCE_UNAVAILABLE: 'Thiếu nguồn đo',
  SOURCE_LIMIT: 'Vượt giới hạn nguồn đo',
  NOT_MEASURED: 'Chưa đo',
  LEGACY_UNOBSERVED: 'Thiếu quan sát ở phiên cũ',
  INCONSISTENT: 'Dữ liệu không nhất quán',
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
const groups: Record<string, string> = {
  sessions: 'Phiên', finalizations: 'Chốt', questions: 'Hội thoại',
  decisions: 'Quyết định', knowledge: 'Kho ghim', shadow: 'Risk Shadow',
  rag: 'Tra cứu RAG', explain: 'EXPLAIN', latency: 'Thời lượng', v2: 'Vee',
}
function caption(key: string) {
  for (const prefix of ['EXPLAIN_GATE', 'QUESTION_GATE']) {
    if (key.startsWith(prefix + '_')) {
      const reason = key.slice(prefix.length + 1)
      return explanations[prefix] + ' · ' + (explanations[reason] ?? reason)
    }
  }
  return key === 'matches' ? 'Lượt khớp' : (explanations[key] ?? key)
}
function Breakdown({
  title,
  values,
}: {
  title: string
  values: Record<string, number | null> | null
}) {
  const entries = Object.entries(values ?? {}).filter(([, n]) => n != null && n > 0)
  return (
    <section className="vee-breakdown">
      <h3>{title}</h3>
      {entries.length ? (
        <dl>
          {entries.map(([key, n]) => (
            <div key={key}>
              <dt>{caption(key)}</dt>
              <dd>{display(n)}</dd>
            </div>
          ))}
        </dl>
      ) : (
        <p>{values ? 'Không có lượt' : 'Thiếu nguồn đo'}</p>
      )}
    </section>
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
      detail: [`Tự mở ${display(q?.context_issued)}`, `Bỏ qua ${display(q?.skipped)}`],
    },
    {
      icon: BookOpen,
      title: 'Kho ghim',
      main: display(k?.matches),
      unit: 'lượt khớp thẻ',
      detail: [`${display(k?.matched_cases)} hồ sơ`, `Hoãn đọc ${display(k?.deferred)}`],
    },
    {
      icon: ShieldCheck,
      title: 'Risk Shadow',
      main: display(s?.records),
      unit: 'bản đã lưu',
      detail: [
        `Có điểm ${display(s?.scored_records)}`,
        `Phiên bản dữ kiện ${display(s?.revisions)}`,
      ],
    },
    {
      icon: Activity,
      title: 'EXPLAIN',
      main: display(e?.reserved),
      unit: 'lượt đặt chỗ',
      detail: [`Giao giả lập ${display(e?.dispatched)}`, `Gọi ngoài ${display(e?.provider_calls)}`],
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
            <strong>{main}</strong>
            <span>{unit}</span>
            <p>
              {detail.map((line) => (
                <span key={line}>{line}</span>
              ))}
            </p>
          </article>
        ))}
      </div>
      <RagOverview v={v} />
      <Breakdown title="Lý do dừng hỏi" values={v.stop_reasons} />
      <details>
        <summary>Xem luật, cấu hình, mẫu số và thời lượng</summary>
        <p>
          Quan sát Vee gần nhất ·{' '}
          {v.observed_through ? new Date(v.observed_through).toLocaleString('vi-VN') : 'Chưa có'}
        </p>
        <h3>Cấu hình tiến trình hiện tại</h3>
        <dl className="vee-runtime">
          {[
            ['Vee', v.runtime.v2],
            ['Kho', v.runtime.knowledge],
            ['Risk cấu hình', v.runtime.risk_configured],
            ['Risk hiệu lực', v.runtime.risk],
            ['EXPLAIN', v.runtime.explain],
            ['Ghi quan sát', v.runtime.monitoring],
          ].map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        {v.modes && <>
          <h3>Chế độ đã quan sát trong lứa</h3>
          <small>Mỗi hồ sơ tính một lần trong từng chế độ đã ghi nhận. Một hồ sơ có thể đổi chế độ.</small>
          <div className="vee-breakdowns">
            {Object.entries(v.modes).map(([key, counts]) => (
              <Breakdown key={key} title={groups[key] ?? key} values={counts} />
            ))}
          </div>
        </>}
        <h3>Phiên và câu trả lời</h3>
        <dl className="vee-runtime">
          {(
            [
              ['Đang mở', v.active],
              ['Dừng hỏi', v.stopped],
              ['Sửa', q?.edited],
              ['Rút', q?.retracted],
              ['Trả lời tự mở', q?.context_answered],
            ] as const
          ).map(([label, n]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{display(n)}</dd>
            </div>
          ))}
        </dl>
        <div className="vee-breakdowns">
          <Breakdown title="Quyết định trong lứa" values={v.decisions} />
          <Breakdown title="Kho" values={k} />
          <Breakdown title="Shadow" values={s} />
          <Breakdown title="EXPLAIN" values={e} />
        </div>
        {v.group_coverage && <>
          <h3>Độ phủ nguồn theo nhóm</h3>
          <small>Hồ sơ quan sát được trên số phiên Vee. Có nguồn chưa đồng nghĩa với có lượt xử lý.</small>
          <div className="vee-ratios">
            {Object.entries(v.group_coverage).map(([key, g]) => (
              <p key={key}>
                <span>{groups[key] ?? key} · {g.source}</span>
                <strong>{display(g.observed_cases)} / {display(g.expected_cases)}</strong>
                <span>{g.complete ? 'Đủ nguồn' : explanations[g.reason ?? ''] ?? 'Thiếu nguồn'}</span>
              </p>
            ))}
          </div>
        </>}
        <h3>Độ phủ và mẫu số</h3>
        <div className="vee-ratios">
          {Object.entries(v.coverage).map(([key, val]) => (
            <p key={key}>
              <span>{explanations[key] ?? key}</span>
              <strong>
                {display(val.numerator)}/{display(val.denominator)} ·{' '}
                {val.ratio == null ? 'Chưa tính' : display(Math.round(1000 * val.ratio) / 10) + '%'}
              </strong>
            </p>
          ))}
        </div>
        <h3>Thời lượng từng bước</h3>
        <small>PAUSE đầu tính từ lúc nhận yêu cầu đến khi máy chủ chuyển phản hồi cho lớp HTTP.</small>
        {Object.entries(v.latency ?? {}).map(([key, d]) => (
          <p className="vee-latency" key={key}>
            <strong>
              {explanations['latency.' + key] ?? key}
            </strong>
            <span>P50 {duration(d.p50_ms)}</span>
            <span>P95 {duration(d.p95_ms)}</span>
            <span>n={d.n}</span>
            <span>Thiếu {d.missing}</span>
          </p>
        ))}
        {Object.entries(v.missing_fields).map(([key, reason]) => (
          <small key={key}>
            {explanations[key.replace(/^coverage\./, '')] ?? key} · {explanations[reason] ?? reason}
          </small>
        ))}
      </details>
      <small>
        Dấu — biểu thị số liệu chưa có. Đếm lệnh chốt đã lưu. Shadow không quyết định cảnh báo.
      </small>
    </section>
  )
}
