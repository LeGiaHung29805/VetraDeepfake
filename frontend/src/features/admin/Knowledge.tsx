import { useState } from 'react'
import { matches, type Advice, type Card } from '../../shared/context'
import { CheckCircle2, Search } from 'lucide-react'
export type Desk = {
  data: Advice
  save: (patch: Partial<Advice>, message: string) => void
  role: string
  open: (section: string) => void
}
const blank: Card = {
  id: '',
  title: '',
  source: 'S01',
  positive: '',
  negative: '',
  keywords: [],
  body: '',
  status: 'Bản nháp',
}
export function Knowledge({ data, save, role, open }: Desk) {
  const [id, select] = useState('K05'),
    [filter, search] = useState(''),
    [draft, setDraft] = useState<Card>(),
    [example, setExample] = useState(''),
    [checked, check] = useState(false)
  const list = data.cards.filter((c) =>
    (c.title + c.id + c.status + c.source).toLowerCase().includes(filter.toLowerCase()),
  )
  const c = list.find((x) => x.id === id) ?? list[0]
  const editor = role === 'Biên tập',
    review = role === 'Kiểm duyệt'
  const update = (patch: Partial<Card>, msg: string) => {
    save(
      { cards: data.cards.map((x) => (x.id === c.id ? { ...x, ...patch } : x)) },
      c.id + ' · ' + msg,
    )
    check(false)
  }
  const valid = c && matches(c, c.positive) && !matches(c, c.negative)
  if (draft && editor)
    return (
      <form
        className="panel block"
        onSubmit={(e) => {
          e.preventDefault()
          if (
            !draft.keywords.some((x) => x.trim()) ||
            ![draft.title, draft.positive, draft.negative, draft.body].every((t) => t.trim())
          )
            return
          const next = {
            ...draft,
            id:
              draft.id ||
              'K' +
                String(1 + Math.max(...data.cards.map((x) => Number(x.id.slice(1))))).padStart(
                  2,
                  '0',
                ),
            keywords: draft.keywords.map((k) => k.trim()).filter(Boolean),
            tested: false,
          }
          save(
            { cards: [next, ...data.cards.filter((x) => x.id !== next.id)] },
            'Lưu nháp ' + next.id,
          )
          select(next.id)
          setDraft(undefined)
          search('')
          check(false)
        }}
      >
        <h2>Biên tập thẻ</h2>
        <label>
          Nguồn có quyền
          <select
            value={draft.source}
            onChange={(e) => setDraft({ ...draft, source: e.target.value })}
          >
            {data.sources
              .filter((x) => x.allowed)
              .map((x) => (
                <option value={x.id} key={x.id}>
                  {x.id} · {x.name}
                </option>
              ))}
          </select>
        </label>
        {(
          [
            ['title', 'Tên thẻ'],
            ['body', 'Hướng dẫn'],
            ['positive', 'Câu khẳng định'],
            ['negative', 'Câu phủ định'],
          ] as const
        ).map(([key, label]) => (
          <label key={key}>
            {label}
            <input
              required
              pattern=".*\S.*"
              value={draft[key]}
              onChange={(e) => setDraft({ ...draft, [key]: e.target.value })}
            />
          </label>
        ))}
        <label>
          Cụm từ, phân cách bằng dấu phẩy
          <input
            required
            value={draft.keywords.join(',')}
            onChange={(e) => setDraft({ ...draft, keywords: e.target.value.split(',') })}
          />
        </label>
        <button className="primary">Lưu bản nháp</button>{' '}
        <button type="button" className="secondary" onClick={() => setDraft(undefined)}>
          Hủy
        </button>
      </form>
    )
  return (
    <>
      <div className="row">
        <label className="search">
          <Search />
          <input
            placeholder="Tìm theo tên, mã, trạng thái"
            aria-label="Tìm thẻ"
            value={filter}
            onChange={(e) => {
              search(e.target.value)
              check(false)
              setExample('')
            }}
          />
        </label>
        {editor && (
          <button className="primary" onClick={() => setDraft(blank)}>
            Thêm bản nháp
          </button>
        )}
      </div>
      <div className="library">
        <div className="panel list">
          {list.map((x) => (
            <button
              key={x.id}
              aria-pressed={x.id === c?.id}
              onClick={() => {
                select(x.id)
                check(false)
                setExample('')
              }}
            >
              <small>
                {x.id} · {x.source}
              </small>
              <b>{x.title}</b>
              <span>
                {data.releases[data.version - 1].includes(x.id) && x.status !== 'Đã rút'
                  ? 'Đã phát hành'
                  : x.status}
              </span>
            </button>
          ))}
          {!list.length && <p>Không tìm thấy thẻ.</p>}
        </div>
        {c && (
          <section className="panel block">
            <span className="badge">
              {c.id} · {c.status}
            </span>
            <h2>{c.title}</h2>
            <p>
              {data.sources.find((x) => x.id === c.source)?.name} · {c.keywords.join(' / ')}
            </p>
            <blockquote>{c.body}</blockquote>
            {c.id === 'K05' && (
              <p>Chỉ khớp khi cùng có mục đích lấy lại tài khoản và yêu cầu trả phí trước.</p>
            )}
            {c.status === 'Thiếu quyền' ? (
              <p className="error">Chưa được cấp quyền sử dụng nguồn. Đã khóa duyệt và xuất bản.</p>
            ) : c.status === 'Chờ riêng tư' ? (
              <>
                <p>Kiểm tra tài liệu đã loại dữ liệu nhận diện và đủ quyền.</p>
                {editor && (
                  <button
                    className="secondary"
                    onClick={() => update({ status: 'Bản nháp' }, 'Đã xét riêng tư')}
                  >
                    Xác nhận đã xét riêng tư
                  </button>
                )}
              </>
            ) : (
              <>
                <h3>Kiểm thử và duyệt</h3>
                <p>Khẳng định · {c.positive}</p>
                <p>Phủ định · {c.negative}</p>
                <label>
                  Thử câu khác
                  <input
                    placeholder="Nhập câu kiểm thử"
                    value={example}
                    onChange={(e) => setExample(e.target.value)}
                  />
                </label>
                {example && (
                  <p role="status">{matches(c, example) ? 'Khớp điều kiện' : 'Không khớp'}</p>
                )}
                {c.status === 'Bản nháp' && editor && (
                  <button className="secondary" onClick={() => setDraft(c)}>
                    Sửa thẻ
                  </button>
                )}
                {c.status === 'Bản nháp' && review && (
                  <>
                    <button
                      className="secondary"
                      onClick={() =>
                        update({ tested: true }, valid ? 'Kiểm thử đạt' : 'Kiểm thử lỗi')
                      }
                    >
                      Chạy kiểm thử
                    </button>
                    {c.tested && (
                      <>
                        <p role="status">
                          {valid ? 'Đạt cả hai đối chứng' : 'Chưa đạt. Cần biên tập lại.'}
                        </p>
                        {valid && (
                          <label className="setting">
                            <input
                              type="checkbox"
                              checked={checked}
                              onChange={(e) => check(e.target.checked)}
                            />
                            Tôi đã đối chiếu nguồn và phản ví dụ
                          </label>
                        )}
                        <button
                          className="primary"
                          disabled={!checked || !valid}
                          onClick={() => update({ status: 'Đã duyệt' }, 'Đã duyệt')}
                        >
                          <CheckCircle2 />
                          Duyệt thẻ
                        </button>{' '}
                        <button
                          className="secondary"
                          onClick={() => update({ status: 'Từ chối' }, 'Từ chối')}
                        >
                          Từ chối
                        </button>
                      </>
                    )}
                  </>
                )}
                {c.status === 'Đã duyệt' && (
                  <button className="link" onClick={() => open('Phát hành')}>
                    Xem phát hành →
                  </button>
                )}
              </>
            )}
          </section>
        )}
      </div>
    </>
  )
}
export function Sources({ data, save, role, open, scan }: Desk & { scan: (id: string) => void }) {
  const [name, setName] = useState(''),
    [rights, setRights] = useState(false)
  return (
    <section className="panel block">
      <h2>Nguồn thu thập</h2>
      <p>
        Quét tài liệu mẫu trong tab. Nguồn mới chỉ được ghi vào danh mục, chưa có trình thu thập
        trực tuyến.
      </p>
      {role === 'Biên tập' && (
        <form
          className="row"
          onSubmit={(e) => {
            e.preventDefault()
            if (!name.trim()) return
            const id = 'S' + String(data.sources.length + 1).padStart(2, '0')
            save(
              { sources: [...data.sources, { id, name: name.trim(), allowed: rights, scans: 0 }] },
              'Đăng ký ' + id,
            )
            setName('')
            setRights(false)
          }}
        >
          <input
            aria-label="Tên nguồn"
            placeholder="Tên nguồn mới"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <label className="setting">
            <input type="checkbox" checked={rights} onChange={(e) => setRights(e.target.checked)} />
            Có quyền
          </label>
          <button className="primary">Đăng ký</button>
        </form>
      )}
      {data.sources.map((s) => (
        <div key={s.id} className="line row">
          <b>
            {s.id} · {s.name}
          </b>
          <span>{s.allowed ? 'Đủ quyền' : 'Thiếu quyền'}</span>
          {s.allowed && (
            <>
              <span>
                Đã quét {s.scans}{' '}
                {s.id === 'S03'
                  ? '· Trùng ' + Math.max(0, s.scans - 1)
                  : s.scans
                    ? '· Không có nội dung mẫu mới'
                    : ''}
              </span>
              {role === 'Biên tập' && (
                <button className="secondary" onClick={() => scan(s.id)}>
                  Quét thử {s.id}
                </button>
              )}
            </>
          )}
        </div>
      ))}
      {role === 'Biên tập' && (
        <button
          className="secondary"
          onClick={() =>
            save({ scheduled: !data.scheduled }, data.scheduled ? 'Dừng lịch' : 'Bật lịch S03')
          }
        >
          {data.scheduled ? 'Dừng lịch' : 'Quét S03 mỗi 30 giây'}
        </button>
      )}{' '}
      <button className="link" onClick={() => open('Kho tri thức')}>
        Về kho tri thức →
      </button>
    </section>
  )
}
export function Releases({ data, save, role }: Desk) {
  const [pending, setPending] = useState<{ label: string; info: string; patch: Partial<Advice> }>()
  const [reason, chooseReason] = useState('Đã rà soát nội dung')
  const live = data.releases[data.version - 1]
  const allowed = data.cards.filter((c) => c.status === 'Đã duyệt')
  const can = role === 'Xuất bản'
  return (
    <section className="panel block">
      <h2>Bản hiện hành · R{data.version}</h2>
      <p>Hồ sơ đang mở giữ bản đã ghim. Thu hồi chặn thẻ trên mọi phiên bản.</p>
      {allowed.map((c) => {
        const active = live.includes(c.id),
          issued = data.releases.some((r) => r.includes(c.id))
        return (
          <div className="line row" key={c.id}>
            <strong>
              {c.id} · {c.title}
            </strong>
            <span>{active ? 'Đang dùng' : 'Đã duyệt'}</span>
            {can && !active && (
              <button
                className="primary"
                onClick={() =>
                  setPending({
                    label: 'Xuất bản ' + c.id,
                    info: 'Tạo R' + (data.releases.length + 1) + ' cho hồ sơ mới.',
                    patch: {
                      releases: [
                        ...data.releases,
                        [...live.filter((id) => allowed.some((x) => x.id === id)), c.id],
                      ],
                      version: data.releases.length + 1,
                    },
                  })
                }
              >
                Xuất bản {c.id}
              </button>
            )}
            {can && issued && (
              <button
                className="danger"
                onClick={() =>
                  setPending({
                    label: 'Thu hồi ' + c.id,
                    info: 'Thẻ sẽ bị chặn ngay cả khi mở lại bản cũ.',
                    patch: {
                      cards: data.cards.map((x) =>
                        x.id === c.id ? { ...x, status: 'Đã rút' } : x,
                      ),
                    },
                  })
                }
              >
                Thu hồi {c.id}
              </button>
            )}
          </div>
        )
      })}
      {pending && (
        <div className="notice" role="group">
          <b>{pending.label}</b>
          <p>
            Đang dùng R{data.version}. {pending.info}
          </p>
          <label>
            Lý do thay đổi
            <select value={reason} onChange={(e) => chooseReason(e.target.value)}>
              {[
                'Đã rà soát nội dung',
                'Nguồn thay đổi',
                'Rủi ro riêng tư',
                'Khắc phục sự cố',
                'Diễn tập',
              ].map((r) => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </label>
          <button
            className="primary"
            onClick={() => {
              save(pending.patch, pending.label + ' · ' + reason)
              setPending(undefined)
            }}
          >
            Xác nhận
          </button>{' '}
          <button className="secondary" onClick={() => setPending(undefined)}>
            Hủy
          </button>
        </div>
      )}
      <h3>Lịch sử phát hành</h3>
      <a
        className="link"
        href={
          'data:application/json;charset=utf-8,' +
          encodeURIComponent(
            JSON.stringify({
              active: data.version,
              releases: data.releases,
              revoked: data.cards.filter((x) => x.status === 'Đã rút').map((x) => x.id),
            }),
          )
        }
        download="vet-phat-hanh.json"
      >
        Xuất danh sách phiên bản
      </a>
      {data.releases.map((ids, i) => (
        <div className="line row" key={i}>
          <b>R{i + 1}</b>
          <span>
            {ids
              .map((id) => (allowed.some((c) => c.id === id) ? id : id + ' (đã rút)'))
              .join(' · ')}
          </span>
          {can && i + 1 !== data.version && (
            <button
              className="secondary"
              onClick={() =>
                setPending({
                  label: 'Đổi sang R' + (i + 1),
                  info: 'Áp dụng cho lần kiểm tra sau. Thẻ bị rút vẫn bị khóa.',
                  patch: { version: i + 1 },
                })
              }
            >
              Đổi sang R{i + 1}
            </button>
          )}
        </div>
      ))}
    </section>
  )
}
