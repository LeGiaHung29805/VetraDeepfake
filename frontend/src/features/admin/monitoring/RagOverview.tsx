import type { VeeMetrics } from './api'
import { ragAmount, ragPhase } from './ragLabels'
import { reasons } from './VeeTrace'

const modes: Record<string, string> = {
  GEMINI: 'Gemini', TEST: 'Kiểm thử', DISABLED: 'Tắt', ON: 'Bật', OFF: 'Tắt',
  UNAVAILABLE: 'Chưa sẵn sàng',
}
const count = (n: number) => n.toLocaleString('vi-VN')
const time = (n?: number | null) => {
  if (n == null) return 'chưa đo'
  if (n >= 1000) return (n / 1000).toLocaleString('vi-VN', { minimumFractionDigits: 3 }) + ' s'
  return n === 0 ? '<1 ms' : count(n) + ' ms'
}

export function RagOverview({ v }: { v: VeeMetrics }) {
  const r = v.rag
  if (!r?.cases && v.runtime.rag_configured !== 'ON' && !v.runtime.rag) return null
  const mode = modes[v.runtime.rag] ?? 'Chưa rõ'
  const configured = modes[v.runtime.rag_configured] ?? 'Chưa rõ'
  const latency = r?.latency.RESPONSE
  return (
    <section className="rag-panel" aria-label="Tra cứu RAG của Vee">
      <div className="rag-heading">
        <h3>Tra cứu RAG của Vee</h3>
        <span>Cấu hình · {configured}</span>
        <span>Hiệu lực · {mode}</span>
      </div>
      {!r ? (
        <p>Chưa có số liệu tra cứu trong khoảng này.</p>
      ) : !r.cases ? (
        <p>Chưa ghi nhận lượt tra cứu trong các hồ sơ đã chọn.</p>
      ) : (
        <>
          <dl className="vee-runtime">
            {[
              ['Phản hồi', count(r.attempts)], ['Có nguồn', count(r.grounded)],
              ['Thiếu căn cứ', count(r.abstained)], ['Dự phòng', count(r.fallback)],
              ['Chặn trước khi gửi', count(r.blocked)], ['P95 máy chủ', time(latency?.p95_ms)],
            ].map(([name, value]) => (
              <div key={name}><dt>{name}</dt><dd>{value}</dd></div>
            ))}
          </dl>
          <p>{count(r.cases)} hồ sơ · {count(r.citations)} trích dẫn · {count(r.provider_calls)} lượt gửi Gemini
            {' · '}{ragAmount(r.tenths_micro_usd)} ước tính từ biên nhận</p>
          {r.unmetered > 0 && <p className="rag-warning">Còn {count(r.unmetered)} lượt thiếu số đo phí.</p>}
          {r.test_calls > 0 && <p>Có {count(r.test_calls)} lượt gọi kiểm thử trong nhóm hồ sơ. Các lượt này không tính phí Gemini.</p>}
          <details>
            <summary>Lượt gửi, token, lý do và thời lượng từng bước</summary>
            <div className="vee-breakdowns">
              <section className="vee-breakdown">
                <h3>Gửi và nhận</h3>
                <dl>
                  {([
                    ['Đặt lượt', r.reserved], ['Gemini Embedding', r.embed_calls],
                    ['Flash-Lite', r.select_calls], ['Token vào', r.input_tokens],
                    ['Token ra', r.output_tokens], ['Thiếu biên nhận', r.unmetered],
                  ] as const).map(([name, value]) => (
                    <div key={name}><dt>{name}</dt><dd>{count(value)}</dd></div>
                  ))}
                </dl>
              </section>
              <section className="vee-breakdown">
                <h3>Kết quả trả về</h3>
                {!r.attempts && <p>Chưa ghi nhận phản hồi.</p>}
                <dl>
                  {Object.entries(r.reasons).map(([code, n]) => (
                    <div key={code}><dt>{reasons[code] ?? code}</dt><dd>{count(n)}</dd></div>
                  ))}
                </dl>
              </section>
              {([
                ['Vì sao Vee từ chối', r.abstention_reasons],
                ['Vì sao lượt tra cứu bị chặn', r.blocked_reasons],
              ] as const).map(([title, counts]) => counts && Object.keys(counts).length > 0 && (
                <section className="vee-breakdown" key={title}>
                  <h3>{title}</h3>
                  <dl>
                    {Object.entries(counts).map(([code, n]) => (
                      <div key={code}><dt>{reasons[code] ?? code}</dt><dd>{count(n)}</dd></div>
                    ))}
                  </dl>
                </section>
              ))}
            </div>
            {['EMBED', 'DENSE', 'SELECT', 'EVIDENCE', 'RESPONSE'].map(phase => {
              const d = r.latency[phase]
              if (!d) return null
              return (
                <p className="vee-latency" key={phase}>
                  <strong>{ragPhase[phase]}</strong>
                  <span>P50 {time(d.p50_ms)}</span><span>P95 {time(d.p95_ms)}</span>
                  <span>{count(d.n)} mẫu{d.missing ? ' · Thiếu ' + count(d.missing) : ''}</span>
                </p>
              )
            })}
            <small>Thời gian phía máy chủ. Chi phí ước tính chỉ gồm lượt tra cứu có biên nhận, chưa gồm lập chỉ mục.</small>
          </details>
        </>
      )}
    </section>
  )
}
