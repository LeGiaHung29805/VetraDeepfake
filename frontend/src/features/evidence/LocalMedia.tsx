import { useState, useEffect, useRef, type RefObject } from 'react'
import { Video } from 'lucide-react'
import { Status } from '../../shared/Status'
export function LocalMedia({
  hash,
  player,
  ready,
}: {
  hash: string | null
  player: RefObject<HTMLVideoElement | null>
  ready: (ok: boolean) => void
}) {
  const [file, setFile] = useState<File>(),
    [url, setUrl] = useState(''),
    [error, setError] = useState(''),
    [busy, setBusy] = useState(false)
  const input = useRef<HTMLInputElement>(null)
  useEffect(() => {
    if (!file) return
    const link = URL.createObjectURL(file)
    setUrl(link)
    return () => URL.revokeObjectURL(link)
  }, [file])
  async function choose(f: File) {
    ready(false)
    setFile(undefined)
    setUrl('')
    setError('')
    setBusy(true)
    try {
      if (!crypto.subtle) throw Error('Cần HTTPS hoặc localhost để kiểm tra SHA-256.')
      const data = await crypto.subtle.digest('SHA-256', await f.arrayBuffer())
      if (
        Array.from(new Uint8Array(data), (b) => b.toString(16).padStart(2, '0')).join('') !== hash
      )
        throw Error('Video không khớp SHA-256 của báo cáo. Hãy chọn lại bản gốc.')
      setFile(f)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Không thể đọc video.')
    } finally {
      setBusy(false)
    }
  }
  return (
    <section>
      <h2>Video gốc</h2>
      {url && (
        <video
          controls
          playsInline
          preload="metadata"
          ref={player}
          src={url}
          onLoadedMetadata={() => ready(true)}
          onError={() => {
            ready(false)
            setError('Trình duyệt không phát được định dạng video này.')
          }}
        />
      )}
      {!hash ? (
        <Status message="Báo cáo thiếu SHA-256 hợp lệ nên chưa thể ghép video." />
      ) : (
        <>
          <input
            type="file"
            hidden
            ref={input}
            aria-label="Video gốc"
            accept="video/*"
            onChange={(e) => {
              const f = e.target.files?.[0]
              if (f) void choose(f)
              e.target.value = ''
            }}
          />
          <p>Vệt đối chiếu SHA-256 trên máy trước khi ghép.</p>
          <button className="secondary" disabled={busy} onClick={() => input.current?.click()}>
            <Video />
            {busy ? 'Đang đối chiếu…' : url ? 'Đổi video' : 'Chọn video gốc'}
          </button>
          {error && <Status error message={error} />}
        </>
      )}
    </section>
  )
}
