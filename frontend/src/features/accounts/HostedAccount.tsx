import { useState, type FormEvent } from 'react'
import { ShieldCheck, ArrowRight } from 'lucide-react'
import type { Workspace } from '../../shared/workspace'
import './accounts.css'
export function HostedAccount({
  register,
  workspace,
}: {
  register: boolean
  workspace: Workspace
}) {
  const [localError, setLocalError] = useState('')
  function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const password = String(form.get('password'))
    if (register && password !== form.get('confirm')) {
      setLocalError('Hai mật khẩu chưa trùng nhau.')
      return
    }
    setLocalError('')
    void workspace.authenticate(
      {
        handle: String(form.get('handle')),
        password,
        ...(register ? { display_name: String(form.get('display')) } : {}),
      },
      register,
    )
  }
  return (
    <main className="identity">
      <div className="account-card panel">
        <aside>
          <span className="badge">
            <ShieldCheck />
            Tài khoản Vệt
          </span>
          <h2>Một nơi để xem lại cùng Vee</h2>
          <p>Lưu tiến trình, tiếp tục câu hỏi còn dở và xem lại khuyến cáo của từng hồ sơ.</p>
          <small>
            Đang thử bằng video mẫu. Hồ sơ được giữ 7 ngày trên máy chủ cục bộ. Chỉ dùng biệt danh
            và mật khẩu thử.
          </small>
        </aside>
        <section>
          <a className="link" href="#kiem-tra">
            ← Về Vệt
          </a>
          <h1>{register ? 'Tạo tài khoản' : 'Đăng nhập'}</h1>
          <form onSubmit={submit}>
            {register && (
              <label>
                Tên hiển thị
                <input name="display" required maxLength={100} autoComplete="nickname" />
              </label>
            )}
            <label>
              Tên đăng nhập
              <input name="handle" required minLength={3} maxLength={60} autoComplete="username" />
            </label>
            <label>
              Mật khẩu
              <input
                name="password"
                type="password"
                required
                minLength={12}
                maxLength={256}
                autoComplete={register ? 'new-password' : 'current-password'}
              />
            </label>
            <small>Từ 12 ký tự. Bạn có thể dùng chữ, số và ký hiệu.</small>
            {register && (
              <label>
                Nhập lại mật khẩu
                <input
                  name="confirm"
                  type="password"
                  required
                  minLength={12}
                  autoComplete="new-password"
                />
              </label>
            )}
            {localError && <p role="alert">{localError}</p>}
            <button className="primary" disabled={workspace.busy}>
              {workspace.busy ? 'Đang kết nối…' : register ? 'Đăng ký' : 'Đăng nhập'}
              <ArrowRight />
            </button>
          </form>
          <a className="link" href={register ? '#dang-nhap' : '#dang-ky'}>
            {register ? 'Đã có tài khoản? Đăng nhập' : 'Đăng ký tài khoản'}
          </a>
        </section>
      </div>
    </main>
  )
}
