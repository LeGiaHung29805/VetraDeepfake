import { useEffect, useRef, useState } from 'react'
import { ApiError, call, type User } from '../../history/server'

type Release = {
  release_id: string
  label: string | null
  active: boolean
  expires_at: string
  status: 'AVAILABLE' | 'PARTIAL' | 'FALLBACK'
  available_cards: number
  available_questions: number
  synthetic: true
}
type Listing = { items: Release[]; truncated: boolean; generated_at: string }

export function ManualReleases({ user, lost }: { user: User; lost: () => void }) {
  const [data, show] = useState<Listing>()
  const [error, message] = useState('')
  const [version, refresh] = useState(0)
  const lostRef = useRef(lost)
  lostRef.current = lost
  useEffect(() => {
    let epoch = 0
    let controller: AbortController | undefined
    async function load() {
      controller?.abort()
      controller = new AbortController()
      const request = ++epoch
      try {
        const result = await call<Listing>(
          '/web/api/v1/admin/knowledge/manual/releases',
          'GET',
          undefined,
          user,
          undefined,
          undefined,
          controller.signal,
        )
        if (request === epoch) {
          show(result)
          message('')
        }
      } catch (e) {
        if (request !== epoch) return
        show(undefined)
        if (e instanceof ApiError && [401, 403].includes(e.status)) lostRef.current()
        message('Chưa đọc được bộ hướng dẫn. Hãy tải lại để kiểm tra.')
      }
    }
    const focus = () => {
      show(undefined)
      if (!document.hidden) void load()
    }
    void load()
    const timer = setInterval(() => {
      if (!document.hidden) void load()
    }, 15000)
    window.addEventListener('focus', focus)
    document.addEventListener('visibilitychange', focus)
    return () => {
      epoch++
      controller?.abort()
      clearInterval(timer)
      window.removeEventListener('focus', focus)
      document.removeEventListener('visibilitychange', focus)
    }
  }, [user.id, user.csrf_token, version])
  return (
    <section className="op-section" aria-labelledby="manual-releases-title">
      <h1 id="manual-releases-title">Bộ hướng dẫn đã duyệt</h1>
      <p>
        Các bộ thủ công dùng cho ca mẫu trong tổ chức. Hồ sơ đã mở giữ bản đã ghim; nguồn thu hồi
        được kiểm lại khi đọc.
      </p>
      <button className="secondary" onClick={() => refresh((n) => n + 1)}>
        Cập nhật bộ hướng dẫn
      </button>
      {error && <p role="alert">{error}</p>}
      {!data && !error && <p role="status">Đang đọc bộ hướng dẫn…</p>}
      {data && (
        <>
          {!data.items.length && <p>Chưa có bộ thủ công. Hồ sơ đang dùng bộ hướng dẫn cơ bản.</p>}
          {data.items.map((item) => (
            <article className="panel block" key={item.release_id}>
              <h2>
                {item.label ?? 'Bộ chưa dùng được'} {item.active && <small>· Hiện hành</small>}
              </h2>
              <p>
                {item.status === 'AVAILABLE'
                  ? 'Đủ nguồn đang có hiệu lực'
                  : 'Có nguồn chưa dùng được'}
              </p>
              <p>
                {item.available_cards} thẻ · {item.available_questions} câu hỏi đang dùng được
              </p>
              <p>Hạn bộ · {new Date(item.expires_at).toLocaleString('vi-VN')}</p>
              <small>Ca mẫu · {item.release_id}</small>
            </article>
          ))}
          {data.truncated && <p>Đang hiển thị 100 bản gần nhất.</p>}
        </>
      )}
    </section>
  )
}
