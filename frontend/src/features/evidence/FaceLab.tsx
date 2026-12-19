import { useState, useRef, useEffect } from 'react'
import { ScanFace, AudioLines, ArrowRight, Play, MoveHorizontal } from 'lucide-react'
import original from './probe-peak.png'
import heat from '../../../../tests/fixtures/example/gradcam.png'
import intensity from '../../../../tests/fixtures/example/intensity.png'
import probe from '../../../../tests/fixtures/example/probe.mp4'
import clip from '../../../../tests/fixtures/example/clip.json'
import strip from './probe-strip.webp'
import { positions, wave } from './probe-motion.json'
import './face.css'

// Ellipses in the 256 × 256 peak crop of the bundled fixture only.
const zones: [string, number, number, number, number, string][] = [
  ['Trán', 129, 57, 54, 22, 'Độ rõ của đường chân tóc và vùng trán.'],
  ['Mắt trái ảnh', 89, 107, 26, 13, 'Viền mí mắt và vùng sát chân mày bên trái ảnh.'],
  ['Mắt phải ảnh', 162, 107, 26, 13, 'Viền mí mắt và vùng sát chân mày bên phải ảnh.'],
  ['Mũi', 128, 142, 22, 22, 'Sống mũi, đầu mũi và vùng bóng đổ.'],
  ['Má trái ảnh', 76, 145, 24, 20, 'Bề mặt da phía dưới mắt trái ảnh.'],
  ['Má phải ảnh', 179, 145, 24, 20, 'Bề mặt da phía dưới mắt phải ảnh.'],
  ['Miệng', 128, 189, 34, 14, 'Viền môi và hai khóe miệng. Cần cả chuỗi hình để xem chuyển động.'],
  ['Cằm', 128, 219, 23, 10, 'Vùng dưới môi và đường cằm.'],
]
const rows = [
  [
    [71, 54],
    [129, 39],
    [184, 54],
  ],
  [
    [53, 88],
    [89, 84],
    [128, 91],
    [165, 84],
    [204, 88],
  ],
  [
    [39, 109],
    [66, 108],
    [89, 101],
    [110, 109],
    [129, 103],
    [141, 109],
    [163, 100],
    [184, 108],
    [216, 109],
  ],
  [
    [41, 146],
    [76, 145],
    [108, 138],
    [128, 148],
    [151, 139],
    [179, 145],
    [212, 146],
  ],
  [
    [60, 177],
    [98, 184],
    [129, 178],
    [157, 184],
    [197, 177],
  ],
  [
    [82, 206],
    [128, 199],
    [176, 206],
  ],
  [[128, 234]],
]
const wires = rows
  .flatMap((row, j) =>
    row.flatMap(([x, y], i) => {
      const neighbors = j
        ? [...rows[j - 1]].sort((a, b) => Math.abs(a[0] - x) - Math.abs(b[0] - x)).slice(0, 2)
        : []
      if (i) neighbors.push(row[i - 1])
      return neighbors.map(([a, b]) => 'M' + x + ' ' + y + 'L' + a + ' ' + b)
    }),
  )
  .join('')
function measure(image: HTMLImageElement) {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 256
  const ctx = canvas.getContext('2d')
  if (!ctx || image.naturalWidth !== 256 || image.naturalHeight !== 256) return []
  ctx.drawImage(image, 0, 0)
  const data = ctx.getImageData(0, 0, 256, 256).data
  return zones.map(([, cx, cy, rx, ry]) => {
    let sum = 0,
      count = 0
    for (let y = cy - ry; y <= cy + ry; y++)
      for (let x = cx - rx; x <= cx + rx; x++) {
        if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) {
          sum += data[4 * (y * 256 + x)]
          count++
        }
      }
    return Math.round(sum / count)
  })
}
export function Compare({
  zone,
  layer = 'Lưới',
  select,
}: {
  zone?: number
  layer?: string
  select?: (i: number) => void
}) {
  const [split, setSplit] = useState(48)
  const drag = useRef<{ x: number; y: number } | null>(null)
  return (
    <div className="facepic">
      <img src={original} alt="Khuôn mặt ở giây thứ hai của video dựng" />
      <div className="face-layer" style={{ clipPath: 'inset(0 0 0 ' + split + '%)' }}>
        {layer === 'Lưới' ? (
          <svg viewBox="0 0 256 256">
            <rect width="256" height="256" fill="#003932" opacity=".36" />
            <path d={wires} stroke="#bfffea" strokeWidth=".65" opacity=".84" fill="none" />
            {rows.flat().map(([x, y]) => (
              <circle key={x + '-' + y} cx={x} cy={y} r="1.45" fill="white" />
            ))}
          </svg>
        ) : (
          <img alt="" src={layer === 'Grad-CAM' ? heat : intensity} />
        )}
      </div>
      <div className="face-divider" style={{ left: split + '%' }}>
        <MoveHorizontal />
      </div>
      <input
        type="range"
        onPointerDown={(e) => {
          drag.current = { x: e.clientX, y: e.clientY }
        }}
        onPointerUp={(e) => {
          if (!drag.current || !select) return
          const rect = e.currentTarget.getBoundingClientRect()
          const x = ((e.clientX - rect.left) * 256) / rect.width,
            y = ((e.clientY - rect.top) * 256) / rect.height
          if (Math.hypot(e.clientX - drag.current.x, e.clientY - drag.current.y) < 4) {
            const i = zones.findIndex(
              ([, cx, cy, rx, ry]) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1,
            )
            if (i !== -1) select(i)
          }
          drag.current = null
        }}
        min={0}
        max={100}
        value={split}
        onChange={(e) => setSplit(+e.target.value)}
        aria-label="So sánh ảnh gốc và lớp phủ"
      />
      {zone !== undefined && (
        <svg className="face-zones" viewBox="0 0 256 256" aria-hidden="true">
          {zones.map(([name, x, y, rx, ry], i) => (
            <ellipse
              key={name}
              cx={x}
              cy={y}
              rx={rx}
              ry={ry}
              onClick={() => select?.(i)}
              className={zone === i ? 'chosen' : ''}
            >
              <title>{name}</title>
            </ellipse>
          ))}
        </svg>
      )}
      <span>Ảnh gốc</span>
      <span>
        {layer === 'Lưới' ? 'Lưới minh họa' : layer === 'Grad-CAM' ? 'Vùng chú ý' : layer}
      </span>
    </div>
  )
}
export function FaceIntro() {
  return (
    <section className="face-intro panel">
      <Compare />
      <div>
        <b>So sánh khuôn mặt</b>
        <p>Kéo vạch để xem lưới minh họa trên video mẫu.</p>
        <a className="link" href="#phan-tich">
          Khám phá 8 vùng <ArrowRight />
        </a>
      </div>
    </section>
  )
}
const fmt = (x: number) => x.toLocaleString('vi-VN', { maximumFractionDigits: 3 })
export function FaceLab({ admin = false }: { admin?: boolean }) {
  const [zone, setZone] = useState(5),
    [layer, setLayer] = useState('Grad-CAM'),
    [means, setMeans] = useState<number[]>([])
  const [kind, setKind] = useState('Hình'),
    [index, setIndex] = useState(clip.video.peak)
  const player = useRef<HTMLVideoElement>(null)
  const [clock, tick] = useState(clip.video.times_ms[clip.video.peak])
  const [detail, setDetail] = useState<number>()
  const target = detail ?? zone
  const names = [
    ...zones.map((z) => z[0]),
    'Mày trái ảnh',
    'Mày phải ảnh',
    'Răng',
    'Viền trái ảnh',
    'Viền phải ảnh',
  ]
  const frameAt = (ms: number) => Math.max(0, clip.video.times_ms.filter((t) => t <= ms).length - 1)
  const frame = frameAt(clock)
  const nearest = (times: number[]) =>
    times.reduce(
      (best, t, i) => (Math.abs(t - clock) < Math.abs(times[best] - clock) ? i : best),
      0,
    )
  const ai = nearest(clip.audio.times_ms)
  const oi = nearest(clip.xai.occlusion.map((x) => x.start_ms))
  function choose(i: number) {
    setZone(i)
    setDetail(undefined)
  }
  useEffect(() => {
    const img = new Image()
    img.onload = () => setMeans(measure(img))
    img.src = intensity
    return () => {
      img.onload = null
    }
  }, [])
  const tracks = {
    Hình: clip.video.times_ms.map((ms, i) => ({ ms, value: clip.video.logits[i] })),
    Tiếng: clip.audio.times_ms.map((ms, i) => ({ ms, value: clip.audio.logits[i] })),
    'Che âm': clip.xai.occlusion.map((m) => ({ ms: m.start_ms, value: m.delta })),
  }
  const points = tracks[kind as keyof typeof tracks]
  function seek(ms: number) {
    tick(ms)
    const v = player.current
    if (v) {
      v.pause()
      v.currentTime = ms / 1000
    }
  }
  const peak = clip.video.times_ms[clip.video.peak]
  return (
    <section className={'facelab ' + (admin ? '' : 'wrap inner')}>
      {!admin && (
        <>
          <a href="#kiem-tra" className="link">
            ← Trang chủ
          </a>
          <h1>Đọc dấu hiệu trên khuôn mặt</h1>
        </>
      )}
      <div className="lab-top">
        <span className="badge">
          <ScanFace /> Clip dựng · 5 giây
        </span>
        <span>Khung hình 00:02</span>
        <span>{admin ? 'Chưa có điểm hợp nhất' : 'Chưa đủ căn cứ kết luận cả video'}</span>
      </div>
      <div className="facegrid">
        <section className="panel facebox">
          <div className="row">
            <h2>Đối chiếu vùng mặt</h2>
            {admin && <span className="badge">Xception</span>}
          </div>
          <div className="tabs">
            {['Lưới', 'Grad-CAM', 'Cường độ'].map((l) => (
              <button key={l} aria-pressed={l === layer} onClick={() => setLayer(l)}>
                {l === 'Grad-CAM' && !admin ? 'Vùng chú ý' : l}
              </button>
            ))}
          </div>
          <Compare zone={zone} layer={layer} select={choose} />
          <p>Kéo vạch để so sánh. Chọn vùng trên ảnh hoặc trong danh sách.</p>
        </section>
        <section className="panel facebox">
          <h2>Mức chú ý theo vùng</h2>
          <p>
            {admin
              ? 'Lớp đích REAL · Vùng sáng ủng hộ ảnh gốc, không định vị vùng giả.'
              : 'Vùng sáng ủng hộ dự đoán ảnh gốc. Độ sáng không cho biết chỗ nào bị sửa.'}
          </p>
          <div className="zone-list">
            {zones.map(([name], i) => (
              <button key={name} aria-pressed={zone === i} onClick={() => choose(i)}>
                <span>{name}</span>
                <i>
                  <b style={{ width: (means[i] ?? 0) / 2.55 + '%' }} />
                </i>
                <strong>{admin ? (means[i] ?? '—') : zone === i ? '✓' : ''}</strong>
              </button>
            ))}
          </div>
          <div className="region-info" aria-live="polite">
            <b>
              {zones[zone][0]}
              {admin && <> · {means[zone] ?? '—'} / 255</>}
            </b>
            <p>{zones[zone][5]}</p>
          </div>
          <details>
            <summary>{admin ? 'Cách đọc thang 0–255' : 'Cách đọc vùng chú ý'}</summary>
            <p>
              Trung bình mức xám của bản đồ Grad-CAM trong từng vùng khoanh tay trên khung này. Vùng
              sáng đóng góp nhiều hơn cho lớp gốc. Không phải xác suất giả hay kết luận bộ phận bị
              sửa. Lưới là minh họa.
            </p>
          </details>
        </section>
      </div>
      <div className="panel trackbox">
        <div>
          <video
            controls
            ref={player}
            onLoadedMetadata={(e) => {
              e.currentTarget.currentTime = peak / 1000
            }}
            onTimeUpdate={(e) => {
              const ms = Math.round(e.currentTarget.currentTime * 1000)
              tick(ms)
              setIndex(Math.max(0, points.filter((point) => point.ms <= ms).length - 1))
            }}
            src={probe}
            aria-label="Video dựng 5 giây"
            preload="metadata"
            playsInline
          />
          <button
            className="link"
            onClick={() => {
              setKind('Hình')
              setIndex(clip.video.peak)
              seek(peak)
            }}
          >
            <Play />
            Về khung đỉnh · 2 giây
          </button>
        </div>
        <div>
          <h2>
            <AudioLines /> Bằng chứng theo thời gian
          </h2>
          <svg
            className="soundshape"
            role="img"
            aria-label="Biên độ âm thanh trong 5 giây"
            viewBox="0 0 480 58"
          >
            {wave.map((level, i) => (
              <path
                key={i}
                strokeWidth="2"
                stroke={(i * 5000) / wave.length <= clock ? '#007563' : '#94bdb5'}
                d={'M' + (i * 3 + 1) + ' ' + (29 - level * 29) + 'v' + level * 58}
              />
            ))}
            <path stroke="#974420" strokeWidth="2" d={'M' + clock * 0.096 + ' 0v58'} />
          </svg>
          <label className="scrub">
            Tua hình và tiếng · {fmt(clock / 1000)} giây
            <input
              type="range"
              aria-label="Tua hình và tiếng"
              min={0}
              max={5000}
              step={50}
              value={clock}
              onChange={(e) => seek(+e.target.value)}
            />
          </label>
          <div className="filters">
            {Object.entries(tracks).map(([name, list]) => (
              <button
                key={name}
                aria-pressed={name === kind}
                onClick={() => {
                  setKind(name)
                  setIndex(0)
                  seek(list[0].ms)
                }}
              >
                {name} · {list.length}
              </button>
            ))}
          </div>
          <div className="plot">
            {points.map(({ ms, value }, i) => (
              <button
                key={ms}
                aria-label={kind + ' ' + ms + ' ms'}
                aria-pressed={i === index}
                onClick={() => {
                  setIndex(i)
                  seek(ms)
                }}
              >
                <i
                  style={{
                    height:
                      12 +
                      (75 * Math.abs(value)) /
                        Math.max(...points.map((p) => Math.abs(p.value)), 0.001) +
                      '%',
                  }}
                />
              </button>
            ))}
          </div>
          <p aria-live="off">
            {!admin ? (
              fmt(points[index].ms / 1000) +
              ' giây · ' +
              (kind === 'Che âm' ? 'Thử bỏ 0,2 giây âm thanh' : kind)
            ) : (
              <>
                {points[index].ms} ms · {kind === 'Che âm' ? 'Thay đổi khi che 200 ms' : 'Logit'}{' '}
                <b>{fmt(points[index].value)}</b>
              </>
            )}
          </p>
          <p>
            {kind === 'Che âm'
              ? 'Cột càng cao, điểm giọng thay đổi càng nhiều khi che đoạn đó. '
              : 'Cột thể hiện độ lớn của tín hiệu mô hình, không phải xác suất giả. '}
            Chọn cột để tua. Ảnh vùng mặt phía trên luôn là khung đỉnh. Mẫu chưa đủ căn cứ đánh giá
            đồng bộ môi và tiếng.
          </p>
        </div>
      </div>

      <section className="panel facebox sequence">
        <div className="row">
          <h2>Đối chiếu theo thời gian</h2>
          <span className="badge">
            {names[target]} · {fmt(clip.video.times_ms[frame] / 1000)} giây
          </span>
        </div>
        <p>Chọn vùng để phóng to cùng một vị trí ở 10 mốc. Chọn ảnh để tua video.</p>
        <label>
          Vùng quan sát{' '}
          <select
            value={target}
            onChange={(e) => {
              const n = +e.target.value
              if (n < zones.length) choose(n)
              else setDetail(n)
            }}
          >
            {names.map((name, i) => (
              <option value={i} key={name}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <div className="frames">
          {clip.video.times_ms.map((ms, i) => {
            const [x, y] = positions[i][target]
            const side = target === 0 ? 118 : 84
            const left = Math.max(0, Math.min(256 - side, x - side / 2)),
              top = Math.max(0, Math.min(256 - side, y - side / 2))
            return (
              <button
                key={ms}
                aria-label={names[target] + ' tại ' + fmt(ms / 1000) + ' s'}
                aria-pressed={frame === i}
                onClick={() => {
                  setKind('Hình')
                  setIndex(i)
                  seek(ms)
                }}
              >
                <svg viewBox={[i * 256 + left, top, side, side].join(' ')} aria-hidden="true">
                  <image href={strip} width="2560" height="256" />
                </svg>
                {fmt(ms / 1000)} s
              </button>
            )
          })}
        </div>
        {admin && (
          <div className="readings">
            <span>
              Hình · {clip.video.times_ms[frame]} ms<b>Logit {fmt(clip.video.logits[frame])}</b>
            </span>
            <span>
              Tiếng gần nhất · {clip.audio.times_ms[ai]} ms<b>Logit {fmt(clip.audio.logits[ai])}</b>
            </span>
            <span>
              Che âm gần nhất · {clip.xai.occlusion[oi].start_ms} ms
              <b>Δ {fmt(clip.xai.occlusion[oi].delta)}</b>
            </span>
          </div>
        )}
        <p>
          Vị trí được ước lượng từ khung 2 giây. Mặt trong mẫu gần như đứng yên. Các ảnh chỉ giúp
          bạn quan sát, không xác nhận nháy mắt, bất thường ở răng hay giả mạo.
        </p>
        {admin && (
          <small>
            Các kênh có tần suất lấy mẫu khác nhau. Dạng sóng thể hiện biên độ. Không so trực tiếp
            logit giữa các kênh.
          </small>
        )}
      </section>
    </section>
  )
}
