import { lazy, Suspense } from 'react'
import { Status } from '../shared/Status'

const Operator = lazy(() => import('../features/admin/Operator'))
const Reviewer = lazy(() => import('../features/human-review/Reviewer'))
const KnowledgeDesk = lazy(() => import('../features/admin/KnowledgeDesk'))

export default function StaffPortal({ route }: { route: string }) {
  return (
    <Suspense fallback={<Status message="Đang mở cổng nhân sự…" />}>
      {route === 'tri-thuc' ? (
        <KnowledgeDesk />
      ) : route === 'chuyen-vien' ? (
        <Reviewer />
      ) : route === 'van-hanh' || route === 'admin' ? (
        <Operator />
      ) : (
        <main className="wrap inner">
          <a className="link" href="/#kiem-tra">
            Về trang chủ Vệt
          </a>
          <h1>Cổng nhân sự</h1>
          <p>
            Chọn khu vực theo vai trò được cấp. Đăng nhập bằng tài khoản nhân sự và mã xác thực.
          </p>
          <nav aria-label="Khu vực nhân sự" className="staff-entry">
            <a className="secondary" href="#van-hanh">
              Khu vực vận hành
            </a>
            <a className="secondary" href="#chuyen-vien">
              Chuyên viên kiểm tra
            </a>
            <a className="secondary" href="#tri-thuc">
              Quản trị tri thức
            </a>
          </nav>
        </main>
      )}
    </Suspense>
  )
}
