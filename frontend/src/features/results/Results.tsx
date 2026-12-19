import { useRef, useState } from 'react'
import { ArrowLeft, Download } from 'lucide-react'
import type { Report } from '../report-import/ReportImport'
import { LocalMedia } from '../evidence/LocalMedia'
import { Timeline } from '../evidence/Timeline'
function Score({ value }: { value: number | null }) {
  return (
    <>
      <h3>Điểm kỹ thuật P1</h3>
      <strong>
        {value === null
          ? 'Chưa có điểm đã hiệu chuẩn'
          : value.toLocaleString('vi-VN', { maximumFractionDigits: 15 }) +
            ' · ' +
            (value < 0.35
              ? 'Thấp'
              : value < 0.65
                ? 'Trung bình'
                : value < 0.85
                  ? 'Cao'
                  : 'Rất cao')}
      </strong>
      <p>P1 đo dấu hiệu chỉnh sửa. Điểm thấp không xác minh danh tính hay bảo đảm an toàn.</p>
    </>
  )
}
export function Results({ report: r, onBack }: { report: Report; onBack: () => void }) {
  const player = useRef<HTMLVideoElement>(null),
    [ready, setReady] = useState(false)
  const json = JSON.stringify({ simulated: false, p1: r.p1, duration: r.duration }, null, 2)
  return (
    <section>
      <button className="link" onClick={onBack}>
        <ArrowLeft />
        Quay lại
      </button>
      <h2>{r.name}</h2>
      <div className="columns">
        <div className="panel block">
          <LocalMedia hash={r.hash} player={player} ready={setReady} />
          <hr />
          <Timeline report={r} player={player} ready={ready} />
        </div>
        <div className="panel block">
          <h2>{r.duration.toLocaleString('vi-VN')} giây</h2>
          <Score value={r.p1} />
          <details open>
            <summary>Chi tiết kỹ thuật</summary>
            {r.quality.map((q) => (
              <p key={q.kind}>
                Chất lượng · {q.kind} —{' '}
                {q.quality?.toLocaleString('vi-VN', { maximumFractionDigits: 3 }) ??
                  'Chưa có số đo'}
              </p>
            ))}
            <p>Mã pipeline</p>
            <code>{r.pipeline_id}</code>
          </details>
          {r.image ? (
            <details>
              <summary>Vùng chú ý · Grad-CAM</summary>
              <img
                src={'data:image/png;base64,' + r.image}
                alt={'Vùng chú ý cho lớp ' + r.target}
              />
              <p>Lớp đích {r.target}. Vùng mô hình chú ý chưa đủ để kết luận vị trí bị sửa.</p>
            </details>
          ) : (
            <p>Không có ảnh vùng chú ý.</p>
          )}
        </div>
      </div>
      <details className="panel block">
        <summary>Xem trước bản xuất JSON</summary>
        <pre>{json}</pre>
        <a
          className="primary"
          href={'data:application/json;charset=utf-8,' + encodeURIComponent(json)}
          download="vet-bao-cao.json"
        >
          <Download />
          Tải bản rút gọn
        </a>
      </details>
    </section>
  )
}
