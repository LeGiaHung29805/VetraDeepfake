import { ragAmount, ragPhase, ragProgress, ragReason } from './ragLabels'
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
const ruleLabels: Record<string, string> = {
  R01: 'Tạm dừng khi có yêu cầu bí mật đủ căn cứ.',
  R02: 'Yêu cầu chuyển tiền kèm áp lực.',
  R03: 'Người dùng xác nhận tên người nhận khác tên người đang liên hệ trong yêu cầu thanh toán.',
  R04: 'Yêu cầu cài ứng dụng hoặc chia sẻ màn hình kèm áp lực.',
  R05: 'Yêu cầu trả trước kèm thúc ép.',
  R06: 'Đề nghị thanh toán cần đối chiếu.',
  R07: 'Kiểm lại điều kiện trả trước.',
  R08: 'Đối chiếu nguồn yêu cầu thao tác.',
  R09: 'Làm rõ áp lực hành động.',
  R10: 'Người xem xác nhận khác tên, cần đối chiếu thêm.',
  R11: 'Kiểm tra nguồn nghi ngờ.',
  R12: 'Giữ cả hai nguồn mâu thuẫn.',
  R13: 'Chưa có nội dung dùng được.',
  R14: 'Chưa có quy tắc phù hợp, không bảo đảm an toàn.',
}
export const reasons: Record<string, string> = {
  ...ragReason,
  OVERDUE: 'Quá hạn, chưa có kết quả',
  FALLBACK: 'Đã dùng phương án dự phòng',
  ALREADY_KNOWN: 'Đã có dữ kiện',
  CLOSED: 'Đã đóng câu hỏi',
  LEGACY_UNOBSERVED: 'Phiên cũ chưa có quan sát',
  SOURCE_UNAVAILABLE: 'Không đọc được nguồn',
  MISS: 'Không khớp thẻ',
  PAUSE_SENT: 'Trả cảnh báo PAUSE',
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
  const d = v.digest
  const rulePath = [...new Set([d?.first_rule, d?.latest_rule].filter(Boolean))].join(' → ')
  const phase = d?.pause_attachment
  const known = (code?: string | null) => code ? reasons[code] ?? code : null
  const missing = (source: string) => trace.missing_sources.some(s => s.startsWith('vee.' + source + '.'))
  const kb = d?.knowledge_reason === 'PAUSE_FIRST' ? 'Chờ đọc bổ sung'
    : d?.lookup === 'MATCH'
      ? (d.deferred ? 'Đọc bổ sung khớp ' : 'Khớp ') + (d.cards.join(' + ') || 'thẻ')
      : known(d?.knowledge_reason) ?? 'Chưa có quan sát'
  const explain = missing('explain') ? 'Thiếu nguồn EXPLAIN'
    : known(v.explain) ?? known(d?.explain_reason) ?? 'Chưa ghi nhận lượt'
  const facts: [string, (string | null)[]][] = [
    ['Quyết định', [
      rulePath || 'Chưa đo luật',
      v.decision_at && v.decision_version != null
        ? 'Gần nhất · v' + v.decision_version + ' · ' + new Date(v.decision_at).toLocaleString('vi-VN')
        : 'Chưa đo thời điểm quyết định',
    ]],
    ['Kỹ thuật', [
      phase === 'PENDING' ? 'P1 còn chờ khi cảnh báo' : phase === 'ATTACHED' ? 'P1 đã gắn khi cảnh báo' : null,
      v.attachment === 'ATTACHED' ? 'P1 đã gắn' : known(v.attachment) ?? 'Chưa đo P1',
    ]],
    ['Hội thoại', [
      d?.questions.join(', ') ?? null,
      'Đã hỏi ' + v.asked + '/3',
      d?.stop_reason === 'PAUSE' ? 'Dừng hỏi vì PAUSE' : known(d?.stop_reason),
    ]],
    ['Kho ghim', [
      v.release ?? 'Chưa rõ bản kho',
      d?.deferred ? 'Hoãn đọc thẻ lúc cảnh báo' : null,
      kb,
    ]],
    ['Risk Shadow', [
      v.risk_policy ?? 'Không ghim Shadow',
      (v.shadow_records ?? '—') + ' bản ghi',
      ...Object.entries(d?.shadow_results ?? {}).map(([key, n]) => key + (n > 1 ? ' × ' + n : '')),
      d && (v.shadow_records ?? 0) > Object.values(d.shadow_results).reduce((a, n) => a + n, 0)
        ? 'Hiển thị dữ kiện đầu và cuối' : null,
    ]],
    ['EXPLAIN', [explain]],
    ['Chốt hồ sơ', [
      'Phiên bản ' + v.version,
      (v.finalizations ?? '—') + ' lượt chốt',
      d?.replayed ? 'Gửi lại không tạo phiên bản mới' : null,
    ]],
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
      {trace.truncated && <small>Danh sách chỉ hiện 200 mốc đầu. Tóm tắt dùng các nguồn còn đọc được.</small>}
    </section>
  )
}

function describe(e: Step & { kind: string }) {
  const c = e.context
  if (c.rag) {
    if (e.reason === 'DISPATCHED')
      return c.rag.mode === 'GEMINI' ? 'Đã gửi đến Gemini' : 'Chạy kiểm thử cục bộ'
    if (e.reason === 'RECORDED') return 'Đã nhận kết quả'
    return reasons[e.reason] ?? e.reason
  }
  if (e.kind === 'RULE') {
    const why = ruleLabels[c.rule ?? ''] ?? 'Chưa rõ lý do áp luật'
    return `${c.rule} → ${c.action} · ${why}`
  }
  if (e.reason === 'RECORDED' && e.kind === 'SHADOW') return 'Đã đo thời gian chấm Shadow'
  if (e.reason === 'RECORDED' && e.kind === 'EXPLAIN') return 'Đã đo diễn giải giả lập'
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
  const r = c.rag
  const info = [
    r?.progress && ragProgress[r.progress],
    r?.mode === 'TEST' ? 'Kiểm thử' : r ? 'Gemini' : null,
    r?.candidates != null ? r.candidates + ' ứng viên' : null,
    r?.sources != null ? r.sources + ' trích dẫn' : null,
    r?.input_tokens != null ? 'Token vào ' + r.input_tokens + ' · ra ' + r.output_tokens : null,
    r?.tenths_micro_usd != null ? 'Ước tính ' + ragAmount(r.tenths_micro_usd) : null,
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
            {r ? 'RAG · ' + ragPhase[r.phase] : labels[event.kind]} · v{event.version}{' '}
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
            r && 'Lượt ' + r.turn.slice(0, 8),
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
            {event.duration_ms == null ? 'Chưa đo thời lượng' : event.duration_ms === 0 ? '<1 ms' : event.duration_ms + ' ms'}
          </span>
        </small>
      </details>
    </li>
  )
}
