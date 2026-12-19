import { useEffect, useRef, useState, lazy, Suspense } from 'react'
import {
  ArrowRight,
  CircleHelp,
  History,
  Menu,
  ShieldCheck,
  Trash2,
  X,
  UserRound,
  AudioLines,
  Settings2,
} from 'lucide-react'
import { start, scanSource, defaults, initialAdvice, type Session } from '../shared/context'
import { FaceLab, FaceIntro } from '../features/evidence/FaceLab'
import { Preview } from '../features/submission/Preview'
import { Scenarios, type Scenario } from '../features/scenarios/Scenarios'
import { Review } from '../features/verification/Review'
import { Logo, Wave } from './Art'
import { Status } from '../shared/Status'
import { AccountPage } from '../features/accounts/AccountPage'
import { demoUsers, guest, sampleCases, type Account } from '../features/accounts/accounts'
import type { Settings } from '../shared/context'
const StaffPortal = lazy(() => import('./StaffPortal'))
const HostedApp = lazy(() => import('./HostedApp'))
const hosted = !!document.querySelector('meta[name="vetra-web"]')
const Admin = import.meta.env.DEV ? lazy(() => import('../features/admin/Admin')) : null
const nav = [
  ['kiem-tra', 'Trang chủ'],
  ['phan-tich', 'Phân tích'],
  ['mau', 'Tình huống mẫu'],
  ['lich-su', 'Lịch sử'],
]
function route() {
  if (location.hash === '#video-rieng') return 'kiem-tra'
  return location.hash.slice(1) || (hosted ? 'may-chu' : 'kiem-tra')
}
type Modal = 'help' | 'options' | 'clear' | 'remove' | 'again'
export function App() {
  return hosted ? (
    <Suspense fallback={<Status message="Đang kết nối…" />}>
      <HostedEntry />
    </Suspense>
  ) : (
    <DemoApp />
  )
}
function HostedEntry() {
  const [route, setRoute] = useState(() => location.hash.slice(1))
  const staffPath = /^\/staff\/?$/.test(location.pathname)
  const legacyStaffRoute =
    !staffPath && ['admin', 'van-hanh', 'chuyen-vien', 'tri-thuc'].includes(route)
  useEffect(() => {
    const change = () => setRoute(location.hash.slice(1))
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])
  useEffect(() => {
    if (legacyStaffRoute) location.replace('/staff/#' + route)
  }, [legacyStaffRoute, route])
  if (legacyStaffRoute) return <Status message="Đang mở cổng nhân sự…" />
  return staffPath ? <StaffPortal route={route} /> : <HostedApp />
}

function DemoApp() {
  const [page, setPage] = useState(route),
    [menu, setMenu] = useState(false),
    [records, setItems] = useState<Session[]>(sampleCases)
  const [accounts, setAccounts] = useState<Account[]>(demoUsers)
  const [owner, setOwner] = useState(guest.id)
  const [operator, authorize] = useState(false)
  const [prefs, savePrefs] = useState<Record<string, Settings>>({})
  const settings = prefs[owner] ?? defaults
  function setSettings(value: Settings) {
    savePrefs((prev) => ({ ...prev, [owner]: value }))
  }
  const person = accounts.find((a) => a.id === owner)
  const items = records.filter((x) => x.owner === owner)
  const [advice, setAdvice] = useState(initialAdvice)
  useEffect(() => {
    if (!advice.scheduled) return
    const timer = setInterval(() => setAdvice(scanSource), 30000)
    return () => clearInterval(timer)
  }, [advice.scheduled])
  const [modal, setModal] = useState<Modal>('help'),
    [target, setTarget] = useState<Session>()
  const [generation, resetPreview] = useState(0)
  const [status, filterHistory] = useState('Tất cả')
  const historyItems = items.filter(
    (x) => status === 'Tất cả' || (status === 'Đã chốt') === (x.phase === 'done'),
  )
  const [limit, setLimit] = useState(8)
  const [tag, setTag] = useState('Tất cả')
  const previous = useRef<{ id: string; scroll: number; page: string } | null>(null)
  const userRoute = useRef('kiem-tra')
  const dialog = useRef<HTMLDialogElement>(null)
  const main = useRef<HTMLElement>(null)
  useEffect(() => {
    const change = () => {
      dialog.current?.close()
      if (route() === 'lich-su') previous.current = null
      setPage(route())
      setMenu(false)
      if (location.hash === '#video-rieng')
        requestAnimationFrame(() => document.getElementById('video-rieng')?.scrollIntoView())
      else window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])
  useEffect(() => {
    document.title =
      hosted && page === 'van-hanh'
        ? 'Vệt · Điều tra hồ sơ'
        : page === 'admin' && Admin
          ? 'Vệt · Quản trị mô phỏng'
          : 'Vệt · Xác minh video'
    if (!['admin', 'dang-nhap', 'dang-ky'].includes(page)) userRoute.current = page
    main.current?.focus({ preventScroll: true })
    const prev = previous.current
    if (prev && page === prev.page) {
      document.getElementById('case-' + prev.id)?.focus({ preventScroll: true })
      window.scrollTo(0, prev.scroll)
      previous.current = null
    }
  }, [page])
  const current = items.find((x) => page === 'ho-so/' + x.id)
  function open(scenario: Scenario) {
    if (page === 'mau' || page === 'kiem-tra')
      previous.current = { page, id: scenario.id, scroll: window.scrollY }
    const item = start(scenario, advice, owner)
    setItems((prev) => [item, ...prev])
    location.hash = 'ho-so/' + item.id
  }
  function show(kind: Modal, item?: Session) {
    setMenu(false)
    setTarget(item)
    setModal(kind)
    if (!dialog.current?.open) dialog.current?.showModal()
  }
  function update(changes: Partial<Session>) {
    setItems((list) => list.map((x) => (x.id === current?.id ? { ...x, ...changes } : x)))
  }
  function erase() {
    dialog.current?.close()
    if (modal === 'clear') {
      resetPreview((n) => n + 1)
      setItems((prev) => prev.filter((x) => x.owner !== owner))
      setSettings(defaults)
      filterHistory('Tất cả')

      setTag('Tất cả')
      previous.current = null
      location.replace('#kiem-tra')
    } else {
      setItems((list) => list.filter((x) => x.id !== target?.id))
      if (current) location.replace('#lich-su')
    }
  }
  function switchUser(a?: Account) {
    dialog.current?.close()
    if (a && !accounts.some((x) => x.id === a.id)) setAccounts((list) => [...list, a])
    setOwner(a?.id ?? guest.id)
    authorize(false)
    setTag('Tất cả')
    filterHistory('Tất cả')
    setLimit(8)
    previous.current = null
    userRoute.current = 'kiem-tra'
    resetPreview((n) => n + 1)
    location.replace(a ? '#tai-khoan' : '#kiem-tra')
  }
  if (Admin && page === 'admin' && !operator)
    return <AccountPage mode="admin" accounts={[]} enter={() => authorize(true)} />
  if (page === 'dang-ky' || page === 'dang-nhap' || (page === 'tai-khoan' && !person))
    return (
      <AccountPage
        key={page}
        mode={page === 'dang-ky' ? 'dang-ky' : 'dang-nhap'}
        accounts={accounts}
        enter={switchUser}
      />
    )
  if (Admin && page === 'admin')
    return (
      <Suspense fallback={<Status message="Đang mở bản mẫu…" />}>
        <Admin
          back={userRoute.current}
          advice={advice}
          update={setAdvice}
          items={records}
          changeReview={(id, revision, next) =>
            setItems((list) =>
              list.map((item) => {
                if (
                  item.id !== id ||
                  item.phase !== 'done' ||
                  item.traces.length !== revision ||
                  !(item.grants?.media || item.grants?.chat)
                )
                  return item
                const previous = item.checks?.find((x) => x.revision === revision)
                if (
                  !previous ||
                  !(
                    (previous.state === 'pending' && next.state === 'assigned') ||
                    (previous.state === 'assigned' && next.state === 'closed')
                  )
                )
                  return item
                return {
                  ...item,
                  checks: item.checks?.map((x) => (x === previous ? next : x)),
                  events: [
                    next.at +
                      ' · ' +
                      (next.state === 'assigned'
                        ? 'Chuyên viên đã tiếp nhận'
                        : 'Chuyên viên đã phản hồi'),
                    ...(item.events ?? []),
                  ],
                }
              }),
            )
          }
          people={[...accounts, guest].map(({ id, name, handle, created, demo }) => ({
            id,
            name,
            handle,
            created,
            demo,
          }))}
          logout={() => authorize(false)}
        />
      </Suspense>
    )
  return (
    <>
      <header>
        <div className="wrap bar">
          <a href="#kiem-tra" className="brand" aria-label="Vệt · Trang chủ">
            <Logo />
            Vệt
          </a>
          <nav id="nav" className={menu ? 'show' : ''}>
            {nav.map(([id, name]) => (
              <a
                href={'#' + id}
                key={id}
                aria-current={page === id ? 'page' : undefined}
                onClick={() => setMenu(false)}
              >
                {name}
              </a>
            ))}
          </nav>
          <div className="tools">
            <button className="help" onClick={() => show('help')}>
              <CircleHelp />
              Hướng dẫn
            </button>
            <button aria-label="Tùy chọn" title="Tùy chọn" onClick={() => show('options')}>
              <Settings2 />
            </button>
            <a
              className="account-login"
              aria-label={person ? 'Hồ sơ của ' + person.name : 'Đăng nhập'}
              href={person ? '#tai-khoan' : '#dang-nhap'}
            >
              <UserRound size={18} />
              <span>{person?.name ?? 'Đăng nhập'}</span>
            </a>
            <button
              className="burger"
              aria-label="Menu"
              aria-controls="nav"
              aria-expanded={menu}
              onClick={() => setMenu(!menu)}
            >
              {menu ? <X /> : <Menu />}
            </button>
          </div>
        </div>
      </header>
      <main ref={main} tabIndex={-1}>
        {page === 'tai-khoan' && person ? (
          <section className="wrap inner">
            <h1>Xin chào, {person.name}</h1>
            <div className="panel block">
              <span className="badge">Tài khoản thử · {person.id}</span>
              <h2>@{person.handle}</h2>
              <p>
                {items.length} hồ sơ · {items.filter((x) => x.phase === 'done').length} đã có kết
                quả
              </p>
              <p>
                Tải lại trang sẽ đặt lại dữ liệu. Quản trị mẫu xem được biệt danh và tóm tắt ca
                trong tab. Video riêng chỉ được xem trước.
              </p>
              <div className="actions">
                <a className="primary" href="#mau">
                  Mở tình huống mẫu
                </a>{' '}
                <a className="secondary" href="#lich-su">
                  Xem lịch sử
                </a>
              </div>
              <p>
                <button className="link" onClick={() => show('options')}>
                  Tùy chọn cá nhân
                </button>
              </p>
              <button className="danger" onClick={() => switchUser()}>
                Đăng xuất
              </button>
            </div>
          </section>
        ) : page === 'kiem-tra' ? (
          <>
            <div className="hero">
              <Wave />
              <div className="wrap intro">
                <div className="pitch">
                  <div className="eyebrow">
                    <AudioLines /> VETRA · Xác minh video
                  </div>
                  <h1>
                    Kiểm chứng
                    <br />
                    <em>trước khi tin.</em>
                  </h1>
                  <p>
                    Cùng Vee kiểm tra lời nhắn đáng ngờ qua 6 tình huống mẫu. Video riêng chỉ xem
                    trước trên thiết bị.
                  </p>
                  {hosted && (
                    <p>
                      <a className="secondary" href="#may-chu">
                        Hồ sơ trên máy chủ
                      </a>
                    </p>
                  )}
                  <a href="#mau" className="primary">
                    Thử tình huống mẫu <ArrowRight />
                  </a>{' '}
                  <a className="link local-link" href="#video-rieng">
                    Xem video riêng
                  </a>
                </div>
                <FaceIntro />
              </div>
            </div>
            <Scenarios compact onOpen={open} />
            <div className="wrap preview-home" id="video-rieng">
              <Preview key={generation} />
            </div>
          </>
        ) : page === 'phan-tich' ? (
          <FaceLab />
        ) : page === 'mau' ? (
          <Scenarios tag={tag} setTag={setTag} onOpen={open} />
        ) : page === 'lich-su' ? (
          <section className="wrap inner">
            <h1>Lịch sử</h1>
            <p>
              Hồ sơ chỉ giữ trong tab này. Quản trị mẫu có thể xem tóm tắt từng ca. Tải lại hoặc
              đóng tab sẽ xóa danh sách.
            </p>
            {items.length ? (
              <>
                {' '}
                <div className="filters">
                  {['Tất cả', 'Đang mở', 'Đã chốt'].map((t) => (
                    <button
                      key={t}
                      aria-pressed={t === status}
                      onClick={() => {
                        filterHistory(t)
                        setLimit(8)
                      }}
                    >
                      {t}
                    </button>
                  ))}
                  <span role="status">{historyItems.length} hồ sơ</span>
                </div>
                {historyItems.slice(0, limit).map((item) => (
                  <div className="panel record" key={item.id}>
                    <a href={'#ho-so/' + item.id}>
                      <History />
                      <span>
                        <strong>{item.scenario.title}</strong>
                        <small>
                          Mô phỏng · {item.phase === 'done' ? 'Đã có kết quả' : 'Tiếp tục'} ·{' '}
                          {item.time.toLocaleString('vi-VN')}
                        </small>
                        <small>
                          {item.scenario.score === null
                            ? 'Thiếu tín hiệu'
                            : 'Hình và tiếng theo kịch bản'}{' '}
                          {item.phase === 'done' && ' · Rủi ro ' + item.traces.at(-1)?.decision}
                        </small>
                      </span>
                    </a>
                    <button
                      className="danger"
                      onClick={() => show('remove', item)}
                      aria-label={'Xóa ' + item.scenario.title}
                    >
                      <Trash2 />
                    </button>
                  </div>
                ))}
                {historyItems.length > limit && (
                  <button className="secondary" onClick={() => setLimit(limit + 8)}>
                    Xem thêm hồ sơ
                  </button>
                )}
              </>
            ) : (
              <>
                <Status message="Bạn chưa mở hồ sơ nào." />
                <a className="primary" href="#mau">
                  Thử tình huống mẫu
                </a>
              </>
            )}
          </section>
        ) : current ? (
          <Review
            key={current.id}
            item={current}
            goBack={() => (location.hash = previous.current?.page ?? 'lich-su')}
            update={update}
            advice={advice}
            settings={settings}
            remember={(view) => {
              if (settings.remember) setSettings({ ...settings, view })
            }}
            remove={() => show('remove', current)}
            again={() => show('again', current)}
          />
        ) : (
          <div className="wrap inner">
            <Status message="Hồ sơ không còn trong tab này." />
            <a className="link" href="#kiem-tra">
              Về trang chủ
            </a>
          </div>
        )}
      </main>
      <footer>
        <div className="wrap row">
          <span>Vệt</span>
          <span>
            <ShieldCheck />
            Dữ liệu chỉ ở trên máy của bạn
          </span>
        </div>
      </footer>
      <dialog ref={dialog} onClose={() => setTarget(undefined)} aria-labelledby="dialog-title">
        <button className="close" aria-label="Đóng" onClick={() => dialog.current?.close()}>
          <X />
        </button>
        {modal === 'clear' || modal === 'remove' ? (
          <>
            <h2 id="dialog-title">{modal === 'clear' ? 'Xóa dữ liệu của tôi?' : 'Xóa hồ sơ?'}</h2>
            <p>
              {modal === 'clear'
                ? 'Xóa hồ sơ, phản hồi và tùy chọn của người xem hiện tại. Video đang mở sẽ đóng. Tài khoản, dữ liệu người khác và kho tri thức được giữ nguyên.'
                : (target?.scenario.title ?? 'Hồ sơ') +
                  ' cùng câu trả lời và phản hồi sẽ bị xóa. Các hồ sơ khác vẫn được giữ.'}{' '}
              Tệp trên máy không bị ảnh hưởng.
            </p>
            <button className="primary" onClick={erase}>
              Xác nhận xóa
            </button>
          </>
        ) : modal === 'again' ? (
          <>
            <h2 id="dialog-title">Mở hồ sơ mới?</h2>
            <p>
              Hồ sơ cũ vẫn còn trong lịch sử. Câu trả lời và phản hồi sẽ không chuyển sang hồ sơ
              mới.
            </p>
            <button
              className="primary"
              onClick={() => {
                dialog.current?.close()
                if (target) open(target.scenario)
              }}
            >
              Mở hồ sơ mới
            </button>
          </>
        ) : modal === 'options' ? (
          <>
            <h2 id="dialog-title">Tùy chọn</h2>
            <p>Chỉ áp dụng trong tab này.</p>
            {(
              [
                ['assistant', 'Hiện câu hỏi hỗ trợ'],
                ['explain', 'Hiện giải thích bổ sung'],
                ['remember', 'Nhớ cách xem'],
              ] as const
            ).map(([key, label]) => (
              <label key={key} className="setting">
                <input
                  type="checkbox"
                  checked={settings[key]}
                  onChange={(e) =>
                    setSettings({
                      ...settings,
                      [key]: e.target.checked,
                      view: key === 'remember' ? 'Vì sao?' : settings.view,
                    })
                  }
                />
                {label}
              </label>
            ))}
            <p>Nhớ cách xem chỉ giữ thẻ “Vì sao?” hoặc “Thay đổi” cho lần mở tiếp theo.</p>
            <button className="danger" onClick={() => show('clear')}>
              <Trash2 />
              Xóa dữ liệu của tôi
            </button>
          </>
        ) : (
          <>
            <h2 id="dialog-title">Cách sử dụng Vệt</h2>
            <h3>Thử tình huống mẫu</h3>
            <p>
              Xem video, trả lời Vee rồi kiểm tra lại thông tin. Chọn “Xem kết quả” để đọc mức rủi
              ro và hướng dẫn. Bạn có thể bỏ qua câu hỏi hoặc sửa câu trả lời.
            </p>
            <h3>Video của bạn</h3>
            <p>
              Hiện bạn chỉ có thể xem trước trên máy. Vệt chưa phân tích video riêng hay xác nhận
              danh tính người gửi.
            </p>
            <h3>Khi còn nghi ngờ</h3>
            <p>
              Liên hệ lại qua số đã lưu. Đừng nhập mật khẩu hoặc mã xác thực vào cuộc trò chuyện.
            </p>
            <a className="link" href="#mau" onClick={() => dialog.current?.close()}>
              Thử tình huống mẫu <ArrowRight />
            </a>
          </>
        )}
      </dialog>
    </>
  )
}
