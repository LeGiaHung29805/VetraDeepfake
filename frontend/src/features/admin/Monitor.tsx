import { useState, useEffect, useRef } from 'react'
import { ArrowRight, Activity, ShieldAlert, Clock, ChevronRight, RefreshCw } from 'lucide-react'
import type { Person } from '../accounts/accounts'
import type { Session } from '../../shared/context'
import type { Desk } from './Knowledge'
import { Investigation, currentCheck, type ChangeReview } from './Investigation'
import './monitor.css'

const stamp = (d: Date) =>
  d.toLocaleString('vi-VN', {
    hour: '2-digit',
    minute: '2-digit',
    day: '2-digit',
    month: '2-digit',
  })
const risk = (x: Session) =>
  x.phase === 'done' ? (x.traces.at(-1)?.decision ?? 'Chưa đủ dữ kiện') : 'Đang mở'
const short = (x: Session) => x.id.slice(0, 8)
const failure = (x: Session) => x.traces.some((t) => t.method.includes('TIMEOUT'))
const levels = ['Cao', 'Trung bình', 'Thấp', 'Chưa đủ dữ kiện', 'Đang mở']
function Risk({ item }: { item: Session }) {
  return <span className={'level level-' + levels.indexOf(risk(item))}>{risk(item)}</span>
}
function Avatar({ person }: { person: Person }) {
  return (
    <span className="who">
      <i aria-hidden="true">
        {person.name
          .split(/\s+/)
          .map((w) => w[0])
          .slice(0, 2)
          .join('')
          .toUpperCase()}
      </i>
      <span>
        <b>{person.name}</b>
        <small>{person.id === 'guest' ? 'Không đăng nhập' : '@' + person.handle}</small>
      </span>
    </span>
  )
}
export function Monitor({
  specialist,
  change,
  people,
  items,
  desk,
  directory,
  owner,
  navigate,
}: {
  specialist: boolean
  change: ChangeReview
  people: Person[]
  items: Session[]
  desk: Desk
  directory: boolean
  owner: string
  navigate: (id: string) => void
}) {
  const [query, search] = useState(''),
    [level, select] = useState(''),
    [hours, period] = useState(0),
    [filter, setFilter] = useState(owner)
  const [selectedId, view] = useState<string>(),
    [limit, more] = useState(8)
  const [pane, setPane] = useState('Hồ sơ phân tích')
  const selected = items.find((x) => x.id === selectedId)
  const detail = useRef<HTMLDialogElement>(null)
  const [now, refresh] = useState(() => new Date())
  useEffect(() => {
    const timer = setInterval(() => refresh(new Date()), 30000)
    return () => clearInterval(timer)
  }, [])
  useEffect(() => {
    if (selected && !detail.current?.open) detail.current?.showModal()
  }, [selected])
  const find = (id: string) => people.find((p) => p.id === id)!
  const matches = (...terms: string[]) =>
    terms.join(' ').toLowerCase().includes(query.trim().toLowerCase())
  const all = items.filter(
    (x) =>
      (!specialist || ['pending', 'assigned', 'closed'].includes(currentCheck(x)?.state ?? '')) &&
      (!hours || +now - +x.time <= hours * 3600000),
  )
  const riskCount = all.filter((x) => risk(x) === 'Cao').length
  const failures = all.filter(failure)
  const rows = all.filter((x) => {
    const u = find(x.owner)
    return (
      (!filter || filter === x.owner) &&
      (!level || (level === 'Lỗi diễn giải' ? failure(x) : risk(x) === level)) &&
      matches(x.id, x.scenario.title, x.scenario.id, u.handle, u.name, u.id)
    )
  })
  const accounts = people.filter((p) => p.id !== 'guest' && matches(p.name, p.handle, p.id))
  function clear() {
    search('')
    select('')
    setFilter('')
    period(0)
    more(8)
  }
  function show(list: string) {
    setFilter('')
    search('')
    more(8)
    select(list)
    setPane('Hồ sơ phân tích')
  }
  const reviewed = all.filter((x) => x.phase === 'done').length
  const stats = [
    { name: 'Tổng hồ sơ', n: all.length, icon: Activity, value: '' },
    { name: 'Rủi ro cao', n: riskCount, icon: ShieldAlert, value: 'Cao' },
    { name: 'Chưa chốt', n: all.length - reviewed, icon: Clock, value: 'Đang mở' },
    { name: 'Lỗi diễn giải', n: failures.length, icon: RefreshCw, value: 'Lỗi diễn giải' },
  ]
  return (
    <section className="monitor">
      {directory ? (
        <div className="panel block">
          <div className="row">
            <h2>Danh sách người dùng · {accounts.length}</h2>
            <input
              type="search"
              aria-label="Tìm người dùng"
              placeholder="Tên, tài khoản hoặc mã"
              value={query}
              onChange={(e) => search(e.target.value)}
            />
          </div>
          <p>
            Chọn một người để xem các hồ sơ họ đã mở. Ca của khách được nhóm riêng trong giám sát.
          </p>
          <div className="mon-row directory labels">
            <span>Người dùng</span>
            <span>Ngày tạo</span>
            <span>Đã chốt / tổng</span>
            <span>Hoạt động gần nhất</span>
            <span />
          </div>
          {accounts.map((p) => {
            const list = items.filter((x) => x.owner === p.id)
            return (
              <button key={p.id} className="mon-row directory" onClick={() => navigate(p.id)}>
                <Avatar person={p} />
                <span>
                  {stamp(p.created)}
                  <small>
                    {p.id} · {p.demo ? 'Mẫu' : 'Đăng ký'}
                  </small>
                </span>
                <span>
                  {list.filter((x) => x.phase === 'done').length} / {list.length} ca
                </span>
                <span>{list.length ? stamp(list[0].time) : 'Chưa có hồ sơ'}</span>
                <ChevronRight />
              </button>
            )
          })}
          {!accounts.length && <p role="status">Không tìm thấy người dùng.</p>}
        </div>
      ) : (
        <>
          {!specialist && (
            <>
              <div className="row mon-head">
                <div className="filters">
                  {['Hồ sơ phân tích', 'Sức khỏe dịch vụ'].map((t) => (
                    <button key={t} aria-pressed={pane === t} onClick={() => setPane(t)}>
                      {t}
                    </button>
                  ))}
                </div>
                <select
                  aria-label="Khoảng giám sát"
                  value={hours}
                  onChange={(e) => period(+e.target.value)}
                >
                  {[0, 1, 6, 24].map((h) => (
                    <option key={h} value={h}>
                      {h ? h + ' giờ qua' : 'Toàn bộ phiên'}
                    </option>
                  ))}
                </select>
              </div>
              <div className="metrics">
                {stats.map(({ name, n, icon: Icon, value }) => (
                  <button
                    key={name}
                    className="panel"
                    onClick={() => {
                      setFilter('')
                      search('')
                      select(value)
                      setPane('Hồ sơ phân tích')
                    }}
                  >
                    <Icon />
                    <span>{name}</span>
                    <b>{n}</b>
                  </button>
                ))}
              </div>
            </>
          )}
          {pane === 'Hồ sơ phân tích' ? (
            <div className="panel block">
              <div className="row">
                <h2>{specialist ? 'Yêu cầu kiểm tra của người dùng' : 'Ca của người dùng'}</h2>
                <small aria-live="polite">{rows.length} kết quả · Mới nhất trước</small>
              </div>
              <div className="mon-tools">
                <input
                  type="search"
                  value={query}
                  placeholder="Tìm mã hồ sơ, tình huống, tên…"
                  aria-label="Tìm hồ sơ"
                  onChange={(e) => search(e.target.value)}
                />
                <select
                  aria-label="Lọc người dùng"
                  value={filter}
                  onChange={(e) => setFilter(e.target.value)}
                >
                  <option value="">Mọi người dùng</option>
                  {people.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name} · {p.id}
                    </option>
                  ))}
                </select>
                <select
                  aria-label="Lọc kết quả"
                  value={level}
                  onChange={(e) => select(e.target.value)}
                >
                  <option value="">Mọi kết quả</option>
                  {[...levels, 'Lỗi diễn giải'].map((l) => (
                    <option key={l}>{l}</option>
                  ))}
                </select>
                <button className="link" onClick={clear}>
                  Xóa lọc
                </button>
              </div>
              <div className="mon-row labels">
                <span>Người dùng</span>
                <span>Tình huống</span>
                <span>Mở lúc</span>
                <span>Rủi ro hành động</span>
                <span />
              </div>
              {rows.slice(0, limit).map((x) => (
                <button className="mon-row" key={x.id} onClick={() => view(x.id)}>
                  <Avatar person={find(x.owner)} />
                  <span>
                    {x.scenario.title}
                    {specialist && (
                      <small>
                        {currentCheck(x)?.state === 'pending'
                          ? 'Chờ tiếp nhận'
                          : currentCheck(x)?.state === 'assigned'
                            ? 'Đang kiểm tra'
                            : 'Đã phản hồi'}
                      </small>
                    )}
                    <small>
                      #{short(x)}
                      {failure(x) ? ' · Dự phòng' : ''}
                    </small>
                  </span>
                  <span>
                    {stamp(x.time)}
                    <small>
                      {x.model} · R{x.version}
                    </small>
                  </span>
                  <Risk item={x} />
                  <ChevronRight />
                </button>
              ))}
              {!rows.length && (
                <p role="status">
                  Không có hồ sơ phù hợp. Hãy thử xóa lọc hoặc đổi khoảng thời gian.
                </p>
              )}
              {rows.length > limit && (
                <button className="link" onClick={() => more(limit + 8)}>
                  Xem thêm {Math.min(8, rows.length - limit)} hồ sơ
                </button>
              )}
            </div>
          ) : (
            <Health
              all={all}
              desk={desk}
              now={now}
              refresh={() => refresh(new Date())}
              errors={() => show('Lỗi diễn giải')}
            />
          )}
          <dialog
            className="investigation"
            ref={detail}
            aria-labelledby="case-id"
            onClose={() => view(undefined)}
          >
            {selected && (
              <>
                <div className="row">
                  <span className="badge">Hồ sơ #{short(selected)}</span>
                  <button className="link" onClick={() => detail.current?.close()}>
                    Đóng
                  </button>
                </div>
                <h2 id="case-id">{selected.scenario.title}</h2>
                <div className="row">
                  <Avatar person={find(selected.owner)} />
                  <Risk item={selected} />
                </div>
                <Investigation item={selected} specialist={specialist} change={change}>
                  <ol className="journey">
                    <li>
                      <b>Tiếp nhận · {stamp(selected.time)}</b>
                      <p>
                        Ca {selected.scenario.id} ·{' '}
                        {selected.sample ? 'Mẫu có sẵn' : 'Mở trong tab'} · {selected.model} / R
                        {selected.version}
                      </p>
                    </li>
                    <li>
                      <b>Phân tích ban đầu</b>
                      <p>
                        {selected.scenario.score === null
                          ? 'Chưa đủ hình và tiếng'
                          : 'P1 mẫu · ' +
                            selected.scenario.score.toLocaleString('vi-VN') +
                            ' · Điểm kỹ thuật độc lập với rủi ro hành động.'}
                      </p>
                    </li>
                    <li>
                      <b>Đối thoại</b>
                      <p>
                        {selected.answers.filter((a) => a.value !== 'Bỏ qua').length} phản hồi ·{' '}
                        {selected.answers.filter((a) => a.value === 'Bỏ qua').length} bỏ qua ·{' '}
                        {selected.feedback.length} góp ý{selected.stopped ? ' · Đã dừng hỏi' : ''}
                      </p>
                    </li>
                    <li>
                      <b>Nhật ký quyết định</b>
                      {selected.traces.map((t, i) => (
                        <p key={i}>
                          Lần {i + 1} · {t.at} · {t.decision}
                          <br />
                          {t.method} · {t.calls} lượt diễn giải {t.card ? '· ' + t.card : ''}
                        </p>
                      ))}
                      {selected.phase !== 'done' && <p>Chờ người dùng chốt kết quả.</p>}
                    </li>
                  </ol>
                  {selected.phase === 'done' && (
                    <p>
                      <b>Khuyến cáo theo tình huống</b>
                      <br />
                      {selected.recommendation ?? selected.scenario.reason}
                    </p>
                  )}
                  {selected.telemetry && (
                    <small>
                      Dịch vụ mẫu · {selected.telemetry.ms} ms · {selected.telemetry.retries} lần
                      thử lại · {selected.telemetry.duplicates} lượt trùng
                    </small>
                  )}
                  <small>
                    Chỉ hiển thị tóm tắt. Không hiển thị tệp riêng, lời thoại hoặc câu trả lời cá
                    nhân.
                  </small>
                </Investigation>
              </>
            )}
          </dialog>
        </>
      )}
    </section>
  )
}
function Health({
  all,
  desk,
  now,
  refresh,
  errors,
}: {
  all: Session[]
  desk: Desk
  now: Date
  refresh: () => void
  errors: () => void
}) {
  const traces = all.flatMap((x) => x.traces)
  const attempts = traces.reduce((n, t) => n + t.calls, 0)
  const timeouts = traces.filter((t) => t.method.includes('TIMEOUT')).length
  const available = all.filter((x) => x.scenario.score !== null).length
  const events = all.flatMap((x) => (x.telemetry ? [x.telemetry] : []))
  const durations = events.map((e) => e.ms).sort((a, b) => a - b)
  const p95 = durations[Math.ceil(durations.length * 0.95) - 1]
  const [partial, setPartial] = useState(false)
  const [down, setDown] = useState(false)
  const [last, freeze] = useState(now)
  const services = [
    ['Xử lý video', down ? 'Tạm dừng' : 'Sẵn sàng'],
    ['Kho tri thức', 'R' + desk.data.version],
    ['Diễn giải', desk.data.timeout ? 'Hết thời gian' : 'Sẵn sàng'],
  ]
  return (
    <section className="panel block health">
      <div className="row">
        <h2>Trạng thái dịch vụ mẫu</h2>
        <button className="link" disabled={partial} onClick={refresh}>
          <RefreshCw />
          Làm mới
        </button>
      </div>
      <p role="status">
        {partial ? 'Thiếu dữ liệu · Lần cuối' : 'Cập nhật'}{' '}
        {(partial ? last : now).toLocaleTimeString('vi-VN')} · Trình duyệt · Tự làm mới 30 giây
      </p>
      <div className="services">
        {services.map(([label, value]) => (
          <div key={label}>
            <b>{label}</b>
            <p>{partial ? 'Chưa rõ' : value}</p>
          </div>
        ))}
      </div>
      {!partial && events.length > 0 && (
        <div className="performance">
          <h3>Độ trễ xử lý · P95 {p95} ms</h3>
          <p>
            {events.length} / {all.length} hồ sơ có số liệu mô phỏng · Cũ nhất bên trái
          </p>
          <div className="latency" aria-hidden="true">
            {events
              .slice()
              .reverse()
              .map((e, i) => (
                <i
                  key={i}
                  title={e.ms + ' ms'}
                  style={{
                    height: (e.ms / Math.max(...durations)) * 100 + '%',
                    background: e.retries ? '#b65829' : '#16826d',
                  }}
                />
              ))}
          </div>
          <p>
            Hình {events.filter((e) => e.image).length}/{events.length} · Tiếng{' '}
            {events.filter((e) => e.audio).length}/{events.length} · Thử lại{' '}
            {events.reduce((n, e) => n + e.retries, 0)} · Trùng{' '}
            {events.reduce((n, e) => n + e.duplicates, 0)}
          </p>
          <details>
            <summary>Đọc số liệu mẫu</summary>
            <p>
              Độ trễ theo thứ tự thời gian (ms) ·{' '}
              {events
                .slice()
                .reverse()
                .map((e) => e.ms)
                .join(', ')}
              . P95 lấy mốc phân vị 95 theo thứ hạng làm tròn lên. Chỉ hồ sơ dựng sẵn có thời gian
              xử lý giả lập.
            </p>
          </details>
        </div>
      )}
      {!partial && !events.length && <p>Chưa có số liệu độ trễ cho khoảng này.</p>}
      <div className="service-notes">
        <label className="setting">
          <input
            type="checkbox"
            checked={partial}
            onChange={(e) => {
              freeze(now)
              setPartial(e.target.checked)
            }}
          />
          Mô phỏng mất giám sát
        </label>
        <label className="setting">
          <input type="checkbox" checked={down} onChange={(e) => setDown(e.target.checked)} />
          Diễn tập dừng bộ xử lý
        </label>
      </div>
      {down && (
        <p role="alert">
          Bộ xử lý mẫu đang dừng. Diễn tập tại màn hình này, không tác động đến ca của người dùng.{' '}
          <button className="link" onClick={() => setDown(false)}>
            Thử khởi động lại
          </button>
        </p>
      )}
      <h3>Hoạt động theo hồ sơ trong khoảng đã chọn</h3>
      <p>
        {available} / {all.length} có điểm kỹ thuật mẫu · {traces.length} lần chốt · {attempts} lần
        gọi diễn giải · {timeouts} lần hết thời gian
      </p>
      {timeouts > 0 && (
        <button className="link" onClick={errors}>
          Xem các ca dùng dự phòng <ArrowRight />
        </button>
      )}
      <p>
        Gói phục vụ {desk.data.model} · Gói đối chiếu {desk.data.model === 'M4' ? 'M3' : 'M4'} ·
        Chưa có phép đo độ trễ hay nhãn kiểm định.
      </p>
      <div className="actions">
        <button className="secondary" onClick={() => desk.open('Mô hình')}>
          So sánh mô hình
        </button>
        <button className="link" onClick={() => desk.open('Phiên và AgentOps')}>
          Xem phiên và lỗi
        </button>
      </div>
    </section>
  )
}
