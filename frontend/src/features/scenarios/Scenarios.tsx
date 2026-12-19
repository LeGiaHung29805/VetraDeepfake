import { useEffect, useState } from 'react'
import { ArrowUpRight, ArrowRight } from 'lucide-react'
import { Status } from '../../shared/Status'
export const scenarios = [
  {
    id: '01',
    title: 'Nhờ chuyển tiền',
    tag: 'Giao dịch',
    question: 'Người thân gọi video nhờ chuyển tiền.',
    quote: 'Em chuyển tiền giúp chị được không?',
    score: 0.79,
    action: 'Xác minh thêm',
    reason: 'Hãy gọi lại qua số đã lưu và kiểm tra người nhận trước khi chuyển tiền.',
    signal:
      'Lời nói không khớp với cử động môi. Đường truyền chậm hoặc lồng tiếng cũng có thể gây lệch.',
  },
  {
    id: '02',
    title: 'Phim tạo bằng AI',
    tag: 'Truyền thông',
    question: 'Phim ngắn có công bố sử dụng AI.',
    quote: 'Đây là phim ngắn tạo bằng AI.',
    score: 0.96,
    action: 'Kiểm tra nguồn phim',
    reason: 'Đối chiếu thông báo của tác giả. Việc dùng AI không có nghĩa là tác giả đang lừa bạn.',
    signal: 'Tác giả đã nói rõ đây là phim do AI tạo. Hãy kiểm tra phần mô tả ở bản đăng gốc.',
  },
  {
    id: '03',
    title: 'Yêu cầu mã OTP',
    tag: 'Tài khoản',
    question: 'Cuộc gọi tự xưng là nhân viên hỗ trợ.',
    quote: 'Đọc mã OTP cho tôi ngay.',
    score: 0.08,
    action: 'Tạm dừng',
    reason: 'Không chia sẻ mã xác thực. Liên hệ bộ phận hỗ trợ qua kênh chính thức.',
    signal: 'Hình và tiếng khớp. Danh tính người gọi chưa được xác minh.',
  },
  {
    id: '08',
    title: 'Video thiếu tín hiệu',
    tag: 'Truyền thông',
    question: 'Hình mờ, không nghe rõ lời nói.',
    quote: '',
    score: null,
    action: 'Chưa đủ thông tin',
    reason: 'Hãy xin bản gốc rõ hơn hoặc gọi lại qua số bạn đã lưu.',
    signal: 'Không có hình hoặc tiếng đủ rõ để đánh giá.',
  },
  {
    id: '10',
    title: 'Phỏng vấn lồng tiếng',
    tag: 'Truyền thông',
    question: 'Tiếng trong bản dịch đến sau hình.',
    quote: 'Tôi đã đến đây lần đầu vào mùa hè.',
    score: 0.67,
    action: 'Xác minh thêm',
    reason: 'Tìm bản ngôn ngữ gốc và đối chiếu cùng đoạn.',
    signal: 'Giọng nói có thể đến sau hình khi người làm phim lồng tiếng.',
  },
  {
    id: '14',
    title: 'Lấy lại tài khoản',
    tag: 'Tài khoản',
    question: 'Người hỗ trợ yêu cầu phí giữ lượt.',
    quote: 'Bạn đặt phí giữ lượt để tôi xử lý nhé.',
    score: 0.62,
    action: 'Xác minh thêm',
    reason: 'Kiểm tra phí và quy trình khôi phục trên trang chính thức trước khi giao dịch.',
    signal: 'Chưa có bản gốc để đối chiếu.',
  },
]
export type Scenario = (typeof scenarios)[number]
function Illustration({ tag }: { tag: string }) {
  return (
    <svg
      className="thumb"
      role="presentation"
      aria-hidden="true"
      viewBox="0 0 110 110"
      strokeWidth="2"
      strokeLinejoin="round"
      strokeLinecap="round"
    >
      {tag === 'Giao dịch' ? (
        <g stroke="#087561" transform="rotate(-18 55 55)">
          <rect x="14" y="42" width="78" height="44" rx="6" fill="#54c6a2" />
          <rect x="17" y="37" width="78" height="44" rx="6" fill="#a3f0ce" />
          <rect x="20" y="32" width="78" height="44" rx="6" fill="#e8fff0" />
          <path d="M34 38h49q0 7 8 7v18q-8 0-8 7H34q0-7-8-7V45q8 0 8-7Z" fill="#89e3bd" />
          <circle cx="59" cy="54" r="14" fill="#f5fff6" />
          <path d="M63 47h-6a4 4 0 000 8h4a3 3 0 010 6h-7m5-17v20M35 54h3m42 0h3" />
        </g>
      ) : tag === 'Truyền thông' ? (
        <g transform="rotate(-10 55 55)" stroke="#4f52a0">
          <rect x="21" y="42" width="70" height="48" rx="6" fill="#aaaaf4" />
          <rect x="21" y="42" width="70" height="43" rx="5" fill="#dbdbff" />
          <path d="M50 56v19l17-10Z" fill="#7879dc" />
          <path d="M21 42h70v11H21zM21 42l-3-11 67-16 3 11z" fill="#fff" />
          <path
            d="M29 42l8 11h11l-8-11zm24 0 8 11h11l-8-11zm24 0 8 11h6L83 42zM26 29l-4 12 11-2 4-13zm22-5-4 12 11-3 4-12zm22-5-4 12 11-3 4-12z"
            fill="#7374cc"
          />
        </g>
      ) : (
        <g stroke="#aa601b" transform="rotate(12 55 55)">
          <rect x="30" y="12" width="49" height="86" rx="10" fill="#f6b561" />
          <rect x="30" y="9" width="49" height="85" rx="10" fill="#fff8dc" />
          <path d="M47 15h14M50 87h9" />
          <path d="M46 43V32a9 9 0 0118 0v11" fill="none" strokeWidth="4" />
          <rect x="38" y="38" width="34" height="26" rx="5" fill="#ffca6b" />
          <path d="M55 49v6" strokeWidth="4" />
          <rect x="14" y="60" width="81" height="20" rx="7" fill="#fff" />
          {[0, 1, 2, 3, 4, 5].map((n) => (
            <circle key={n} cx={25 + n * 12} cy="70" r="2.1" fill="#aa601b" />
          ))}
        </g>
      )}
      <path d="M13 24h8m-4-4v8m74 55h10m-5-5v10" stroke="currentColor" fill="none" />
    </svg>
  )
}
export function Scenarios({
  onOpen,
  compact = false,
  tag = 'Tất cả',
  setTag,
}: {
  tag?: string
  setTag?: (tag: string) => void
  onOpen: (s: Scenario) => void
  compact?: boolean
}) {
  const list = compact
    ? scenarios.slice(0, 3)
    : scenarios.filter((s) => tag === 'Tất cả' || s.tag === tag)
  return (
    <section className="wrap samples">
      <div className="row">
        <h2>Tình huống mẫu</h2>
        {compact && (
          <a className="link" href="#mau">
            Xem tất cả <ArrowRight />
          </a>
        )}
      </div>
      {!compact && (
        <div className="filters">
          {['Tất cả', 'Giao dịch', 'Truyền thông', 'Tài khoản'].map((t) => (
            <button key={t} aria-pressed={tag === t} onClick={() => setTag?.(t)}>
              {t}
            </button>
          ))}
          {tag !== 'Tất cả' && (
            <button className="link" onClick={() => setTag?.('Tất cả')}>
              Xóa lọc
            </button>
          )}
          <Status message={list.length + ' tình huống'} />
        </div>
      )}
      <div className="cards">
        {list.map((s) => (
          <button
            className={
              'sample ' +
              (s.tag === 'Giao dịch' ? 'money' : s.tag === 'Truyền thông' ? 'film' : 'otp')
            }
            id={'case-' + s.id}
            onClick={() => onOpen(s)}
            key={s.id}
          >
            <Illustration tag={s.tag} />
            <span>
              <small>
                {s.tag}
                {!compact && ' · Mẫu ' + s.id}
              </small>
              <strong>{s.title}</strong>
              <span>{s.question}</span>
            </span>
            <ArrowUpRight />
          </button>
        ))}
      </div>
      {!compact && <TrialQueue onOpen={onOpen} />}
    </section>
  )
}

function TrialQueue({ onOpen }: { onOpen: (scenario: Scenario) => void }) {
  const [index, pick] = useState(0)
  const [consent, allow] = useState(false)
  const [job, transition] = useState<
    'idle' | 'queued' | 'running' | 'done' | 'cancelled' | 'failed'
  >('idle')
  const busy = job === 'queued' || job === 'running'
  const [fault, simulate] = useState(false)
  const scenario = scenarios[index]
  useEffect(() => {
    if (!busy) return
    const timer = window.setTimeout(
      () =>
        transition((state) =>
          state !== job ? state : state === 'queued' ? 'running' : fault ? 'failed' : 'done',
        ),
      job === 'queued' ? 1000 : 1500,
    )
    return () => clearTimeout(timer)
  }, [job, busy, fault])
  return (
    <details className="panel trial">
      <summary>Thử quy trình xử lý một video mẫu</summary>
      <div className="trial-body">
        <video
          key={scenario.id}
          src={'/samples/' + scenario.id + '.mp4'}
          controls
          playsInline
          preload="none"
          poster={'/samples/' + scenario.id + '.jpg'}
          aria-label="Xem trước tình huống mẫu"
        />
        <div>
          <label>
            Video dựng · 18 giây · Chỉ có phụ đề
            <select
              value={index}
              disabled={busy}
              onChange={(e) => {
                pick(+e.target.value)
                allow(false)
                transition('idle')
              }}
            >
              {scenarios.map((s, i) => (
                <option key={s.id} value={i}>
                  {s.title}
                </option>
              ))}
            </select>
          </label>
          <p>
            Thử các bước chờ, xử lý và hủy trước khi hỏi Vee. Không tải tệp lên máy chủ. Đổi trang
            sẽ hủy lượt đang chạy.
          </p>
          <p role="status">
            {
              {
                idle: 'Chưa bắt đầu',
                queued: 'Đang chờ xử lý mẫu',
                running: 'Đang xử lý mẫu',
                cancelled: 'Đã hủy lượt mẫu. Không tạo hồ sơ.',
                failed: 'Mô phỏng lỗi xử lý. Bỏ chọn thử lỗi để chạy lại.',
                done: 'Mẫu đã sẵn sàng. Mở hội thoại để tạo hồ sơ trong tab.',
              }[job]
            }
          </p>
          {job !== 'done' && (
            <>
              <label className="setting">
                <input
                  type="checkbox"
                  checked={consent}
                  disabled={busy}
                  onChange={(e) => allow(e.target.checked)}
                />
                Đồng ý chạy mô phỏng với video mẫu
              </label>
              <label className="setting">
                <input
                  type="checkbox"
                  checked={fault}
                  disabled={busy}
                  onChange={(e) => simulate(e.target.checked)}
                />
                Thử lỗi xử lý
              </label>
            </>
          )}
          {job === 'done' ? (
            <button className="primary" onClick={() => onOpen(scenario)}>
              Mở hội thoại với Vee
            </button>
          ) : busy ? (
            <button
              key="cancel"
              className="secondary"
              onClick={(e) => {
                if (e.detail > 1) return
                transition('cancelled')
                allow(false)
              }}
            >
              Hủy lượt mẫu
            </button>
          ) : (
            <button
              key="run"
              className="primary"
              disabled={!consent}
              onClick={(e) => {
                if (e.detail <= 1) transition('queued')
              }}
            >
              Chạy thử phân tích
            </button>
          )}
        </div>
      </div>
    </details>
  )
}
