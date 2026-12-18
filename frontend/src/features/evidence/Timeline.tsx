import { useEffect, useRef, useState, type RefObject } from 'react'
import type { Report, Mark } from '../report-import/ReportImport'
import { Status } from '../../shared/Status'
export function Timeline({
  report,
  player,
  ready,
}: {
  report: Report
  player: RefObject<HTMLVideoElement | null>
  ready: boolean
}) {
  const [kind, setKind] = useState('Tất cả'),
    [selected, setSelected] = useState<Mark>()
  const focus = useRef<HTMLParagraphElement>(null)
  const [limit, setLimit] = useState(60)
  const [position, setPosition] = useState(0)
  useEffect(() => {
    const v = player.current
    if (!v || !ready) {
      setPosition(0)
      return
    }
    const update = () => setPosition((v.currentTime / report.duration) * 100)
    v.addEventListener('timeupdate', update)
    return () => v.removeEventListener('timeupdate', update)
  }, [ready, player, report.duration])
  const marks = report.marks.filter((m) => kind === 'Tất cả' || m.kind === kind)
  function choose(m: Mark) {
    const v = player.current
    if (v && ready && m.ms < v.duration * 1000) {
      v.pause()
      v.currentTime = m.ms / 1000
    }
    setSelected(m)
    focus.current?.focus()
  }
  return (
    <section>
      <h2>Mốc tín hiệu</h2>
      {!report.sync && <p>Chưa đủ dữ liệu để đánh giá đồng bộ hình và tiếng.</p>}
      <div className="tracks" aria-hidden="true">
        {(['Hình', 'Tiếng'] as const).map((channel) => {
          const times = report.marks.filter((m) => m.kind === channel)
          return (
            <div key={channel}>
              <span>{channel}</span>
              <div className="rail">
                {times.length
                  ? times
                      .slice(0, 500)
                      .map((m, i) => (
                        <i
                          key={i}
                          style={{ left: (100 * m.ms) / (report.duration * 1000) + '%' }}
                        />
                      ))
                  : 'Chưa có mốc'}
                {ready && <b style={{ left: position + '%' }} />}
              </div>
            </div>
          )
        })}
      </div>
      <div className="filters">
        {['Tất cả', 'Hình', 'Tiếng', 'Che âm'].map((k) => (
          <button
            key={k}
            aria-pressed={kind === k}
            onClick={() => {
              setLimit(60)
              setKind(k)
              setSelected(undefined)
            }}
          >
            {k}
          </button>
        ))}
      </div>
      <p ref={focus} tabIndex={-1} role="status">
        {selected
          ? selected.kind +
            ' · ' +
            selected.ms +
            ' ms' +
            (selected.end
              ? ' – ' +
                selected.end +
                ' ms · Chênh lệch điểm ' +
                selected.delta?.toLocaleString('vi-VN', { maximumFractionDigits: 5 })
              : '')
          : ready
            ? 'Chọn mốc để xem đoạn tương ứng.'
            : 'Ghép video để xem theo mốc.'}
      </p>
      {marks.length ? (
        <div className="marks">
          {marks.slice(0, limit).map((m, i) => (
            <button key={i} aria-pressed={selected === m} onClick={() => choose(m)}>
              {m.kind} · {m.ms} ms
            </button>
          ))}
          {marks.length > limit && (
            <button onClick={() => setLimit(limit + 60)}>Xem thêm mốc</button>
          )}
        </div>
      ) : (
        <Status message="Không có mốc hợp lệ cho lựa chọn này." />
      )}
    </section>
  )
}
