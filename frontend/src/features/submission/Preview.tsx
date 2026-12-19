import { useState, useRef, useEffect } from 'react'
import { LockKeyhole, FolderOpen, Play } from 'lucide-react'
import { Status } from '../../shared/Status'

export function Preview() {
  const [info, setInfo] = useState(''),
    [duration, setDuration] = useState(0)
  const input = useRef<HTMLInputElement>(null)
  const [url, setUrl] = useState(''),
    [error, setError] = useState(''),
    [drag, setDrag] = useState(false)
  useEffect(
    () => () => {
      if (url) URL.revokeObjectURL(url)
    },
    [url],
  )
  function choose(file?: File) {
    setDrag(false)
    if (!file) return
    setError('')
    if (!/\.(mp4|mov|webm)$/i.test(file.name) || !file.type.startsWith('video/')) {
      setError('Hãy chọn video MP4, MOV hoặc WebM.')
      return
    }
    setInfo(file.name.slice(0, 42) + ' · ' + (file.size / 1048576).toFixed(2) + ' MiB')
    setDuration(0)
    setUrl(URL.createObjectURL(file))
  }
  return (
    <section className="upload panel preview" aria-label="Xem trên máy">
      <input
        hidden
        type="file"
        accept=".mp4,.mov,.webm"
        ref={input}
        aria-label="Video trên máy"
        onChange={(e) => {
          choose(e.target.files?.[0])
          e.target.value = ''
        }}
      />
      {url ? (
        <>
          <video
            key={url}
            src={url}
            onLoadedMetadata={(e) => setDuration(e.currentTarget.duration)}
            controls
            playsInline
            onError={() => {
              setError('Không thể phát video này. Hãy thử định dạng khác.')
              setUrl('')
            }}
          />
          <small style={{ overflowWrap: 'anywhere' }}>
            {info} ·{' '}
            {Number.isFinite(duration) && duration > 0
              ? duration.toFixed(1) + ' giây'
              : 'Chưa rõ thời lượng'}
          </small>
          <p>Chỉ xem trước. Vệt chưa phân tích video này.</p>
          <details>
            <summary>Tôi nên kiểm tra điều gì?</summary>
            <p>
              Người gửi có yêu cầu chuyển tiền, đọc mã hoặc giữ bí mật không? Nếu có, hãy dừng lại
              và gọi qua số bạn đã lưu.
            </p>
          </details>
          <button className="secondary" onClick={() => input.current?.click()}>
            Đổi tệp
          </button>
          <button className="link" onClick={() => setUrl('')}>
            Đóng video
          </button>
        </>
      ) : (
        <div
          className={'drop ' + (drag ? 'over' : '')}
          onDragOver={(e) => {
            e.preventDefault()
            setDrag(true)
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => {
            e.preventDefault()
            choose(e.dataTransfer.files[0])
          }}
        >
          <div className="film-icon" aria-hidden="true">
            <Play fill="currentColor" />
          </div>
          <h2>Xem video trên máy</h2>
          <p>Chỉ xem trước, chưa thể phân tích tự động.</p>
          <button className="primary" onClick={() => input.current?.click()}>
            <FolderOpen />
            Chọn video
          </button>
          <small>Hoặc kéo thả tệp MP4, MOV, WebM</small>
        </div>
      )}
      {error ? (
        <Status error message={error} />
      ) : (
        <small className="privacy">
          <LockKeyhole />
          Video không rời thiết bị của bạn
        </small>
      )}
    </section>
  )
}
