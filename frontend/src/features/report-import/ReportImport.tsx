import { useState, useRef, useEffect } from 'react'
import { FolderOpen, LockKeyhole } from 'lucide-react'
import { DocumentArt } from '../../app/Art'
import { Status } from '../../shared/Status'

function object(v: unknown): Record<string, unknown> {
  return typeof v === 'object' && v !== null ? (v as Record<string, unknown>) : {}
}
function valid(n: unknown): n is number {
  return typeof n === 'number' && Number.isFinite(n)
}
export type Mark = { ms: number; kind: 'Hình' | 'Tiếng' | 'Che âm'; end?: number; delta?: number }
export type Report = ReturnType<typeof parseReport>
export function parseReport(value: unknown, name: string) {
  const r = object(value),
    { duration, p1, pipeline_id } = r
  if (
    r.schema !== 'eng03.clip.4.4' ||
    !valid(duration) ||
    duration <= 0 ||
    typeof pipeline_id !== 'string' ||
    !pipeline_id.trim() ||
    !(p1 === null || (valid(p1) && p1 >= 0 && p1 <= 1))
  )
    throw Error('Cần báo cáo eng03.clip.4.4 với thời lượng, mã pipeline và P1 hợp lệ.')
  const marks: Mark[] = []
  const tracks = [
    ['Hình', object(r.video)],
    ['Tiếng', object(r.audio)],
  ] as const
  const quality = tracks.map(([kind, t]) => {
    if (Array.isArray(t.times_ms))
      for (const ms of t.times_ms)
        if (valid(ms) && ms >= 0 && ms < duration * 1000) marks.push({ ms, kind })
    return {
      kind,
      quality: valid(t.quality) && t.quality >= 0 && t.quality <= 1 ? t.quality : null,
    }
  })
  const xai = object(r.xai)
  if (Array.isArray(xai.occlusion))
    for (const segment of xai.occlusion) {
      const { start_ms: ms, end_ms: end, delta } = object(segment)
      if (
        valid(ms) &&
        valid(end) &&
        valid(delta) &&
        ms >= 0 &&
        end - ms === 200 &&
        end <= duration * 1000
      )
        marks.push({ ms, end, delta, kind: 'Che âm' })
    }
  const png = xai.gradcam_png
  return {
    duration,
    p1,
    pipeline_id,
    name,
    marks: marks.sort((a, b) => a.ms - b.ms),
    quality,
    sync: r.sync_valid === true,
    hash:
      typeof r.sha256 === 'string' && /^[\da-f]{64}$/i.test(r.sha256)
        ? r.sha256.toLowerCase()
        : null,
    image:
      typeof png === 'string' && png.startsWith('iVBORw0KGgo') && /^[a-z0-9+/]+=*$/i.test(png)
        ? png
        : null,
    target: typeof xai.gradcam_target === 'string' ? xai.gradcam_target : 'Chưa rõ',
  }
}
export function ReportImport({ onOpen }: { onOpen: (r: Report) => void }) {
  const [error, setError] = useState(''),
    [busy, setBusy] = useState(false),
    [over, setOver] = useState(false)
  const input = useRef<HTMLInputElement>(null),
    ticket = useRef(0)
  useEffect(
    () => () => {
      ticket.current++
    },
    [],
  )
  async function open(file?: File) {
    if (!file || busy) return
    const id = ++ticket.current
    setBusy(true)
    setError('')
    try {
      if (file.size > 16 * 1024 * 1024)
        throw Error('Tệp vượt quá 16 MiB. Hãy chọn báo cáo nhỏ hơn.')
      const report = parseReport(JSON.parse(await file.text()), file.name)
      if (id === ticket.current) onOpen(report)
    } catch (e) {
      if (id === ticket.current)
        setError(
          e instanceof SyntaxError
            ? 'Không đọc được JSON. Hãy kiểm tra lại tệp.'
            : e instanceof Error
              ? e.message
              : 'Không mở được tệp.',
        )
    } finally {
      if (id === ticket.current) setBusy(false)
    }
  }
  return (
    <section className="upload panel" aria-label="Chọn nguồn">
      <div
        className={'drop ' + (over ? 'over' : '')}
        onDragOver={(e) => {
          e.preventDefault()
          setOver(true)
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault()
          setOver(false)
          void open(e.dataTransfer.files[0])
        }}
      >
        <DocumentArt />
        <h2>Kéo thả báo cáo vào đây</h2>
        <p>Tệp JSON · Tối đa 16 MiB</p>
        <input
          hidden
          ref={input}
          type="file"
          accept=".json,application/json"
          aria-label="Báo cáo JSON"
          onChange={(e) => {
            void open(e.target.files?.[0])
            e.target.value = ''
          }}
        />
        <button className="primary" disabled={busy} onClick={() => input.current?.click()}>
          <FolderOpen />
          {busy ? 'Đang đọc…' : 'Chọn tệp JSON'}
        </button>
      </div>
      {error ? (
        <Status message={error} error />
      ) : (
        <small className="privacy">
          <LockKeyhole />
          Tệp chỉ được đọc trên thiết bị của bạn
        </small>
      )}
    </section>
  )
}
