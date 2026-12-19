import type { EvidenceFocus } from '../verification/Vee'
import { useEffect, useRef, useState, type RefObject } from 'react'
import { Play, FolderOpen } from 'lucide-react'
import { EvidenceChannels } from './CaseEvidence'
import { interval, mediaPath, readManifest, type OwnerManifest } from './manifest'
import type { User } from '../history/server'
export function ServicePlayer({
  manifest,
  user,
  player,
  onInspect,
  onLostAccess,
}: {
  manifest: OwnerManifest
  user: User
  player: RefObject<HTMLVideoElement | null>
  onInspect?: (focus: EvidenceFocus) => void
  onLostAccess: () => void
}) {
  const [ready, setReady] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const url = useRef('')
  const generation = useRef(0)
  const input = useRef<HTMLInputElement>(null)
  const span = manifest.evidence[0]
  function release(video = player.current) {
    generation.current++
    if (url.current) {
      video?.pause()
      video?.removeAttribute('src')
      video?.load()
      URL.revokeObjectURL(url.current)
      url.current = ''
    }
    setReady(false)
  }
  async function match(file: File) {
    release()
    setError('')
    setBusy(true)
    const n = generation.current
    try {
      if (!file.size || file.size > 30 * 1024 * 1024)
        throw new Error('Tệp phải có dung lượng tối đa 30 MiB.')
      const bytes = await file.arrayBuffer()
      const hash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), (b) =>
        b.toString(16).padStart(2, '0'),
      ).join('')
      if (n !== generation.current) return
      if (hash !== manifest.source_sha256)
        throw new Error('Tệp không khớp với video của hồ sơ này.')
      const current = await readManifest(user, manifest.assessment_id).catch((e) => {
        onLostAccess()
        throw e
      })
      if (n !== generation.current || !player.current) return
      if (current.evidence[0]?.id !== span?.id)
        throw new Error('Bằng chứng vừa thay đổi. Hãy tải lại hồ sơ.')
      url.current = URL.createObjectURL(file)
      player.current.src = url.current
    } catch (e) {
      if (n === generation.current) setError(e instanceof Error ? e.message : 'Chưa mở được video.')
    } finally {
      if (n === generation.current) setBusy(false)
    }
  }
  async function sample() {
    const n = generation.current
    setBusy(true)
    setError('')
    try {
      const response = await fetch(mediaPath(manifest.sample), { cache: 'no-store' })
      if (!response.ok) throw new Error()
      const bytes = await response.blob()
      if (n !== generation.current) return
      await match(new File([bytes], 'sample.mp4', { type: 'video/mp4' }))
    } catch {
      if (n === generation.current) {
        setBusy(false)
        setError('Chưa tải được video mẫu. Bạn có thể chọn bản trên thiết bị.')
      }
    }
  }
  useEffect(() => {
    void sample()
    const video = player.current
    const hide = () => {
      if (document.hidden) {
        release(video)
        setBusy(false)
      }
    }
    window.addEventListener('pagehide', hide)
    document.addEventListener('visibilitychange', hide)
    return () => {
      release(video)
      window.removeEventListener('pagehide', hide)
      document.removeEventListener('visibilitychange', hide)
    }
  }, [])
  return (
    <div className="panel watch service-player">
      <video
        ref={player}
        controls
        playsInline
        aria-label="Video của hồ sơ"
        hidden={!ready}
        onLoadedMetadata={(e) => {
          if (!url.current || e.currentTarget.currentSrc !== url.current) return
          if (Math.round(e.currentTarget.duration * 1000) !== manifest.duration_ms) {
            release()
            setError('Thời lượng video không khớp.')
            return
          }
          setReady(true)
        }}
        onError={() => {
          if (url.current) {
            release()
            setError('Trình duyệt chưa phát được video này.')
          }
        }}
      />
      {!ready && (
        <div className="service-video-empty">
          <Play />
          <p>{busy ? 'Đang đối chiếu video…' : 'Mở video khớp để xem lại căn cứ.'}</p>
          <button className="secondary" disabled={busy} onClick={() => void sample()}>
            Mở video mẫu
          </button>
        </div>
      )}
      <div className="video-details">
        <small>
          Video minh họa · {manifest.duration_ms / 1000} giây ·{' '}
          {manifest.channels.audio === 'missing'
            ? 'Không có âm thanh'
            : 'Phụ đề và giọng đọc tổng hợp'}
        </small>
        <div className="row">
          <h2>Đoạn cần chú ý</h2>
          {span && (
            <button
              className="link"
              disabled={!ready}
              onClick={() => {
                if (player.current) {
                  player.current.pause()
                  player.current.currentTime = span.start_ms / 1000
                }
              }}
            >
              <Play />
              {interval(span)}
            </button>
          )}
        </div>
        <EvidenceChannels
          onInspect={onInspect}
          sample={manifest.sample}
          span={span}
          player={player}
          ready={ready}
          quote={span?.label}
          description={
            span
              ? 'Nguồn ' + span.source + ' · Đoạn minh họa. Nội dung này không xác định người nói.'
              : 'Không có đoạn khớp để tua. Bạn vẫn có thể bổ sung ngữ cảnh.'
          }
        />
        <details className="service-file">
          <summary>
            <FolderOpen />
            Chọn video trên thiết bị
          </summary>
          <p>Chọn lại bản gốc của hồ sơ. Tệp được đối chiếu trên thiết bị và không được tải lên.</p>
          <input
            ref={input}
            type="file"
            accept="video/mp4"
            aria-label="Video trên thiết bị"
            onChange={(e) => {
              const file = e.target.files?.[0]
              e.target.value = ''
              if (file) void match(file)
            }}
          />
        </details>
        {error && <p role="alert">{error}</p>}
      </div>
    </div>
  )
}
