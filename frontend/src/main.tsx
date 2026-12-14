import { StrictMode, useState } from 'react'
import { createRoot } from 'react-dom/client'
import './styles.css'

type Report = { duration: number; p1: number | null; pipeline_id: string }
function parseReport(value: unknown): Report {
  if (!value || typeof value !== 'object' || !('schema' in value) || value.schema !== 'eng03.clip.4.4'
      || !('duration' in value) || typeof value.duration !== 'number' || !Number.isFinite(value.duration) || value.duration <= 0
      || !('pipeline_id' in value) || typeof value.pipeline_id !== 'string' || !value.pipeline_id.trim()
      || !('p1' in value) || !(value.p1 === null || (typeof value.p1 === 'number' && value.p1 >= 0 && value.p1 <= 1))) {
    throw new Error('Tệp cần có định dạng eng03.clip.4.4 và các trường kết quả hợp lệ.')
  }
  return { duration: value.duration, p1: value.p1, pipeline_id: value.pipeline_id }
}

function App() {
  const [report, setReport] = useState<Report | null>(null)
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  async function openReport(file: File) {
    setBusy(true)
    setReport(null)
    setMessage('')
    try {
      if (file.size > 16 * 1024 * 1024) throw new Error('Chọn tệp JSON dưới 16 MiB.')
      setReport(parseReport(JSON.parse(await file.text())))
      setMessage(file.name)
    } catch (error) {
      setMessage(error instanceof SyntaxError ? 'Không đọc được JSON. Kiểm tra lại tệp kết quả.' : String(error instanceof Error ? error.message : error))
    } finally {
      setBusy(false)
    }
  }
  return <><header>{import.meta.env.VITE_APP_NAME || 'VetraDeepfake'}</header><main>
    <h1>Hồ sơ phân tích video</h1>
    <p>Mở kết quả từ pipeline ENG03 để xem thời lượng, điểm kỹ thuật và phiên bản xử lý. Tệp được đọc trên thiết bị của bạn.</p>
    <label htmlFor="report">Kết quả phân tích (.json)</label>
    <input id="report" type="file" accept=".json,application/json" disabled={busy} onChange={event => {
      const file = event.currentTarget.files?.[0]
      event.currentTarget.value = ''
      if (file) void openReport(file)
    }}/>
    <section aria-live="polite"><p>{busy ? 'Đang đọc tệp…' : message}</p>
    {report && <dl><dt>Thời lượng</dt><dd>{report.duration.toLocaleString('vi-VN')} giây</dd>
      <dt>Điểm kỹ thuật P1</dt><dd>{report.p1 === null ? 'Chưa có điểm đã hiệu chuẩn' : report.p1.toLocaleString('vi-VN')}</dd>
      <dt>Mã pipeline</dt><dd><code>{report.pipeline_id}</code></dd></dl>}</section>
  </main></>
}
createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
