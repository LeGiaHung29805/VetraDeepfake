import { useState, type Dispatch, type SetStateAction } from 'react'
import {
  LayoutDashboard,
  Users,
  MonitorDot,
  Activity,
  BookOpen,
  ChartNoAxesCombined,
  Database,
  FileJson,
  History,
  MessageCircle,
  PackageCheck,
  ScanFace,
  ArrowLeft,
} from 'lucide-react'
import { Logo } from '../../app/Art'
import { ReportImport, type Report } from '../report-import/ReportImport'
import { Results } from '../results/Results'
import { FaceLab } from '../evidence/FaceLab'
import { Knowledge, Sources, Releases, type Desk } from './Knowledge'
import { Models } from './Models'
import { scanSource, type Advice, type Session } from '../../shared/context'
import type { ChangeReview } from './Investigation'
import { Monitor } from './Monitor'
import type { Person } from '../accounts/accounts'
import './admin.css'
const links = [
  ['Tổng quan', LayoutDashboard],
  ['Phân tích video', ScanFace],
  ['Báo cáo kỹ thuật', FileJson],
  ['Kho tri thức', BookOpen],
  ['Nguồn thu thập', Database],
  ['Phát hành', PackageCheck],
  ['Phản hồi', MessageCircle],
  ['Giám sát hệ thống', MonitorDot],
  ['Người dùng', Users],
  ['Phiên và AgentOps', Activity],
  ['Mô hình', ChartNoAxesCombined],
  ['Nhật ký', History],
  ['Kiểm tra hồ sơ', ScanFace],
] as const
const roles: Record<string, string> = {
  'Kiểm tra hồ sơ': 'Chuyên viên',
  'Kho tri thức': 'Kiểm duyệt',
  'Nguồn thu thập': 'Biên tập',
  'Phát hành': 'Xuất bản',
  'Phản hồi': 'Kiểm duyệt',
}
function Ops({ items, desk }: { items: Session[]; desk: Desk }) {
  const [query, search] = useState('')
  const traces = items.flatMap((x) =>
    x.traces.map((t, i) => ({
      ...t,
      session: x.id.slice(0, 8),
      case: x.scenario.id,
      p1: x.scenario.score,
      revision: i + 1,
      model: x.model,
      release: x.version,
    })),
  )
  function matches(t: (typeof traces)[number]) {
    return [t.session, t.case, t.card ?? ''].some((v) =>
      v.toLowerCase().includes(query.trim().toLowerCase()),
    )
  }
  return (
    <section className="panel block">
      <h2>Nhật ký quyết định</h2>
      <p>
        {items.length} hồ sơ · {traces.length} lượt chốt ·{' '}
        {traces.filter((t) => t.method === 'MATCH').length} khớp thẻ ·{' '}
        {traces.reduce((n, t) => n + t.calls, 0)} lượt diễn giải mô phỏng
      </p>
      <label className="setting">
        <input
          type="checkbox"
          disabled={desk.role !== 'Vận hành'}
          checked={desk.data.timeout}
          onChange={(e) =>
            desk.save({ timeout: e.target.checked }, 'Thay đổi mô phỏng hết thời gian')
          }
        />
        Mô phỏng hết thời gian chờ
      </label>
      <p>
        Tối đa một lần diễn giải mỗi hồ sơ, kể cả khi hết thời gian. Không có cuộc gọi dịch vụ thật.
      </p>
      <label>
        Tra cứu theo mã phiên, ca hoặc thẻ
        <input
          type="search"
          value={query}
          placeholder="Ví dụ K05"
          onChange={(e) => search(e.target.value)}
        />
      </label>
      {traces.length ? (
        <>
          <a
            className="link"
            download="vet-trace.json"
            href={
              'data:application/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(traces))
            }
          >
            Xuất trace
          </a>
          {!traces.some(matches) && <p role="status">Không có lượt chốt phù hợp.</p>}
          {traces
            .filter(matches)
            .reverse()
            .map((t) => (
              <details className="line" key={t.session + t.revision}>
                <summary>
                  {t.at} · Ca {t.case} · R{t.release} · {t.method}
                </summary>
                <p>
                  {t.session} / v{t.revision} · Gói {t.model} · P1 mẫu {t.p1 ?? 'Chưa đủ tín hiệu'}{' '}
                  · Câu hỏi {t.questions}/3 · Thẻ {t.card ?? '—'} · {t.decision} · Lượt gọi{' '}
                  {t.calls}
                </p>
              </details>
            ))}
        </>
      ) : (
        <p>Chưa có lượt chốt. Hãy mở một tình huống và chọn Xem kết quả.</p>
      )}
    </section>
  )
}
export default function Admin({
  changeReview,
  advice: data,
  update,
  items,
  back,
  people,
  logout,
}: {
  changeReview: ChangeReview
  people: Person[]
  logout: () => void
  advice: Advice
  update: Dispatch<SetStateAction<Advice>>
  items: Session[]
  back: string
}) {
  const [tab, setTab] = useState<string>('Tổng quan'),
    [role, setRole] = useState('Vận hành')
  const [report, setReport] = useState<Report>()
  const [notice, setNotice] = useState('')
  const [locked, lock] = useState(false)
  const [owner, selectOwner] = useState('')
  function open(t: string) {
    selectOwner('')
    setTab(t)
    if (!locked) setRole(roles[t] ?? 'Vận hành')
    setNotice('')
    requestAnimationFrame(() =>
      document.querySelector<HTMLElement>('.desk h1')?.focus({ preventScroll: true }),
    )
    window.scrollTo(0, 0)
  }
  function save(patch: Partial<Advice>, message: string) {
    update((prev) => ({
      ...prev,
      ...patch,
      log: [new Date().toLocaleTimeString('vi-VN') + ' · ' + role + ' · ' + message, ...prev.log],
    }))
    setNotice(message)
  }
  const desk = { data, role, open, save }
  const topics = new Map<string, number>()
  for (const x of items)
    if (x.phase === 'done' && x.shareTopic)
      topics.set(x.scenario.id, (topics.get(x.scenario.id) ?? 0) + 1)
  const feedback = items.flatMap((x) => x.feedback.map((f, i) => ({ ...f, key: x.id + '-' + i })))
  return (
    <div className="console">
      <aside className="side">
        <div className="console-logo">
          <Logo />
          Vệt <small>Quản trị</small>
        </div>
        <div className="desk-nav" role="navigation" aria-label="Các mục quản trị">
          {links.map(([name, Icon], i) => (
            <div key={name}>
              {[1, 3, 7].includes(i) && (
                <h3>{i === 1 ? 'Bằng chứng' : i === 3 ? 'Biên tập' : 'Vận hành'}</h3>
              )}
              <button aria-label={name} onClick={() => open(name)} aria-current={tab === name ? 'page' : undefined}>
                <Icon />
                <span>{name}</span>
                {i === 6 && feedback.length > 0 && <small>{feedback.length}</small>}
              </button>
            </div>
          ))}
        </div>
        <select
          className="mobile-section"
          aria-label="Chuyển mục quản trị"
          value={tab}
          onChange={(e) => open(e.target.value)}
        >
          {links.map(([t]) => (
            <option key={t}>{t}</option>
          ))}
        </select>
        <button className="link admin-signout" onClick={logout}>
          Đăng xuất quản trị
        </button>
        <a className="link" href={'#' + back}>
          <ArrowLeft />
          Về Vệt
        </a>
      </aside>
      <main className="desk">
        <div className="row console-title">
          <h1 tabIndex={-1}>{tab}</h1>
          <div className="role">
            <span className="badge">
              Mô phỏng · R{data.version} / {data.model}
            </span>
            <select
              aria-label="Vai trò mô phỏng"
              value={role}
              onChange={(e) => {
                setRole(e.target.value)
                setNotice('')
              }}
            >
              {['Biên tập', 'Kiểm duyệt', 'Xuất bản', 'Vận hành', 'Chuyên viên'].map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
            <label className="pin-role">
              <input type="checkbox" checked={locked} onChange={(e) => lock(e.target.checked)} />{' '}
              Giữ vai trò
            </label>
          </div>
        </div>
        <p className="desk-intro">
          <span>Dữ liệu trong tab</span>
          <span>Vai trò thử nghiệm theo từng mục</span>
          <span>Không kết nối máy chủ</span>
        </p>
        <div role="status">{notice && <p className="success">{notice}</p>}</div>
        <div key={tab + role}>
          {(locked ||
            [
              'Kiểm tra hồ sơ',
              'Giám sát hệ thống',
              'Người dùng',
              'Phiên và AgentOps',
              'Nhật ký',
              'Báo cáo kỹ thuật',
            ].includes(tab)) &&
          tab !== 'Tổng quan' &&
          role !== (roles[tab] ?? 'Vận hành') &&
          !(tab === 'Kho tri thức' && role === 'Biên tập') ? (
            <p role="status">Chưa được cấp quyền cho mục này. Vai trò đang giữ là {role}.</p>
          ) : tab === 'Tổng quan' ? (
            <Overview items={items} desk={desk} users={people.length - 1} />
          ) : tab === 'Kiểm tra hồ sơ' || tab === 'Giám sát hệ thống' || tab === 'Người dùng' ? (
            <Monitor
              specialist={tab === 'Kiểm tra hồ sơ'}
              change={changeReview}
              items={items}
              people={people}
              desk={desk}
              directory={tab === 'Người dùng'}
              owner={owner}
              navigate={(id) => {
                open('Giám sát hệ thống')
                selectOwner(id)
              }}
            />
          ) : tab === 'Phân tích video' ? (
            <FaceLab admin />
          ) : tab === 'Báo cáo kỹ thuật' ? (
            report ? (
              <Results report={report} onBack={() => setReport(undefined)} />
            ) : (
              <div className="import">
                <ReportImport onOpen={setReport} />
              </div>
            )
          ) : tab === 'Kho tri thức' ? (
            <Knowledge {...desk} />
          ) : tab === 'Nguồn thu thập' ? (
            <Sources {...desk} scan={(id) => update((prev) => scanSource(prev, id))} />
          ) : tab === 'Phát hành' ? (
            <Releases {...desk} />
          ) : tab === 'Mô hình' ? (
            <Models {...desk} />
          ) : tab === 'Phiên và AgentOps' ? (
            <Ops items={items} desk={desk} />
          ) : tab === 'Nhật ký' ? (
            <section className="panel block">
              <h2>Nhật ký quản trị</h2>
              {data.log.length ? (
                data.log.map((l, i) => (
                  <p className="line" key={i}>
                    {l}
                  </p>
                ))
              ) : (
                <p>Chưa có thao tác quản trị.</p>
              )}
            </section>
          ) : (
            <section className="panel block">
              <h2>Chủ đề đã đồng ý chia sẻ</h2>
              <p>
                Chỉ tính một mã mỗi hồ sơ đã chốt. Cần kiểm chứng với nguồn độc lập trước khi tạo
                thẻ.
              </p>
              {topics.size ? (
                [...topics].map(([id, n]) => (
                  <p key={id}>
                    Mã chủ đề {id} · {n} hồ sơ
                  </p>
                ))
              ) : (
                <p>Chưa có mã chủ đề.</p>
              )}
              <button className="link" onClick={() => open('Kho tri thức')}>
                Đến kho tri thức →
              </button>
              <h2>Phản hồi mẫu</h2>
              <p>Chỉ dùng để rà soát. Không tự thay đổi mô hình hay phát hành hướng dẫn.</p>
              {!feedback.length && <p>Chưa có phản hồi.</p>}
              {feedback.map((f) => (
                <div key={f.key} className="line row">
                  <b>
                    {f.target} · {f.reason}
                  </b>
                  <select
                    aria-label="Xử lý phản hồi"
                    disabled={role !== 'Kiểm duyệt'}
                    value={data.reviews[f.key] ?? 'Chờ xem'}
                    onChange={(e) =>
                      save(
                        { reviews: { ...data.reviews, [f.key]: e.target.value } },
                        'Phản hồi · ' + e.target.value,
                      )
                    }
                  >
                    {['Chờ xem', 'Cần điều tra', 'Đã xử lý', 'Bỏ qua'].map((t) => (
                      <option key={t}>{t}</option>
                    ))}
                  </select>
                </div>
              ))}
            </section>
          )}
        </div>
      </main>
    </div>
  )
}

function Overview({ items, desk, users }: { items: Session[]; desk: Desk; users: number }) {
  const { data, open } = desk
  const traces = items.flatMap((x) => x.traces)
  const done = items.filter((x) => x.phase === 'done').length
  const waiting = items.reduce(
    (total, x) =>
      total +
      x.feedback.filter((_, i) => !['Đã xử lý', 'Bỏ qua'].includes(data.reviews[x.id + '-' + i]))
        .length,
    0,
  )
  const queue = data.cards.filter((c) => ['Bản nháp', 'Chờ riêng tư'].includes(c.status))
  const current = data.releases[data.version - 1] ?? []
  const counts = ['Cao', 'Trung bình', 'Thấp', 'Chưa đủ dữ kiện'].map((label) => ({
    label,
    count: items.filter((x) => x.phase === 'done' && x.traces.at(-1)?.decision === label).length,
  }))
  return (
    <div className="overview">
      <div className="metrics">
        {(
          [
            ['Hồ sơ', items.length, 'Giám sát hệ thống', Activity],
            ['Thẻ chờ duyệt', queue.length, 'Kho tri thức', BookOpen],
            ['Phản hồi mở', waiting, 'Phản hồi', MessageCircle],
            ['Người dùng', users, 'Người dùng', Users],
          ] as const
        ).map(([name, n, to, Icon]) => (
          <button className="panel" key={name} onClick={() => open(to)}>
            <Icon />
            <span>{name}</span>
            <b>{n}</b>
          </button>
        ))}
      </div>
      <div className="summary-grid">
        <section className="panel block spotlight">
          <div>
            <small>PHÒNG PHÂN TÍCH</small>
            <h2>Đối chiếu hình và tiếng</h2>
            <p>Video mẫu · 5 giây</p>
            <p>10 khung hình, 2 cửa sổ tiếng và 29 đoạn che âm.</p>
            <button className="primary" onClick={() => open('Phân tích video')}>
              <ScanFace />
              Mở phân tích
            </button>
          </div>
        </section>
        <section className="panel block">
          <h2>Rủi ro theo hồ sơ</h2>
          <p>
            {done} / {items.length} hồ sơ đã chốt · Theo kết quả gần nhất
          </p>
          {counts.map(({ label, count }) => (
            <div className="riskbar" key={label}>
              <span>{label}</span>
              <meter aria-label={label} value={count} max={done || 1} />
              <b>{count}</b>
            </div>
          ))}
          <button className="link" onClick={() => open('Giám sát hệ thống')}>
            Xem {traces.length} lượt chốt →
          </button>
        </section>
        <section className="panel block">
          <h2>Hàng chờ biên tập</h2>
          {queue.length === 0 && <p>Đã xử lý hết các thẻ.</p>}
          {queue.slice(0, 4).map((c) => (
            <div key={c.id} className="line">
              <strong>
                {c.id} · {c.title}
              </strong>
              <br />
              <small>{c.status}</small>
            </div>
          ))}
          <button className="link" onClick={() => open('Kho tri thức')}>
            Mở kho tri thức →
          </button>
        </section>
        <section className="panel block">
          <h2>Vận hành</h2>
          <button className="line row" onClick={() => open('Mô hình')}>
            Gói mô hình <b>{data.model} →</b>
          </button>
          <button className="line row" onClick={() => open('Phát hành')}>
            Bản phát hành{' '}
            <b>
              R{data.version} ·{' '}
              {
                current.filter((id) =>
                  data.cards.some((c) => c.id === id && c.status === 'Đã duyệt'),
                ).length
              }{' '}
              thẻ →
            </b>
          </button>
          <h3>Hoạt động gần đây</h3>
          {data.log.length ? (
            data.log.slice(0, 3).map((line, i) => <p key={i}>{line}</p>)
          ) : (
            <p>Chưa có thay đổi trong tab này.</p>
          )}
          <button className="link" onClick={() => open('Nhật ký')}>
            Xem nhật ký →
          </button>
        </section>
      </div>
    </div>
  )
}
