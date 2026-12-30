import { useEffect, useRef, useState } from 'react'
import { ArrowRight, AudioLines, CircleHelp, Menu, X, UserRound, History } from 'lucide-react'
import { Logo, Wave } from './Art'
import { FaceIntro, FaceLab } from '../features/evidence/FaceLab'
import { Preview } from '../features/submission/Preview'
import { Scenarios, type Scenario } from '../features/scenarios/Scenarios'
import { HostedAccount } from '../features/accounts/HostedAccount'
import { useWorkspace } from '../shared/workspace'
import { ServiceCase } from '../features/verification/ServiceCase'
import { Vee } from '../features/verification/Vee'
import { veeStates } from '../features/verification/veeStates'
import { Status } from '../shared/Status'
import { UserHelp, useVeePreferences } from './UserHelp'
import { RetentionDialog, DeletionStatus, DeletionHistory } from '../shared/retention'
import './hosted.css'
import { InferenceReadiness } from '../shared/InferenceReadiness'
const labels: Record<string, string> = {
  QUEUED: 'Đang chờ',
  RUNNING: 'Đang phân tích',
  COMPLETED: 'Có thể tiếp tục',
  FAILED: 'Xử lý chưa thành công',
  CANCELLED: 'Đã hủy',
}
const getRoute = () => location.hash.slice(1) || 'kiem-tra'
export default function HostedApp() {
  const help = useRef<HTMLDialogElement>(null)
  const [preferences, setPreferences] = useVeePreferences()
  const [route, setRoute] = useState(getRoute)
  const [menu, setMenu] = useState(false)
  const [tag, setTag] = useState('Tất cả')
  const rid = route.startsWith('ho-so/') ? route.slice(6) : undefined
  const workspace = useWorkspace(rid)
  const { user, busy, error, checking } = workspace
  useEffect(() => {
    const change = () => {
      setRoute(getRoute())
      setMenu(false)
      if (getRoute() !== 'video-rieng') window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])
  useEffect(() => {
    document.title =
      'Vệt · ' +
      (rid
        ? 'Cùng Vee xác minh'
        : route === 'lich-su'
          ? 'Lịch sử hồ sơ'
          : 'Kiểm chứng trước khi tin')
  }, [route])
  useEffect(() => {
    if (['lich-su', 'may-chu', 'tai-khoan'].includes(route) && user) workspace.refresh()
  }, [route])
  useEffect(() => {
    const target = document.querySelector('main')
    if (target) {
      target.id = 'user-content'
      target.tabIndex = -1
      target.focus({ preventScroll: true })
      if (route === 'video-rieng') document.getElementById('video-rieng')?.scrollIntoView()
    }
  }, [route, checking])
  function open(s: Scenario) {
    void workspace.openSample(s.id)
  }
  return (
    <div className="hosted-user" data-vee-motion={preferences.motion}>
      <a
        className="skip-to-content"
        href="#user-content"
        onClick={(event) => {
          event.preventDefault()
          const main = document.getElementById('user-content')
          main?.focus()
          main?.scrollIntoView({ block: 'start' })
        }}
      >
        Đến nội dung chính
      </a>
      {workspace.admission && (
        <RetentionDialog
          notice={workspace.admission.notice}
          busy={busy}
          error={error}
          retryIn={workspace.retryIn}
          confirm={() => void workspace.confirmSample()}
          close={workspace.cancelAdmission}
        />
      )}
      <header>
        <div className="wrap bar">
          <a className="brand" href="#kiem-tra" aria-label="Vệt · Trang chủ">
            <Logo />
            Vệt
          </a>
          <nav id="nav" className={menu ? 'show' : ''} aria-label="Điều hướng chính">
            {[
              ['kiem-tra', 'Trang chủ'],
              ['phan-tich', 'Phân tích'],
              ['mau', 'Tình huống mẫu'],
              ['lich-su', 'Lịch sử'],
            ].map(([id, label]) => (
              <a key={id} href={'#' + id} aria-current={route === id ? 'page' : undefined}>
                {label}
              </a>
            ))}
          </nav>
          <div className="tools">
            <button
              className="link user-help"
              type="button"
              aria-label="Trợ giúp"
              onClick={() => help.current?.showModal()}
              aria-haspopup="dialog"
            >
              <CircleHelp aria-hidden="true" /> <span>Trợ giúp</span>
            </button>
            <a
              className="account-login"
              href={user ? '#tai-khoan' : '#dang-nhap'}
              aria-label={user ? 'Tài khoản của ' + user.display_name : 'Đăng nhập'}
            >
              <UserRound />
              <span>{checking ? 'Đang kết nối…' : (user?.display_name ?? 'Đăng nhập')}</span>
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
      {error && !workspace.admission && (
        <div className="wrap service-error" role="alert">
          {workspace.veeState && <Vee state={workspace.veeState} />}
          {error}
          <button className="link" disabled={busy} onClick={workspace.refresh}>
            Tải lại
          </button>
        </div>
      )}
      {checking ? (
        <main className="wrap inner">
          <Status message="Đang kết nối hồ sơ…" />
        </main>
      ) : route === 'dang-nhap' ||
        route === 'dang-ky' ||
        (!user && (!!rid || ['lich-su', 'may-chu', 'tai-khoan'].includes(route))) ? (
        <HostedAccount key={route} register={route === 'dang-ky'} workspace={workspace} />
      ) : rid ? (
        <ServiceCase
          key={user!.id + rid}
          workspace={workspace}
          rid={rid}
          askByDefault={preferences.questions}
        />
      ) : route === 'mau' ? (
        <main>
          <div className="wrap inner hosted-intro">
            <span className="eyebrow">CÙNG VEE THỬ XÁC MINH</span>
            <h1>Kiểm chứng qua từng tình huống</h1>
            <p>
              Sáu video dựng để thử quy trình.{' '}
              {user
                ? 'Chọn một tình huống để mở hồ sơ của bạn.'
                : 'Đăng nhập để lưu và tiếp tục hồ sơ.'}
            </p>
            {user && <InferenceReadiness user={user} />}
            {busy && (
              <div className="vee-service-status" role="status">
                {workspace.veeState && <Vee state={workspace.veeState} />}
                {workspace.veeState ? veeStates[workspace.veeState].title : 'Đang mở hồ sơ…'}
              </div>
            )}
          </div>
          <div aria-busy={busy} className={busy ? 'service-loading' : ''}>
            <Scenarios onOpen={open} tag={tag} setTag={setTag} />
          </div>
        </main>
      ) : ['lich-su', 'may-chu'].includes(route) ? (
        <main className="wrap inner hosted-history">
          <div className="row">
            <h1>
              <History />
              Hồ sơ của {user!.display_name}
            </h1>
            <button className="link" disabled={busy} onClick={workspace.refresh}>
              Làm mới
            </button>
          </div>
          {workspace.deletion && (
            <div>
              <DeletionStatus value={workspace.deletion} refresh={workspace.refresh} />
              <div className="vee-service-status">
                <Vee state={workspace.deletion.state} />
                <span>
                  {workspace.deletion.status === 'VERIFIED'
                    ? 'Đã xác nhận dọn dữ liệu trực tuyến.'
                    : workspace.deletion.status === 'BLOCKED'
                      ? 'Yêu cầu xóa cần được xử lý thêm.'
                      : workspace.deletion.state === 'CANCELLED'
                        ? 'Đã dừng phân tích. Đang xử lý yêu cầu xóa hồ sơ.'
                        : 'Đã tiếp nhận yêu cầu xóa hồ sơ.'}
                </span>
                <button className="link" onClick={workspace.dismissDeletion}>
                  Đóng
                </button>
              </div>
            </div>
          )}
          <DeletionHistory
            page={workspace.deletions}
            busy={busy}
            open={(receipt) => void workspace.openReceipt(receipt)}
            more={() => void workspace.moreReceipts()}
          />
          <p>Tiếp tục xác minh hoặc xem lại hướng dẫn đã chốt. Hồ sơ thử được giữ tối đa 7 ngày.</p>
          {workspace.busy && !workspace.page.items.length ? (
            <Status message="Đang tải lịch sử…" />
          ) : !workspace.page.items.length ? (
            <div className="panel block">
              <h2>Chưa có hồ sơ</h2>
              <p>Chọn một tình huống để cùng Vee kiểm chứng.</p>
              <a className="primary" href="#mau">
                Mở tình huống mẫu
                <ArrowRight />
              </a>
            </div>
          ) : (
            <div className="history">
              {workspace.page.items.map((item) => (
                <a
                  className="panel hosted-history-row"
                  href={'#ho-so/' + item.request_id}
                  key={item.request_id}
                >
                  <div>
                    <strong>{labels[item.state]}</strong>
                    <p>
                      {new Date(item.created_at).toLocaleString('vi-VN')} ·{' '}
                      {item.request_id.slice(0, 8)}
                    </p>
                  </div>
                  <ArrowRight />
                </a>
              ))}
            </div>
          )}
          {workspace.page.next_cursor && (
            <button className="secondary" disabled={busy} onClick={() => void workspace.more()}>
              Xem thêm
            </button>
          )}
        </main>
      ) : route === 'tai-khoan' ? (
        <main className="wrap inner">
          <h1>Xin chào, {user!.display_name}</h1>
          <div className="panel block hosted-profile">
            <span className="badge">Tài khoản Vệt</span>
            <h2>Mỗi hồ sơ, một lần kiểm chứng</h2>
            <p>
              Tiến trình, lựa chọn quyền riêng tư và hướng dẫn được lưu cùng hồ sơ trên máy chủ.
            </p>
            <div className="actions">
              <a className="primary" href="#mau">
                Mở tình huống mẫu
              </a>
              <a className="secondary" href="#lich-su">
                Xem lịch sử
              </a>
            </div>
            <button
              className="danger"
              disabled={workspace.logoutDisabled}
              onClick={() => void workspace.logout()}
            >
              Đăng xuất
            </button>
          </div>
        </main>
      ) : route === 'phan-tich' ? (
        <main>
          <FaceLab />
        </main>
      ) : (
        <main>
          <div className="hero">
            <Wave />
            <div className="wrap intro">
              <div className="pitch">
                <div className="eyebrow">
                  <AudioLines />
                  VETRA · Xác minh video
                </div>
                <h1>
                  Kiểm chứng
                  <br />
                  <em>trước khi tin.</em>
                </h1>
                <p>
                  Cùng Vee xem lại lời nhắn, bổ sung ngữ cảnh và tìm hành động phù hợp. Bắt đầu với
                  sáu tình huống mẫu. Kết quả giúp bạn chọn bước xác minh tiếp theo. Danh tính người
                  gửi cần được xác minh riêng.
                </p>
                <a href="#mau" className="primary">
                  Cùng Vee kiểm chứng
                  <ArrowRight />
                </a>
                <a className="link local-link" href="#video-rieng">
                  Xem video riêng
                </a>
              </div>
              <FaceIntro />
            </div>
          </div>
          <Scenarios compact onOpen={open} />
          <div className="wrap preview-home" id="video-rieng">
            <Preview />
          </div>
        </main>
      )}
      <footer>
        <div className="wrap row">
          <a className="brand" href="#kiem-tra">
            Vệt
          </a>
          <small>Kiểm chứng trước khi tin · Video mẫu dùng để thử quy trình.</small>
        </div>
      </footer>
      <UserHelp dialog={help} preferences={preferences} onChange={setPreferences} />
    </div>
  )
}
