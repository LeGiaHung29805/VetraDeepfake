import type { Trace, Step, VeeSummary } from './api'

export const states: Record<string, string> = {
  ACTIVE: 'Đang mở',
  STOPPED: 'Đã dừng hỏi',
  FINALIZED: 'Đã chốt',
}
const labels: Record<string, string> = {
  TECHNICAL: 'Kỹ thuật',
  RULE: 'Luật 003',
  QUESTION: 'Hội thoại',
  SESSION: 'Phiên Vee',
  KNOWLEDGE: 'Tri thức',
  SHADOW: 'Shadow',
  EXPLAIN: 'EXPLAIN',
}
const reasons: Record<string, string> = {
  EXPIRED: 'Quyền nguồn đã hết hạn',
  QUARANTINE: 'Nội dung đang cách ly',
  REVOKED: 'Đã thu hồi',
  OPEN_QUESTION: 'Còn câu hỏi chưa xử lý',
  ELIGIBLE: 'Đủ điều kiện đặt chỗ',
  MATCH: 'Có thẻ phù hợp',
  HINT: 'Có gợi ý câu hỏi',
  ERROR: 'Không tra được nguồn',
  NOT_RUN: 'Không chạy bước này',
  ALREADY_FINALIZED: 'Hồ sơ từng chốt, không mở thêm lượt',
  ALREADY_RESERVED: 'Hồ sơ đã đặt lượt',
  NOT_VERIFY: 'Không thuộc nhánh xác minh đủ điều kiện',
  RESUMED: 'Nhận lại cùng lệnh, dùng phiên hiện có',
  STARTED: 'Mở phiên Vee V2',
  STOPPED: 'Dừng hỏi theo yêu cầu',
  UPDATED: 'Đã lưu phiên bản mới',
  REOPENED: 'Mở lại để sửa',
  FINALIZED: 'Đã lưu lệnh chốt',
  ATTACHED: 'Đã gắn kết quả P1',
  PENDING: 'Đang chờ P1',
  UNAVAILABLE: 'Chưa có kết quả dùng được',
  ANSWERED: 'Đã nhận câu trả lời',
  RETRACTED: 'Đã rút câu trả lời',
  REPLACED: 'Đã sửa câu trả lời',
  SKIPPED_BY_USER: 'Người xem bỏ qua câu',
  PAUSE: 'Dừng hỏi vì đã đủ căn cứ cảnh báo',
  USER_STOP: 'Người xem dừng hỏi',
  LIMIT_REACHED: 'Đã dùng hết ba câu chủ động',
  CONFLICT: 'Dữ kiện mâu thuẫn',
  NO_ELIGIBLE_QUESTION: 'Không còn câu hỏi phù hợp',
  CARD_GATE_CLOSED: 'Không có lựa chọn đổi được thẻ chính',
  CARD_GATE_OPEN: 'Có lựa chọn đổi được thẻ chính',
  PAUSE_FIRST: 'Trả cảnh báo trước, chờ đọc thẻ bổ sung',
  NOT_NEEDED: 'Chưa cần tra kho',
  PRIMARY_ELIGIBLE: 'Khớp thẻ chính còn quyền',
  SPECIFIC_OVER_GENERIC: 'Ưu tiên thẻ cụ thể',
  ALLOWED_PAIR: 'Khớp cặp thẻ bổ trợ',
  NEEDS_EVIDENCE: 'Còn thiếu dữ kiện',
  NO_CARD: 'Đã tra bản ghim, chưa có thẻ phù hợp',
  READ_FAILED: 'Đọc kho gặp lỗi',
  VALIDATION_FAILED: 'Lỗi kiểm tra kho',
  PIN_MISSING: 'Không có bản ghim',
  PIN_MISMATCH: 'Sai bản ghim',
  RIGHTS_DENIED: 'Chưa đủ quyền sử dụng',
  QUESTION_ONLY: 'Chỉ gợi ý câu hỏi',
  CARD_BLOCKED: 'Thẻ bị chặn',
  SOURCE_BLOCKED: 'Nguồn bị chặn',
  RELEASE_BLOCKED: 'Bản phát hành bị chặn',
  NOT_PILOT: 'Ngoài phiên giải thích thử nghiệm',
  NOT_REQUESTED: 'Không yêu cầu diễn giải',
  INELIGIBLE: 'Chưa đủ điều kiện diễn giải',
  AVAILABLE: 'Đủ điều kiện để chọn diễn giải',
  RESERVED: 'Đã đặt một lượt',
  DISPATCHED: 'Đã giao cho bộ giả lập',
  ACCEPTED: 'Đã kiểm tra và chấp nhận',
  RETURNED: 'Máy chủ chuẩn bị trả kết quả',
  TIMEOUT: 'Hết thời gian',
  INVALID_GROUNDING: 'Căn cứ không khớp',
  SCHEMA_INVALID: 'Sai cấu trúc',
  ADAPTER_ERROR: 'Lỗi bộ giả lập',
  SOURCE_REVOKED: 'Nguồn bị thu hồi',
  STALE_REVISION: 'Phiên bản không còn hiệu lực',
  DISABLED: 'Đang tắt',
  NOT_PINNED: 'Không ghim chính sách',
  STALE: 'Dữ kiện đã thay đổi',
  FAILED: 'Ghi nhận thất bại',
  ACCESS_OR_VERSION: 'Lỗi quyền hoặc phiên bản',
  INVALID_OR_UNAVAILABLE: 'Nguồn không khả dụng hoặc sai định dạng',
  RECORDED: 'Đã ghi nhận',
}
const risk: Record<string, string> = {
  NA: 'Chưa áp dụng điểm',
  RANGE: 'Có khoảng điểm',
  EXACT: 'Có điểm xác định',
  BASE_ONLY: 'Chỉ có mức nền',
  CONFLICT: 'Dữ kiện mâu thuẫn',
}

export function VeeHeader({ v, trace }: { v: VeeSummary; trace: Trace }) {
  const steps = trace.events.filter((e) => e.stage === 'VEE') as (Trace['events'][number] & Step)[]
  const rules = steps.filter((e) => e.kind === 'RULE' && e.context.winner && e.context.transition)
  const changes = rules.filter((e, i) => i === 0 || e.context.rule !== rules[i - 1].context.rule)
  const pause = rules.find((e) => e.context.action === 'PAUSE')
  const extra = steps
    .filter((e) => e.context.purpose === 'PAUSE_EXTRA' && e.context.lookup === 'MATCH')
    .at(-1)
  const shadow = steps.filter((e) => e.reason === 'SAVED')
  const outside = steps.some((e) => e.reason === 'NOT_PILOT' && e.version === v.version)
  const atPause = pause?.context.attachment
  const p1 =
    atPause === 'PENDING'
      ? 'P1 còn chờ khi cảnh báo'
      : atPause === 'ATTACHED'
        ? 'P1 đã gắn khi cảnh báo'
        : null
  const questions = steps.filter((e) => e.reason === 'ISSUED' && e.context.active)
  const stopped = steps.some((e) => e.kind === 'QUESTION' && e.reason === 'PAUSE')
  const explain =
    v.explain ??
    (outside
      ? 'Ngoài phiên thử nghiệm'
      : trace.missing_sources.some((s) => s.startsWith('vee.explain.'))
        ? 'Thiếu nguồn'
        : 'Chưa ghi nhận lượt')
  const facts: [string, (string | null)[]][] = [
    ['Quyết định', [changes.map((e) => e.context.rule).join(' → ')]],
    ['Kỹ thuật', [p1, v.attachment === 'ATTACHED' ? 'P1 hiện đã gắn' : null]],
    [
      'Hội thoại',
      [
        questions.map((e) => e.context.question_id).join(', '),
        'Đã hỏi ' + v.asked + '/3',
        stopped ? 'Dừng hỏi vì PAUSE' : null,
      ],
    ],
    [
      'Kho ghim',
      [
        v.release ?? 'Chưa rõ bản kho',
        steps.some((e) => e.reason === 'PAUSE_FIRST') ? 'Hoãn đọc thẻ lúc cảnh báo' : null,
        extra ? 'Đọc bổ sung khớp ' + (extra.context.cards?.join(' + ') || 'thẻ') : null,
      ],
    ],
    [
      'Risk Shadow',
      [
        v.risk_policy ?? 'Không ghim Shadow',
        (v.shadow_records ?? '—') + ' bản ghi',
        ...shadow.map((e) => 'r' + e.revision + ' ' + e.context.result),
      ],
    ],
    ['EXPLAIN', [explain]],
    [
      'Chốt hồ sơ',
      [
        'Phiên bản ' + v.version,
        (v.finalizations ?? '—') + ' lượt chốt',
        steps.some((e) => e.reason === 'RESUMED') ? 'Gửi lại không tạo phiên bản mới' : null,
      ],
    ],
  ]
  return (
    <section className="vee-summary" aria-label="Tóm tắt phiên Vee">
      <div className="row">
        <strong>Vee V2 · {states[v.state]}</strong>
        <b className={v.action === 'PAUSE' ? 'vee-pause' : undefined}>
          {v.action ?? 'Chưa đo hành động'}
        </b>
      </div>
      <dl>
        {facts.map(
          ([label, entries]) =>
            entries.some(Boolean) && (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{entries.map((entry, i) => entry && <span key={i}>{entry}</span>)}</dd>
              </div>
            ),
        )}
      </dl>
      {trace.truncated && <small>Các mốc trên chỉ lấy từ phần trace đang hiển thị.</small>}
    </section>
  )
}

function describe(e: Step & { kind: string }) {
  const c = e.context
  if (e.kind === 'RULE') {
    const why =
      c.rule === 'R13'
        ? 'Thiếu nội dung đủ căn cứ'
        : c.rule === 'R01'
          ? 'Đủ căn cứ cảnh báo về yêu cầu chia sẻ bí mật'
          : c.template
    return `${c.rule} → ${c.action} · ${why}`
  }
  if (e.kind === 'EXPLAIN' && e.reason === 'PAUSE') return 'Cảnh báo ngay, bỏ qua diễn giải'
  if (e.kind === 'EXPLAIN' && e.reason === 'UNAVAILABLE') return 'Thiếu nguồn kiểm tra EXPLAIN'
  if (e.reason === 'SAVED') return 'Đã lưu · ' + risk[c.result!]
  if (e.reason === 'ISSUED')
    return c.active
      ? c.question_id === 'Q01'
        ? 'Hỏi để phân biệt tự nhập với chia sẻ'
        : 'Hỏi để làm rõ dữ kiện còn thiếu'
      : 'Người xem tự mở câu'
  return reasons[e.reason] ?? e.reason
}

export function VeeRow({ event }: { event: Trace['events'][number] & Step }) {
  const c = event.context
  const info = [
    c.question_id,
    c.cards?.join(' + '),
    c.release,
    c.lookup,
    c.result,
    c.winner ? 'Quyết định chung' : null,
    c.attachment && event.kind === 'RULE' ? 'P1 ' + c.attachment : null,
    c.asked != null ? 'Hỏi ' + c.asked + '/3' : null,
  ].filter(Boolean)
  return (
    <li className={'vee-event vee-' + (c.action === 'PAUSE' ? 'alert' : event.status)}>
      <details>
        <summary>
          <span>
            {labels[event.kind]} · v{event.version}{' '}
            {event.work_index ? ' · Việc ' + event.work_index : ''}
          </span>
          <strong>{describe(event)}</strong>
          {info.length > 0 && (
            <span className="vee-tags">
              {info.map((item, i) => (
                <span key={i}>{item}</span>
              ))}
            </span>
          )}
        </summary>
        <div className="vee-tags">
          {[
            event.source,
            event.status,
            event.reason,
            c.mode,
            c.template,
            c.purpose,
            c.issue != null ? 'Lần phát #' + c.issue : null,
            event.revision != null ? 'Dữ kiện r' + event.revision : null,
            c.operation_index ? 'Thao tác ' + c.operation_index : null,
          ]
            .filter(Boolean)
            .map((code, i) => (
              <span key={i}>{code}</span>
            ))}
        </div>
        <small>
          <time dateTime={event.observed_at}>
            {new Date(event.observed_at).toLocaleString('vi-VN')}
          </time>
          <span>
            {event.duration_ms == null ? 'Chưa đo thời lượng' : event.duration_ms + ' ms'}
          </span>
        </small>
      </details>
    </li>
  )
}
