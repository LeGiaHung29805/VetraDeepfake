import { useState, useRef } from 'react'
import type { Desk } from './Knowledge'
import paired from '../../../../tests/fixtures/example/paired_test.json'
import fusion from '../../../../training/demo/fusion_report.json'
import m0 from '../../../../tests/fixtures/example/M0_train_report.json'
import m1 from '../../../../tests/fixtures/example/M1A_train_report.json'
import m1b from '../../../../tests/fixtures/example/M1B_train_report.json'
import m2 from '../../../../tests/fixtures/example/M2A_train_report.json'
type Metrics = {
  macro_f1?: number
  brier?: number
  roc_auc?: number
  ap?: number
  eer_approx?: number
  temperature?: number
}
const fmt = (v?: number) => (typeof v === 'number' && Number.isFinite(v) ? v.toFixed(3) : '—')
function Table({ rows }: { rows: Record<string, Metrics> }) {
  return (
    <div className="table-scroll">
      <table>
        <thead>
          <tr>
            {['Mô hình', 'Macro-F1', 'Brier', 'AUC', 'AP', 'EER', 'Nhiệt độ'].map((t) => (
              <th key={t}>{t}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {Object.entries(rows).map(([k, m]) => (
            <tr key={k}>
              <th>{k}</th>
              {[m.macro_f1, m.brier, m.roc_auc, m.ap, m.eer_approx, m.temperature].map((v, i) => (
                <td key={i}>{fmt(v)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
function Lab() {
  const [v, setV] = useState(true),
    [a, setA] = useState(true),
    [sync, setSync] = useState(false)
  const [vals, setVals] = useState([1, -1, 80, 60])
  const [x, y, qv, qa] = vals
  const sigmoid = (z: number) => 1 / (1 + Math.exp(-z))
  const g = sigmoid((2 * Math.log(3) * (qv - qa)) / 100)
  return (
    <>
      <h2>Thử hợp nhất tín hiệu</h2>
      <p>Công thức mô phỏng của Workbench. Không thay đổi điểm của hồ sơ.</p>
      <div className="row">
        {[
          ['Hình', v, setV],
          ['Giọng', a, setA],
          ['Lệch môi và tiếng', sync, setSync],
        ].map(([name, on, change], i) => (
          <label key={i} className="setting">
            <input
              type="checkbox"
              disabled={i === 2 && !(v && a)}
              checked={Boolean(on) && (i !== 2 || (v && a))}
              onChange={(e) => (change as (b: boolean) => void)(e.target.checked)}
            />
            {String(name)}
          </label>
        ))}
      </div>
      {['Logit hình', 'Logit giọng', 'Chất lượng hình', 'Chất lượng giọng'].map((l, i) => (
        <label key={l}>
          {l} · {vals[i]}
          <input
            type="range"
            min={i < 2 ? -5 : 0}
            max={i < 2 ? 5 : 100}
            step={i < 2 ? 0.1 : 1}
            value={vals[i]}
            disabled={i % 2 ? !a : !v}
            onChange={(e) => setVals(vals.map((n, j) => (i === j ? +e.target.value : n)))}
          />
        </label>
      ))}
      <div className="region-info" role="status">
        {v && a ? (
          <>
            <h2>B3 · {fmt(sigmoid(g * x + (1 - g) * y + (sync ? 0.25 : 0)))}</h2>Trọng số hình{' '}
            {Math.round(g * 100)}% · giọng {100 - Math.round(g * 100)}%
          </>
        ) : v || a ? (
          (v ? 'B1 · Chỉ hình' : 'B2 · Chỉ giọng') + ' · Cần hiệu chuẩn riêng'
        ) : (
          'NONE · Chưa đủ tín hiệu'
        )}
      </div>
    </>
  )
}
type Epoch = (typeof m1.history)[number]
function Epochs({ history }: { history: Epoch[] }) {
  if (!history.length) return <p>Không có lịch sử theo epoch.</p>
  const maxLoss = history.reduce((m, x) => Math.max(m, x.loss), 0.001)
  return (
    <div className="epochs table-scroll" tabIndex={0} aria-label="Lịch sử huấn luyện">
      <table>
        <thead>
          <tr>
            <th>Giai đoạn</th>
            <th>Epoch</th>
            <th>Loss</th>
            <th>AP xác thực</th>
          </tr>
        </thead>
        <tbody>
          {history.map((x, i) => (
            <tr key={i}>
              <td>{x.phase}</td>
              <td>{x.epoch}</td>
              <td>
                <meter aria-hidden="true" max={maxLoss} value={x.loss} />
                {fmt(x.loss)}
              </td>
              <td>
                <meter aria-hidden="true" value={x.val_ap} />
                {fmt(x.val_ap)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
const runs = [m0, m1, m1b, m2]
export function Models({ data, save, role }: Desk) {
  const [tab, setTab] = useState('Tự huấn luyện'),
    [error, setError] = useState('')
  const [run, pickRun] = useState(2)
  const request = useRef(0)
  const [imported, setImported] = useState<{
    rows: Record<string, Metrics>
    history?: Epoch[]
    synthetic: boolean
  } | null>(null)
  const [pending, confirm] = useState(false)
  async function load(f: File) {
    const seq = ++request.current
    setImported(null)
    setError('')
    try {
      if (f.size > 8 * 1024 * 1024) throw Error()
      const d = JSON.parse(await f.text())
      if (seq !== request.current) return
      const rows =
        d.schema === m1.schema && typeof d.model === 'string'
          ? { [d.model]: d }
          : d.schema === fusion.schema
            ? d.models
            : d.schema == null
              ? d.paired_any_tampering
              : null
      if (
        typeof d.synthetic !== 'boolean' ||
        !rows ||
        Array.isArray(rows) ||
        !Object.keys(rows).length ||
        !Object.values(rows).every(
          (m) =>
            m &&
            typeof m === 'object' &&
            ('macro_f1' in m || 'brier' in m) &&
            ['macro_f1', 'brier', 'roc_auc', 'ap', 'eer_approx'].every((k) => {
              const x = (m as Record<string, unknown>)[k]
              return x == null || (typeof x === 'number' && x >= 0 && x <= 1)
            }),
        )
      )
        throw Error()
      const history = d.schema === m1.schema ? d.history : undefined
      if (
        history != null &&
        (!Array.isArray(history) ||
          history.length > 5000 ||
          !history.every(
            (h) =>
              h &&
              typeof h.phase === 'string' &&
              Number.isInteger(h.epoch) &&
              Number.isFinite(h.loss) &&
              h.loss >= 0 &&
              Number.isFinite(h.val_ap) &&
              h.val_ap >= 0 &&
              h.val_ap <= 1,
          ))
      )
        throw Error()
      setImported({ rows, synthetic: d.synthetic, history })
    } catch {
      if (seq !== request.current) return
      setError('Không đọc được báo cáo. Kiểm tra định dạng, các chỉ số và giới hạn 8 MiB.')
    }
  }
  return (
    <section className="panel block">
      <div className="filters">
        {['Tự huấn luyện', 'Kết quả chạy', 'Phòng thử', 'Phiên bản'].map((t) => (
          <button
            key={t}
            aria-pressed={tab === t}
            onClick={() => {
              setTab(t)
              confirm(false)
            }}
          >
            {t}
          </button>
        ))}
      </div>
      {tab === 'Phòng thử' ? (
        <Lab />
      ) : tab === 'Phiên bản' ? (
        <>
          <h2>Gói đang dùng · {data.model}</h2>
          <p>
            Chỉ thay nhãn gói trên hồ sơ mới. Không chạy lại mô hình hay dùng chỉ số tổng hợp để tự
            phát hành.
          </p>
          {role === 'Vận hành' && (
            <button className="secondary" onClick={() => confirm(true)}>
              Chuyển sang {data.model === 'M4' ? 'M3' : 'M4'}
            </button>
          )}
          {pending && (
            <button
              className="primary"
              onClick={() => {
                const model = data.model === 'M4' ? 'M3' : 'M4'
                save({ model }, 'Đổi gói ' + model)
                confirm(false)
              }}
            >
              Xác nhận đổi gói
            </button>
          )}
        </>
      ) : (
        <>
          <span className="badge">Dữ liệu tổng hợp · Chỉ thử quy trình</span>
          {tab === 'Tự huấn luyện' ? (
            <>
              <h2>Bốn mô hình đối chứng</h2>
              <p>
                M0 kiểm tra lệch nguồn. M1A và M1B học hình, M2A học giọng. Dữ liệu mẫu không dùng
                để kết luận hiệu quả.
              </p>
              <Table rows={{ M0: m0, M1A: m1, M1B: m1b, M2A: m2 }} />
              <label>
                Lịch sử huấn luyện mẫu
                <select value={run} onChange={(e) => pickRun(+e.target.value)}>
                  {runs.map((r, i) => (
                    <option key={i} value={i}>
                      {r.model}
                    </option>
                  ))}
                </select>
              </label>
              <Epochs history={runs[run].history} />
              <small>Ảnh chụp từ báo cáo, không theo dõi trực tiếp tiến trình train.</small>
              <h3>Tuyến kết hợp</h3>
              <p>
                Xception M1C và AASIST-L M2B giữ nguyên trọng số. M3 kết hợp tuyến tính. M4 điều
                chỉnh theo chất lượng mỗi kênh.
              </p>
            </>
          ) : (
            <>
              <h2>So sánh trên cùng clip</h2>
              <p>
                {paired.test_groups} nhóm kiểm tra · Ngưỡng đối chứng {paired.threshold} · Không đủ
                điều kiện tính khoảng tin cậy.
              </p>
              <Table rows={paired.paired_any_tampering} />
              <h3>Thử nghiệm Fusion riêng · Chọn {fusion.selected}</h3>
              <Table rows={fusion.models} />
            </>
          )}
          <label>
            Đọc báo cáo train, Fusion hoặc paired_test từ máy
            <input
              type="file"
              accept=".json"
              onChange={(e) => {
                const file = e.target.files?.[0]
                if (file) void load(file)
                e.target.value = ''
              }}
            />
          </label>
          {error && <p role="alert">{error}</p>}
          {imported && (
            <>
              <h3>
                {imported.synthetic ? 'Báo cáo tổng hợp' : 'Báo cáo nhập · Chưa xác minh nguồn'}
              </h3>
              <Table rows={imported.rows} />
              {imported.history && <Epochs history={imported.history} />}
            </>
          )}
        </>
      )}
    </section>
  )
}
