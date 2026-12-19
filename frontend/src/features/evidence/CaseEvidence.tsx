import type { EvidenceFocus } from '../verification/Vee'
import { useState, useEffect, useRef, type RefObject } from 'react'
import { AudioLines, Eye, MessageSquareText, ScanLine, Play } from 'lucide-react'
import type { Session } from '../../shared/context'
import waves from './waves.json'
import {
  fixture,
  interval,
  mediaPath,
  readManifest,
  type Span,
  type OwnerManifest,
} from './manifest'
import type { User } from '../history/server'
import './case.css'

export { mediaPath }

const lanes = [
  ['Hình ảnh', Eye],
  ['Giọng nói', AudioLines],
  ['Nội dung', MessageSquareText],
  ['Đồng bộ', ScanLine],
] as const
export function CaseEvidence({
  item,
  player,
  onInspect,
  initial = 2,
  feedback,
}: {
  item: Session
  player: RefObject<HTMLVideoElement | null>
  onInspect?: (focus: EvidenceFocus) => void
  initial?: number
  feedback?: (target: string) => void
}) {
  const s = item.scenario
  return (
    <EvidenceChannels
      sample={s.id}
      quote={s.quote}
      description={s.question}
      span={fixture(s.id)?.segment}
      player={player}
      onInspect={onInspect}
      initial={initial}
      feedback={feedback}
      reported={(target) => item.feedback.some((f) => f.target === target)}
      ready
    />
  )
}

export function EvidenceChannels({
  sample,
  quote,
  description,
  span,
  player,
  onInspect,
  initial = 2,
  feedback,
  reported,
  ready,
}: {
  sample: string
  quote?: string
  description: string
  span?: Span | null
  player: RefObject<HTMLVideoElement | null>
  onInspect?: (focus: EvidenceFocus) => void
  initial?: number
  feedback?: (target: string) => void
  reported?: (target: string) => boolean
  ready: boolean
}) {
  const [lane, choose] = useState(initial)
  const [time, tick] = useState(0)
  const [error, fail] = useState(false)
  const start = (span?.start_ms ?? 0) / 1000
  const end = (span?.end_ms ?? 0) / 1000
  const range = span ? interval(span) : ''
  const wave = waves[sample as keyof typeof waves]
  const stop = useRef(false)
  const name = lanes[lane][0]
  const target = name + ' · ' + range
  useEffect(() => {
    const video = player.current
    if (!video || !ready) return
    function sync() {
      if (!video) return
      tick(video.currentTime)
      if (stop.current && video.currentTime >= end) {
        stop.current = false
        video.pause()
        video.currentTime = end
      }
    }
    function reset() {
      stop.current = false
    }
    video.addEventListener('timeupdate', sync)
    video.addEventListener('pause', reset)
    return () => {
      video.removeEventListener('timeupdate', sync)
      video.removeEventListener('pause', reset)
    }
  }, [end, player, ready])
  function jump(sec: number, play = false) {
    const video = player.current
    if (!video || !ready || !span || sec > video.duration) return
    fail(false)
    video.currentTime = sec
    tick(sec)
    stop.current = play
    if (play)
      void video.play().catch((e) => {
        if (e.name !== 'AbortError') fail(true)
      })
    else video.pause()
  }
  const text = [
    'Đây là video hoạt họa. Không thể dùng nét mặt của nhân vật để xác minh người gọi.',
    wave
      ? 'Giọng đọc được dựng từ phụ đề. Biên độ cho biết độ lớn của âm thanh, không xác định người nói hay hành vi giả giọng.'
      : 'Mẫu này không có âm thanh để nghe lại.',
    description || 'Không có lời thoại đủ rõ để trích dẫn.',
    'Không có phép đo đồng bộ môi và tiếng trên video hoạt họa. Không thể kết luận từ độ lệch trong kịch bản.',
  ]
  return (
    <section className="case-evidence" aria-label="Bằng chứng theo đoạn">
      <div className="lanes">
        {lanes.map(([label, Icon], i) => (
          <button
            key={label}
            aria-pressed={lane === i}
            onClick={() => {
              choose(i)
              onInspect?.((['visual', 'audio', 'content', 'sync'] as const)[i])
            }}
          >
            <Icon />
            {label}
          </button>
        ))}
      </div>
      <div className="lane-body">
        {lane === 1 && wave && span && ready && (
          <>
            <svg viewBox="0 0 540 76" aria-label="Dạng sóng của giọng đọc mẫu" role="img">
              <rect x={start * 30} width={(end - start) * 30} height="76" rx="6" fill="#d9f3e9" />
              {wave.map((v, i) => (
                <path
                  key={i}
                  stroke={i / 10 < time ? '#065e51' : '#529988'}
                  strokeWidth="2"
                  d={'M' + (i * 3 + 1) + ' ' + (37 - v * 0.36) + 'v' + (2 + v * 0.72)}
                />
              ))}
              <path stroke="#a84420" strokeWidth="2" d={'M' + time * 30 + ' 0v76'} />
            </svg>
            <input
              type="range"
              aria-label="Tua theo dạng sóng"
              min="0"
              max="18"
              step=".1"
              value={time}
              onChange={(e) => jump(+e.target.value)}
            />
            <small>{time.toFixed(1)} / 18 giây · Giọng đọc tổng hợp</small>
          </>
        )}
        {lane === 2 && quote && (
          <blockquote className={time >= start && time < end ? 'playing' : ''}>
            “{quote}”
          </blockquote>
        )}
        <p aria-live="polite">{text[lane]}</p>
        {lane === 0 && <small>Không có bản đồ vùng mặt cho ca này.</small>}
        {span && quote && (
          <div className="row">
            <button className="seek" disabled={!ready} onClick={() => jump(start, true)}>
              <Play />
              {lane === 1 ? 'Nghe lại' : 'Xem đoạn'} · {range}
            </button>
            {feedback && (
              <button
                className="link"
                onClick={() => feedback(target)}
                disabled={reported?.(target)}
              >
                {reported?.(target) ? 'Đã báo đoạn này' : 'Báo đoạn chưa đúng'}
              </button>
            )}
          </div>
        )}
        {error && <p role="alert">Chưa phát được đoạn này. Hãy thử nút phát của video.</p>}
      </div>
    </section>
  )
}
export function OwnerEvidence({
  manifest,
  user,
  refresh,
}: {
  manifest: OwnerManifest
  user: User
  refresh: () => void
}) {
  const player = useRef<HTMLVideoElement>(null)
  const objectUrl = useRef('')
  const generation = useRef(0)
  const [status, notify] = useState('')
  const [ready, setReady] = useState(false)
  const segment = manifest.evidence[0]

  function release(video: HTMLVideoElement | null) {
    generation.current++
    if (objectUrl.current) {
      video?.pause()
      video?.removeAttribute('src')
      video?.load()
      URL.revokeObjectURL(objectUrl.current)
      objectUrl.current = ''
    }
  }
  function close() {
    release(player.current)
    setReady(false)
    notify('')
  }
  useEffect(() => {
    const video = player.current
    const hidden = () => {
      if (document.hidden) close()
    }
    window.addEventListener('pagehide', close)
    document.addEventListener('visibilitychange', hidden)
    return () => {
      release(video)
      window.removeEventListener('pagehide', close)
      document.removeEventListener('visibilitychange', hidden)
    }
  }, [])
  async function match(file: File) {
    close()
    const seq = generation.current
    if (file.size > 30 * 1024 * 1024 || !file.size)
      return notify('Hãy chọn tệp MP4 có dung lượng tối đa 30 MiB.')
    notify('Đang đối chiếu tệp trên thiết bị…')
    try {
      const hash = await crypto.subtle.digest('SHA-256', await file.arrayBuffer())
      if (seq !== generation.current) return
      const digest = Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, '0')).join(
        '',
      )
      if (digest !== manifest.source_sha256)
        return notify('Tệp không khớp với video của hồ sơ này.')
      const current = await readManifest(user, manifest.assessment_id)
      if (seq !== generation.current || !player.current) return
      if (digest !== current.source_sha256 || segment?.id !== current.evidence[0]?.id)
        throw new Error()
      objectUrl.current = URL.createObjectURL(file)
      player.current.src = objectUrl.current
    } catch {
      if (seq !== generation.current) return
      close()
      notify('Chưa xác nhận được tệp và quyền xem. Hãy mở lại hồ sơ.')
      refresh()
    }
  }
  return (
    <section className="owner-evidence" aria-label="Bằng chứng của hồ sơ">
      <h3>Bằng chứng minh họa · Mẫu {manifest.sample}</h3>
      <p>
        {manifest.duration_ms / 1000} giây ·{' '}
        {manifest.channels.audio === 'missing' ? 'Không có âm thanh' : 'Có âm thanh'} · Chưa đo đồng
        bộ
      </p>
      <label>
        Chọn video trên thiết bị
        <input
          type="file"
          accept="video/mp4"
          onChange={(e) => {
            const file = e.target.files?.[0]
            e.target.value = ''
            if (file) void match(file)
          }}
        />
      </label>
      <small>
        Chọn {fixture(manifest.sample)?.file} để đối chiếu SHA-256 tại máy. Tệp không được tải lên
        hoặc lưu vào hồ sơ.
      </small>
      <p role="status">{status}</p>
      <video
        controls
        playsInline
        hidden={!ready}
        ref={player}
        aria-label="Video đã đối chiếu"
        onLoadedMetadata={(e) => {
          const v = e.currentTarget
          if (!objectUrl.current || v.currentSrc !== objectUrl.current) return
          if (Math.round(v.duration * 1000) !== manifest.duration_ms) {
            close()
            notify('Thời lượng video không khớp.')
            return
          }
          setReady(true)
          notify('Đã khớp tệp với hồ sơ.')
        }}
        onError={() => {
          if (!objectUrl.current) return
          close()
          notify('Trình duyệt không đọc được video này.')
        }}
      />
      {ready && (
        <button className="link" onClick={close}>
          Đóng video
        </button>
      )}
      <EvidenceChannels
        key={String(ready)}
        sample={manifest.sample}
        player={player}
        ready={ready}
        span={segment}
        quote={segment?.label}
        description={
          segment
            ? (segment.source === 'ASR' ? 'Lời thoại mẫu · ASR' : 'Chữ trên hình mẫu · OCR') +
              ' · ' +
              interval(segment) +
              '. Nội dung này không xác định người nói.'
            : 'Không có đoạn khớp với hồ sơ này. Không thể tua theo bằng chứng.'
        }
      />
    </section>
  )
}

export function CaseMedia({ item, audio }: { item: Session; audio: boolean }) {
  const player = useRef<HTMLVideoElement>(null)
  return (
    <div className="watch">
      <video
        controls
        playsInline
        ref={player}
        src={mediaPath(item.scenario.id)}
        poster={'/samples/' + item.scenario.id + '.jpg'}
      />
      <CaseEvidence item={item} player={player} initial={audio ? 1 : 0} />
    </div>
  )
}
