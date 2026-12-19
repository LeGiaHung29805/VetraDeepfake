import { ShieldCheck } from 'lucide-react'
import type { Permission, Session, CheckRequest } from '../../shared/context'

export const scopes: Record<Permission, string> = {
  media: 'Cho chuyên viên xem video và nghe âm thanh',
  chat: 'Cho chuyên viên đọc câu hỏi và câu trả lời đã xác nhận',
  training: 'Cho phép dùng mẫu để cải thiện mô hình',
}
export function Consent({
  item,
  update,
  done,
}: {
  item: Session
  update: (data: Partial<Session>) => void
  done: boolean
}) {
  const checks = item.checks ?? []
  const current = checks.find((x) => x.revision === item.traces.length)
  const active = current && ['assigned', 'pending'].includes(current.state)
  const grants = item.grants ?? {}
  const log = (text: string) => [
    new Date().toLocaleTimeString('vi-VN') + ' · ' + text,
    ...(item.events ?? []),
  ]
  const cancel = () =>
    checks.map((x) => (x === current ? { ...x, state: 'cancelled' as const } : x))
  function toggle(k: Permission, enabled: boolean) {
    const next = { ...grants, [k]: enabled }
    const close = active && !next.media && !next.chat
    update({
      grants: next,
      events: log(
        (enabled ? 'Đã bật · ' : 'Đã tắt · ') + scopes[k] + (close ? ' · Hủy yêu cầu' : ''),
      ),
      checks: close ? cancel() : checks,
    })
  }
  function request() {
    if (!done || (!grants.media && !grants.chat) || active || current?.state === 'closed') return
    const req: CheckRequest = {
      revision: item.traces.length,
      state: 'pending',
      at: new Date().toLocaleTimeString('vi-VN'),
    }
    update({
      checks: [...checks.filter((x) => x !== current), req],
      events: log('Yêu cầu kiểm tra lần chốt ' + req.revision),
    })
  }
  return (
    <section className="panel access-card">
      <h2>
        <ShieldCheck />
        Quyền riêng tư và kiểm tra lại
      </h2>
      <p>Chỉ áp dụng cho hồ sơ này. Mọi quyền đều tùy chọn. Bạn có thể rút bất cứ lúc nào.</p>
      {(Object.keys(scopes) as Permission[]).map((k) => (
        <label className="setting" key={k}>
          <input
            type="checkbox"
            checked={!!grants[k]}
            onChange={(e) => toggle(k, e.target.checked)}
          />
          {scopes[k]}
        </label>
      ))}
      <small>
        Chuyên viên chỉ xem phần được phép khi đang xử lý yêu cầu. Rút hết quyền xem sẽ hủy yêu cầu.
        Bản thử không chuyển dữ liệu đi hoặc chạy huấn luyện.
      </small>
      {done && (
        <div className="request" role="status">
          {current?.state === 'closed' ? (
            <>
              <b>Phản hồi chuyên viên · Lần {current.revision}</b>
              <p>
                {current.outcome} · {current.reason}
              </p>
              <small>Kết quả tự động được giữ nguyên.</small>
            </>
          ) : active ? (
            <>
              <b>
                {current.state === 'pending' ? 'Đang chờ chuyên viên' : 'Chuyên viên đang kiểm tra'}
              </b>
              <button
                className="link"
                onClick={() => update({ checks: cancel(), events: log('Đã hủy yêu cầu kiểm tra') })}
              >
                Hủy yêu cầu
              </button>
            </>
          ) : (
            <>
              <button
                className="secondary"
                disabled={!grants.media && !grants.chat}
                onClick={request}
              >
                Nhờ chuyên viên kiểm tra
              </button>
              {!grants.media && !grants.chat && (
                <small>Chọn quyền xem video hoặc hội thoại để gửi yêu cầu.</small>
              )}
            </>
          )}
        </div>
      )}
      <details>
        <summary>Lịch sử quyền và yêu cầu</summary>
        {item.events?.length ? (
          item.events.map((x, i) => <p key={i}>{x}</p>)
        ) : (
          <p>Chưa có thay đổi.</p>
        )}
        {checks
          .filter((x) => x.state === 'closed' && x !== current)
          .map((x) => (
            <p key={x.revision}>
              Lần {x.revision} · {x.outcome} · {x.reason}
            </p>
          ))}
      </details>
    </section>
  )
}
