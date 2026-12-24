import { useEffect, useRef, useState, type FormEvent } from 'react'
import { call, ApiError, accept, monitoring, type User, type Overview, type Trace } from './api'
import './monitoring.css'
import { acceptV3, type Step } from './api'
import { VeeOverview } from './VeeOverview'
import { VeeHeader, VeeRow, states } from './VeeTrace'
import { InferenceReadiness } from '../../../shared/InferenceReadiness'

const initial = 'synthetic=true'
const sources: Record<string, string> = {
  api: 'Tiến trình API',
  worker: 'Worker',
  telemetry: 'Sự kiện đo',
  case_telemetry: 'Đo theo hồ sơ',
  channels: 'Quan sát kênh',
  cohort_limit: 'Vượt giới hạn hồ sơ',
  event_limit: 'Vượt giới hạn sự kiện',
  case_attribution: 'Nguồn gắn thiết bị và worker',
  cases: 'Nguồn hồ sơ',
  finalizations: 'Nguồn bản chốt',
}
const stages: Record<string, string> = {
  ADMISSION: 'Tiếp nhận',
  WORKER: 'Xử lý',
  VERIFICATION: 'Xác minh',
}
const kinds: Record<string, string> = {
  ACCEPTED: 'Đã tiếp nhận',
  REJECTED: 'Bị từ chối',
  DUPLICATE: 'Gửi lại lệnh',
  START: 'Bắt đầu xử lý',
  COMPLETE: 'Hoàn tất xử lý',
  ERROR: 'Lỗi xử lý',
  TIMEOUT: 'Quá thời gian',
  RETRY: 'Thử lại',
  FINALIZE: 'Chốt hướng dẫn',
}
const date = (v: string | null) => (v ? new Date(v).toLocaleString('vi-VN') : 'Chưa quan sát')
const number = (v: number | null | undefined) =>
  v == null ? 'Chưa có số đo' : v.toLocaleString('vi-VN', { maximumFractionDigits: 2 })
const memory = (v: number | null) => (v == null ? 'Chưa có số đo' : number(v / 1048576) + ' MiB')

export function Monitoring({ user, lost }: { user: User; lost: () => void }) {
  const [query, filter] = useState(initial)
  const [data, show] = useState<Overview>()
  const [trace, showTrace] = useState<Trace>()
  const [selected, select] = useState<string>()
  const [busy, lock] = useState(false)
  const [message, notify] = useState('')
  const [onlyTimeout, timeout] = useState(false)
  const epoch = useRef(0)
  const active = useRef<AbortController | null>(null)
  const detail = useRef<HTMLDialogElement>(null)
  const selectedRef = useRef(selected)
  const lostRef = useRef(lost)
  lostRef.current = lost
  selectedRef.current = selected
  async function request<T>(path: string, signal: AbortSignal) {
    try {
      return await call<T>(monitoring + path, 'GET', undefined, user, undefined, acceptV3, signal)
    } catch (error) {
      if (!(error instanceof ApiError) || error.status !== 406 || signal.aborted) throw error
      const url = new URL(monitoring + path, location.origin)
      url.searchParams.delete('protocol')
      url.searchParams.delete('vee_state')
      return call<T>(url.pathname + url.search, 'GET', undefined, user, undefined, accept, signal)
    }
  }
  function clear() {
    selectedRef.current = undefined
    epoch.current++
    active.current?.abort()
    show(undefined)
    showTrace(undefined)
    select(undefined)
    lock(false)
    detail.current?.close()
  }
  async function load(next = query, id = selectedRef.current) {
    active.current?.abort()
    const controller = new AbortController()
    active.current = controller
    const n = ++epoch.current
    const valid = () => epoch.current === n && !controller.signal.aborted
    lock(true)
    notify('')
    if (!id) showTrace(undefined)
    try {
      const result = await request<Overview>('/overview?' + next, controller.signal)
      if (!valid()) return
      show(result)
      if (id) {
        const resultTrace = await request<Trace>(
          '/traces/' + encodeURIComponent(id),
          controller.signal,
        )
        if (valid() && selectedRef.current === id) showTrace(resultTrace)
      }
    } catch (e) {
      if (!valid()) return
      if (e instanceof ApiError && e.status < 500) show(undefined)
      else show((previous) => previous && { ...previous, case_traces: [] })
      showTrace(undefined)
      select(undefined)
      if (e instanceof ApiError && [401, 403].includes(e.status)) lostRef.current()
      notify(
        e instanceof ApiError && e.status < 500
          ? e.message
          : 'Mất kết nối. Các tổng còn hiển thị là số liệu cũ, hãy kiểm tra thời điểm cập nhật.',
      )
    } finally {
      if (valid()) lock(false)
    }
  }
  useEffect(() => {
    clear()
    void load(query, undefined)
    const changed = () => clear()
    const visibility = () => {
      if (document.hidden) clear()
      else void load(query, undefined)
    }
    const focus = () => {
      if (!document.hidden) void load(query)
    }
    const channel = new BroadcastChannel('vetra-session')
    channel.onmessage = changed
    const timer = window.setInterval(() => {
      if (!document.hidden) void load(query)
    }, 15000)
    window.addEventListener('pagehide', changed)
    window.addEventListener('focus', focus)
    document.addEventListener('visibilitychange', visibility)
    return () => {
      clear()
      channel.close()
      clearInterval(timer)
      window.removeEventListener('pagehide', changed)
      window.removeEventListener('focus', focus)
      document.removeEventListener('visibilitychange', visibility)
    }
  }, [query, user.id, user.csrf_token])
  useEffect(() => {
    if (selected) detail.current?.showModal()
    else detail.current?.close()
  }, [selected])
  function submit(e: FormEvent<HTMLFormElement>) {
    selectedRef.current = undefined
    e.preventDefault()
    const params = new URLSearchParams()
    new FormData(e.currentTarget).forEach((value, key) => {
      if (value)
        params.set(
          key,
          ['from', 'before'].includes(key) ? new Date(String(value)).toISOString() : String(value),
        )
    })
    select(undefined)
    show(undefined)
    filter(params.toString())
    if (params.toString() === query) void load(query, undefined)
  }
  function inspect(id: string) {
    showTrace(undefined)
    selectedRef.current = id
    select(id)
    void load(query, id)
  }
  return (
    <section className="ops-monitor" aria-label="Giám sát dịch vụ" aria-busy={busy}>
      <div className="row">
        <h1>Sức khỏe dịch vụ</h1>
        <button className="secondary" disabled={busy} onClick={() => void load()}>
          Cập nhật số đo
        </button>
      </div>
      <p>Chỉ số của hồ sơ còn thời hạn trong tổ chức. Ca mẫu và ca thực được theo dõi riêng.</p>
      <InferenceReadiness user={user} operator lost={lost} />
      <form className="ops-filters" onSubmit={submit}>
        <label>
          Nguồn dữ liệu
          <select name="synthetic" aria-label="Nguồn dữ liệu" defaultValue="true">
            <option value="true">Ca mẫu</option>
            <option value="false">Ca thực</option>
          </select>
        </label>
        <label>
          Thiết bị
          <select name="device" aria-label="Thiết bị" defaultValue="">
            <option value="">Tất cả thiết bị</option>
            <option value="cpu">CPU</option>
            <option value="cuda">GPU CUDA</option>
            <option value="unknown">Chưa xác định</option>
          </select>
        </label>
        <label>
          Số worker
          <input name="workers" type="number" min="1" max="64" />
        </label>
        <label>
          Gói mô hình
          <input name="model_id" placeholder="UUID gói mô hình" />
        </label>
        <label>
          Từ thời điểm
          <input name="from" type="datetime-local" />
        </label>
        <label>
          Trước thời điểm
          <input name="before" type="datetime-local" />
        </label>
        <label>
          Luồng trong danh sách
          <select name="protocol" disabled={!!data && !data.vee}>
            <option value="">Mọi luồng</option>
            <option value="V2">Vee V2</option>
            <option value="LEGACY">Xác minh cũ</option>
            <option value="NONE">Chưa mở phiên</option>
          </select>
        </label>
        <label>
          Trạng thái phiên Vee
          <select name="vee_state" disabled={!!data && !data.vee}>
            <option value="">Mọi trạng thái</option>
            <option value="ACTIVE">Đang mở</option>
            <option value="STOPPED">Dừng hỏi</option>
            <option value="FINALIZED">Đã chốt</option>
          </select>
        </label>
        <button className="primary" disabled={busy}>
          Áp dụng bộ lọc
        </button>
      </form>
      {message && <p role="alert">{message}</p>}
      {!data ? (
        <p role="status">{busy ? 'Đang đọc số đo…' : 'Chưa đọc được báo cáo.'}</p>
      ) : (
        <>
          <div className="ops-meta">
            <strong>{data.window.synthetic ? 'Ca mẫu' : 'Ca thực'}</strong>
            <span>Quan sát · {date(data.as_of)}</span>
            <span>Cập nhật · {date(data.generated_at)}</span>
          </div>
          <p>
            Cửa sổ {date(data.window.from)} đến trước {date(data.window.before)}.
          </p>
          {data.partial && (
            <div className="ops-warning" role="status">
              Báo cáo chưa đầy đủ · {data.missing_sources.map((s) => sources[s] ?? s).join(', ')}.
              Trạng thái thiếu đo không xác nhận dịch vụ đang ổn.
            </div>
          )}
          {data.vee ? (
            <VeeOverview v={data.vee} />
          ) : (
            <p className="ops-warning">
              Máy chủ chưa hỗ trợ Vee. Đang xem số đo 008 cũ. Bộ lọc luồng và phiên Vee không áp
              dụng.
            </p>
          )}
          <div className="ops-stats">
            {[
              ['cases', 'Hồ sơ'],
              ['finalizations', 'Chốt xác minh cũ'],
              ['timeout_events', 'Sự kiện timeout'],
              ['timeout_cases', 'Ca bị timeout'],
              ['attempts', 'Lượt tiếp nhận'],
              ['rejected', 'Bị từ chối trước mã'],
              ['retries', 'Lượt thử lại worker'],
              ['duplicate_deliveries', 'Sự kiện gửi lặp'],
            ].map(([key, label]) => (
              <article className="panel ops-stat" key={key}>
                <span>{label}</span>
                <strong data-metric={key}>{number(data.counts[key])}</strong>
              </article>
            ))}
          </div>
          <p>
            Xác minh cũ · Khớp thẻ {number(data.counts.kb_matches)} · Gọi EXPLAIN{' '}
            {number(data.counts.explain_calls)}. Bộ đếm chưa chốt cũ dùng toàn lứa, gồm cả hồ sơ
            Vee.
          </p>
          <div className="ops-sources">
            {Object.entries(data.services).map(([key, service]) => (
              <article className="panel block" key={key}>
                <h2>{sources[key]}</h2>
                <strong>
                  {service.state === 'ALIVE'
                    ? 'Có heartbeat'
                    : service.state === 'STALE'
                      ? 'Heartbeat đã cũ'
                      : 'Chưa có heartbeat'}
                </strong>
                <p>
                  {date(service.observed_at)} · {service.live_instances}/
                  {service.expected_instances} tiến trình được quan sát
                </p>
              </article>
            ))}
          </div>
          <section className="panel block">
            <h2>Độ trễ</h2>
            <p>
              Mỗi giai đoạn có mẫu số riêng. Chỉ tính ca hoàn tất; không dùng thời gian timeout làm
              độ trễ thành công.
            </p>
            <div className="ops-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Giai đoạn</th>
                    <th>n</th>
                    <th>P50 (ms)</th>
                    <th>P95 (ms)</th>
                    <th>Thiếu</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(data.latency).map(([phase, value]) => (
                    <tr key={phase}>
                      <th>
                        {
                          (
                            {
                              wait: 'Chờ xử lý',
                              process: 'Xử lý',
                              total: 'Từ nhận đến hoàn tất',
                            } as Record<string, string>
                          )[phase]
                        }
                      </th>
                      <td>{value.n}</td>
                      <td>{number(value.p50_ms)}</td>
                      <td>{number(value.p95_ms)}</td>
                      <td>{value.missing}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
          <section className="panel block">
            <h2>Độ phủ tín hiệu</h2>
            <div className="ops-sources">
              {Object.entries(data.coverage).map(([key, channel]) => (
                <article key={key}>
                  <h3>
                    {
                      (
                        { visual: 'Hình', audio: 'Tiếng', sync: 'Đồng bộ' } as Record<
                          string,
                          string
                        >
                      )[key]
                    }
                  </h3>
                  <strong>
                    {channel.ratio == null ? 'Chưa có quan sát' : number(channel.ratio * 100) + '%'}
                  </strong>
                  <p>
                    {channel.usable}/{channel.observed} ca dùng được · {channel.unobserved} ca chưa
                    quan sát
                  </p>
                </article>
              ))}
            </div>
          </section>
          <section className="panel block">
            <h2>Gói và tài nguyên</h2>
            <p>Hiện hành · {data.current_model?.model_version ?? 'Chưa cấu hình'}</p>
            <p>Ứng viên · {data.candidate_model?.model_version ?? 'Chưa cấu hình'}</p>
            {data.groups.map((group, i) => (
              <article className="ops-group" key={i}>
                <strong>
                  {group.environment === 'fixture'
                    ? 'Mẫu tổng hợp'
                    : group.environment === 'inference-test'
                      ? 'Kiểm thử dựng'
                      : group.environment === 'research'
                        ? 'Nghiên cứu'
                        : group.environment === 'production'
                          ? 'Nguồn thực'
                          : 'Chưa xác định nguồn'}{' '}
                  · {group.device.toUpperCase()} · {group.workers} worker
                </strong>
                <p>Gói · {group.model_id ?? 'Chưa gắn gói'}</p>
                <p>
                  {group.ram_reason === 'JOB_COMMIT'
                    ? 'Bộ nhớ cam kết đỉnh của job'
                    : group.ram_reason === 'MIXED_MEASUREMENTS'
                      ? 'Bộ nhớ đỉnh · nhiều cách đo'
                      : 'RAM đỉnh tiến trình'}
                  {' · '}
                  {memory(group.ram_peak_bytes)}
                </p>
                <p>
                  VRAM ·{' '}
                  {group.vram_reason === 'CPU_ONLY' ? 'Đo trên CPU' : memory(group.vram_peak_bytes)}
                </p>
                <p>
                  Thành công n={group.latency.total.n} · P95 tổng{' '}
                  {number(group.latency.total.p95_ms)} ms
                </p>
              </article>
            ))}
            {!data.groups.length && <p>Chưa có mẫu tài nguyên hợp lệ.</p>}
          </section>
          <section className="panel block">
            <h2 id="vee-cases" tabIndex={-1}>
              Truy vết hồ sơ
            </h2>
            <p>Lọc luồng và trạng thái phiên chỉ thay đổi danh sách bên dưới.</p>
            <label className="setting">
              <input
                type="checkbox"
                checked={onlyTimeout}
                onChange={(e) => timeout(e.target.checked)}
              />
              Chỉ ca có timeout
            </label>
            {data.case_traces
              .filter((c) => !onlyTimeout || c.has_timeout)
              .map((c) => (
                <button
                  className="ops-case"
                  key={c.case_ref}
                  onClick={() => inspect(c.trace_id)}
                  disabled={busy}
                >
                  <strong>{c.case_ref.slice(0, 8)}</strong>
                  <span>{date(c.opened_at)}</span>
                  {c.protocol && (
                    <span>
                      {c.protocol === 'V2'
                        ? 'Vee V2 · ' + states[c.vee_state!]
                        : c.protocol === 'NONE'
                          ? 'Chưa mở phiên'
                          : 'Xác minh cũ'}
                    </span>
                  )}
                  <span>{c.has_timeout ? 'Có timeout' : 'Mở trace'} →</span>
                </button>
              ))}
            {data.case_traces_truncated && (
              <p>Đang hiển thị 20 ca đầu, ưu tiên ca có timeout. Thu hẹp bộ lọc để xem tiếp.</p>
            )}
            <form
              className="ops-lookup"
              onSubmit={(e) => {
                e.preventDefault()
                inspect(String(new FormData(e.currentTarget).get('trace')).trim())
              }}
            >
              <label>
                Mã trace
                <input name="trace" required maxLength={36} />
              </label>
              <button className="secondary" disabled={busy}>
                Tra mã trace
              </button>
            </form>
          </section>
        </>
      )}
      <dialog
        className="ops-detail"
        ref={detail}
        onCancel={() => {
          select(undefined)
          selectedRef.current = undefined
          showTrace(undefined)
        }}
      >
        <div className="row">
          <h2>Trace vận hành</h2>
          <button
            className="secondary"
            onClick={() => {
              select(undefined)
              selectedRef.current = undefined
              showTrace(undefined)
            }}
          >
            Đóng trace
          </button>
        </div>
        {!trace ? (
          <p>Đang kiểm tra quyền và tải trace…</p>
        ) : (
          <>
            {trace.vee && <VeeHeader v={trace.vee} trace={trace} />}
            <div className="ops-identifiers">
              <p>
                {trace.synthetic ? 'Ca mẫu' : 'Ca thực'} · {trace.case_ref ?? 'Chưa cấp mã hồ sơ'}
              </p>
              <p>Mã trace · {trace.trace_id}</p>
              <p>Gói đã ghim · {trace.pins?.model_id ?? 'Chưa gắn gói'}</p>
              <p>
                Hiệu chuẩn · {trace.pins?.calibration_id ?? 'Chưa có'} · Chính sách{' '}
                {trace.pins?.policy_id ?? 'Chưa áp dụng'}
              </p>
              <p>
                Quan sát · {date(trace.as_of)} {trace.partial ? '· Chưa đầy đủ' : ''}
              </p>
            </div>
            {!!trace.missing_sources.length && (
              <p className="ops-warning">Thiếu nguồn · {trace.missing_sources.join(', ')}</p>
            )}
            <ol className={trace.vee ? 'vee-timeline' : ''}>
              {trace.events.map((event) =>
                event.stage === 'VEE' ? (
                  <VeeRow key={event.event_id} event={event as typeof event & Step} />
                ) : (
                  <li key={event.event_id} className="ops-system-event">
                    <strong>
                      {stages[event.stage]} · {kinds[event.kind]}
                    </strong>
                    <p>
                      {date(event.observed_at)}
                      {event.duration_ms != null ? ' · ' + number(event.duration_ms) + ' ms' : ''}
                    </p>
                  </li>
                ),
              )}
            </ol>
            {trace.truncated && <p>Đang hiển thị 200 sự kiện đầu.</p>}
          </>
        )}
      </dialog>
    </section>
  )
}
