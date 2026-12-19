import { useEffect, useRef, useState } from 'react'
import { ArrowRight, ShieldCheck, UserRound, LogIn } from 'lucide-react'
import { demoUsers, derive, type Account } from './accounts'
import './accounts.css'

export function AccountPage({
  mode,
  accounts,
  enter,
}: {
  mode: 'admin' | 'dang-nhap' | 'dang-ky'
  accounts: Account[]
  enter: (a?: Account) => void
}) {
  const admin = mode === 'admin',
    signup = mode === 'dang-ky'
  const [message, error] = useState(''),
    [busy, wait] = useState(false)
  const alive = useRef(true)
  useEffect(() => {
    alive.current = true
    return () => {
      alive.current = false
    }
  }, [])
  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (busy) return
    const values = new FormData(e.currentTarget)
    const read = (k: string) => String(values.get(k) ?? '')
    const handle = read('handle').trim().toLowerCase(),
      pass = read('password'),
      name = read('alias').trim()
    const found = accounts.find((x) => x.handle === handle)
    error('')
    if (admin) {
      if (handle === 'admin' && pass === 'VetraDemo!') enter()
      else error('Thông tin quản trị mẫu chưa đúng.')
      return
    }
    if (signup) {
      if (!name) return error('Hãy chọn tên hiển thị.')
      if (found || ['admin', 'guest'].includes(handle))
        return error('Tên đăng nhập này đã được sử dụng.')
      if (pass.trim().length < 8) return error('Mật khẩu mẫu cần ít nhất 8 ký tự.')
      if (pass !== read('confirm')) return error('Hai mật khẩu chưa trùng nhau.')
    }
    wait(true)
    try {
      const salt = found?.salt ?? crypto.randomUUID()
      const verifier = await derive(pass, salt)
      if (!alive.current) return
      if (signup)
        enter({
          id: 'U' + String(accounts.length + 1).padStart(3, '0'),
          name,
          handle,
          salt,
          verifier,
          demo: false,
          created: new Date(),
        })
      else if (found?.verifier === verifier) enter(found)
      else error('Tên đăng nhập hoặc mật khẩu chưa đúng. Tài khoản mẫu dùng nút thử bên dưới.')
    } catch {
      error('Không thể mở phiên thử. Hãy dùng trình duyệt hỗ trợ Web Crypto trên localhost.')
    } finally {
      if (alive.current) wait(false)
    }
  }
  const title = admin ? 'Đăng nhập quản trị' : signup ? 'Tạo tài khoản' : 'Đăng nhập'
  return (
    <main className="identity">
      <div className="account-card panel">
        <aside>
          <span className="badge">
            <ShieldCheck />
            Chế độ thử nghiệm
          </span>
          <h2>{admin ? 'Theo dõi từng ca phân tích' : 'Một nơi để xem lại cùng Vee'}</h2>
          <p>
            {admin
              ? 'Đối chiếu quyết định, theo dõi dịch vụ và xử lý cảnh báo từ dữ liệu mô phỏng.'
              : 'Lưu tiến trình trong tab, tiếp tục câu hỏi còn dở và xem lại khuyến cáo theo từng tình huống.'}
          </p>
          <small>
            Dữ liệu chỉ giữ trong tab này. Tải lại trang sẽ đặt lại tài khoản và hồ sơ. Chỉ dùng
            biệt danh và mật khẩu thử.
          </small>
        </aside>
        <section>
          <a className="link" href="#kiem-tra">
            ← Về Vệt
          </a>
          <h1>{title}</h1>
          <form onSubmit={submit} autoComplete="off">
            {signup && (
              <label>
                Tên hiển thị
                <input name="alias" maxLength={32} required placeholder="Ví dụ An" />
              </label>
            )}
            <label>
              Tên đăng nhập
              <input
                name="handle"
                autoComplete="off"
                minLength={3}
                maxLength={28}
                pattern="[A-Za-z0-9_.]{3,28}"
                title="3–28 chữ cái không dấu, số, dấu chấm hoặc gạch dưới"
                required
                placeholder={admin ? 'admin' : 'Tên không dấu, từ 3 ký tự'}
              />
            </label>
            <label>
              Mật khẩu thử
              <input
                name="password"
                type="password"
                autoComplete="new-password"
                required
                maxLength={128}
                placeholder="Từ 8 ký tự"
              />
            </label>
            {signup && (
              <label>
                Nhập lại mật khẩu
                <input
                  name="confirm"
                  type="password"
                  autoComplete="new-password"
                  maxLength={128}
                  required
                />
              </label>
            )}
            {message && <p role="alert">{message}</p>}
            <button disabled={busy} className="primary">
              {busy ? 'Đang mở phiên…' : title}
              <ArrowRight />
            </button>
          </form>
          {admin ? (
            <>
              <p>Tài khoản thử · admin / VetraDemo!</p>
              <button className="secondary" onClick={() => enter()}>
                <LogIn />
                Dùng phiên quản trị mẫu
              </button>
            </>
          ) : (
            <>
              <a className="link" href={signup ? '#dang-nhap' : '#dang-ky'}>
                {signup ? 'Đã có tài khoản? Đăng nhập' : 'Đăng ký tài khoản'}
              </a>
              {!signup && (
                <>
                  <button disabled={busy} className="secondary" onClick={() => enter(demoUsers[0])}>
                    <UserRound />
                    Thử với Minh Anh
                  </button>
                  {import.meta.env.DEV && (
                    <a className="link" href="#admin">
                      Cổng quản trị mẫu →
                    </a>
                  )}
                </>
              )}
            </>
          )}
        </section>
      </div>
    </main>
  )
}
