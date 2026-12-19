import { useEffect, useRef, useState, type FormEvent } from 'react'
import {
  A,
  W,
  ApiError,
  call,
  type Staff,
  type Workspace,
  type Card,
  type Draft,
  type Build,
  type Report,
} from './knowledgeApi'
import './admin.css'
import './knowledge-desk.css'

const states: Record<string, string> = {
  PENDING_PRIVACY: 'Chờ kiểm riêng tư',
  DRAFT: 'Bản nháp',
  APPROVED: 'Đã duyệt',
  PUBLISHED: 'Đã phát hành',
  REJECTED: 'Đã loại',
  REVOKED: 'Đã thu hồi',
  QUEUED: 'Đang chờ',
  RUNNING: 'Đang quét',
  COMPLETED: 'Đã quét',
  FAILED: 'Quét chưa thành công',
}
const names: Record<string, string> = {
  editor: 'Biên tập',
  reviewer: 'Kiểm duyệt',
  publisher: 'Phát hành',
  operator: 'Vận hành',
}
const parts = (s: FormDataEntryValue | null) =>
  String(s ?? '')
    .split(/[,;\s]+/)
    .filter(Boolean)
const date = (s: string) => new Date(s).toLocaleString('vi-VN')

export default function KnowledgeDesk() {
  const [user, setUser] = useState<Staff>()
  const [data, show] = useState<Workspace>()
  const [tab, navigate] = useState('sources')
  const [selected, select] = useState('')
  const [chosen, choose] = useState<string[]>([])
  const [built, setBuild] = useState<Build>()
  const [confirmed, confirm] = useState(false)
  const [report, setReport] = useState<Report>()
  const [rollback, target] = useState('')
  const [busy, lock] = useState(false)
  const [message, tell] = useState('')
  const epoch = useRef(0)
  const controller = useRef<AbortController | null>(null)
  const identity = useRef(user)
  const busyRef = useRef(busy)
  identity.current = user
  busyRef.current = busy
  const keys = useRef(new Map<string, string>())
  const channel = useRef<BroadcastChannel | null>(null)
  const can = (role: string) => user?.capabilities.includes(role) ?? false
  function clear() {
    epoch.current++
    controller.current?.abort()
    setUser(undefined)
    show(undefined)
    setBuild(undefined)
    confirm(false)
    choose([])
    select('')
    target('')
    setReport(undefined)
    keys.current.clear()
    lock(false)
  }
  async function load(valid: () => boolean) {
    const current = await call<Staff>(A + '/auth/me', 'GET', undefined, identity.current)
    if (!valid()) return
    if (!current.capabilities.some((r) => r in names))
      throw new ApiError(403, 'Tài khoản chưa có quyền quản trị tri thức.')
    const result = await call<Workspace>(
      W + '/knowledge/workspace',
      'GET',
      undefined,
      current,
      undefined,
      undefined,
      controller.current?.signal,
    )
    if (!valid()) return
    if (identity.current && identity.current.id !== current.id) {
      show(undefined)
      setBuild(undefined)
      select('')
      choose([])
    }
    identity.current = current
    setUser(current)
    show(result)
  }
  async function run(task: (valid: () => boolean) => Promise<void>) {
    controller.current?.abort()
    controller.current = new AbortController()
    const version = ++epoch.current
    const valid = () => epoch.current === version && !controller.current?.signal.aborted
    lock(true)
    tell('')
    try {
      await task(valid)
    } catch (e) {
      if (!valid()) return
      show(undefined)
      setBuild(undefined)
      confirm(false)
      if (e instanceof ApiError && [401, 403].includes(e.status)) clear()
      tell(e instanceof ApiError ? e.message : 'Chưa kết nối được. Hãy tải lại để kiểm tra.')
      if (e instanceof ApiError && e.status === 409) {
        keys.current.clear()
        try {
          await load(valid)
        } catch {
          show(undefined)
        }
      }
    } finally {
      if (valid()) lock(false)
    }
  }
  function refresh() {
    void run(load)
  }
  function send<T>(path: string, body: object, method = 'POST', done?: (v: T) => void) {
    const signature = JSON.stringify([method, path, body])
    const key = keys.current.get(signature) ?? crypto.randomUUID()
    keys.current.set(signature, key)
    void run(async (valid) => {
      const result = await call<T>(
        W + path,
        method,
        body,
        identity.current,
        key,
        undefined,
        controller.current?.signal,
      )
      if (!valid()) return
      keys.current.delete(signature)
      await load(valid)
      if (valid()) {
        done?.(result)
        tell('Đã lưu trên máy chủ.')
      }
    })
  }
  useEffect(() => {
    void run(async (valid) => {
      try {
        await load(valid)
      } catch (e) {
        if (!(e instanceof ApiError && e.status === 401)) throw e
      }
    })
    const events = new BroadcastChannel('vetra-session')
    channel.current = events
    events.onmessage = clear
    const focus = () => {
      if (!document.hidden && !busyRef.current) refresh()
      else if (document.hidden) {
        controller.current?.abort()
        show(undefined)
        setBuild(undefined)
      }
    }
    window.addEventListener('focus', focus)
    document.addEventListener('visibilitychange', focus)
    const timer = setInterval(() => {
      if (identity.current && !document.hidden && !busyRef.current) refresh()
    }, 10000)
    return () => {
      epoch.current++
      controller.current?.abort()
      events.close()
      clearInterval(timer)
      window.removeEventListener('focus', focus)
      document.removeEventListener('visibilitychange', focus)
    }
  }, [])
  const signature = JSON.stringify([
    data?.current,
    data?.head_version,
    data?.sources.map((s) => [s.source_id, s.version]),
    data?.cards.map((c) => [c.card_id, c.version, c.state]),
  ])
  useEffect(() => {
    setBuild(undefined)
    confirm(false)
  }, [signature])
  function login(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    e.currentTarget.reset()
    void run(async (valid) => {
      const next = await call<Staff>(A + '/auth/login', 'POST', {
        handle: f.get('handle'),
        password: f.get('password'),
        otp: f.get('otp'),
      })
      if (!valid()) return
      identity.current = next
      channel.current?.postMessage('changed')
      await load(valid)
    })
  }
  function logout() {
    void run(async () => {
      await call(A + '/auth/logout', 'POST', {}, identity.current)
      clear()
      channel.current?.postMessage('changed')
    })
  }
  const card = data?.cards.find((c) => c.card_id === selected)
  function register(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    send('/knowledge/sources', {
      source_id: f.get('source_id'),
      rights_ref: f.get('rights_ref'),
      scope: f.get('scope'),
      provider_allowed: false,
      expires_at: new Date(String(f.get('expires_at'))).toISOString(),
      feed_id: f.get('feed_id'),
    })
  }
  function draft(e: FormEvent<HTMLFormElement>, card?: Card) {
    e.preventDefault()
    const f = new FormData(e.currentTarget)
    const document = data?.documents.find(
      (d) => d.document_id === (card?.draft?.document_id ?? f.get('document_id')),
    )
    if (!document) {
      tell('Hãy chọn tài liệu nguồn còn hiệu lực.')
      return
    }
    const next: Draft = {
      source_id: document.source_id,
      document_id: document.document_id,
      revision_hash: document.revision_hash,
      topic: String(f.get('topic')),
      title: String(f.get('title')),
      redacted_text: String(f.get('redacted_text')),
      required_facts: parts(f.get('required_facts')),
      excluded_facts: parts(f.get('excluded_facts')),
      negative_case: String(f.get('negative_case')),
      positive_case: String(f.get('positive_case')) || null,
      expires_at: new Date(String(f.get('expires_at'))).toISOString(),
      aliases: parts(f.get('aliases')),
      alias_fact: null,
      question_fact: String(f.get('question_fact')) || null,
      question: String(f.get('question')) || null,
    }
    send(
      card ? '/knowledge/proposals/' + card.card_id : '/knowledge/proposals',
      card ? { expected_version: card.version, draft: next } : next,
      card ? 'PUT' : 'POST',
    )
  }
  const review = (decision: string) =>
    card &&
    send('/knowledge/review', {
      card_id: card.card_id,
      expected_version: card.version,
      decision,
      reason:
        decision === 'PRIVACY_PASS'
          ? 'PRIVACY_CHECKED'
          : decision === 'APPROVE'
            ? 'TESTS_PASSED'
            : decision === 'REJECT'
              ? 'CONTENT_REJECTED'
              : 'NEEDS_CHANGES',
      ...(decision === 'APPROVE' && card.test_ref ? { test_ref: card.test_ref } : {}),
    })
  return (
    <main className="wrap knowledge-desk">
      <header className="op-header">
        <a className="brand" href="/#kiem-tra">
          Vệt
        </a>
        <span>Quản trị tri thức</span>
        <a href="#van-hanh">Vận hành</a>
        {user && <button onClick={logout}>Đăng xuất</button>}
      </header>
      {message && <p role="status">{message}</p>}
      {!user ? (
        <form className="panel op-login" onSubmit={login}>
          <h1>Đăng nhập quản trị tri thức</h1>
          <p>Dùng tài khoản nhân viên được cấp quyền và mã xác thực.</p>
          <label>
            Tên đăng nhập
            <input name="handle" required autoComplete="username" />
          </label>
          <label>
            Mật khẩu
            <input name="password" type="password" required autoComplete="current-password" />
          </label>
          <label>
            Mã xác thực
            <input
              name="otp"
              inputMode="numeric"
              pattern="[0-9]{6}"
              required
              autoComplete="one-time-code"
            />
          </label>
          <button className="primary" disabled={busy}>
            Đăng nhập
          </button>
        </form>
      ) : (
        <>
          <h1>Quản trị tri thức</h1>
          <p>
            {user.display_name} · {user.capabilities.map((r) => names[r] ?? r).join(' · ')}
          </p>
          <p>
            Nguồn đăng ký → kiểm riêng tư → kiểm thử → duyệt → phát hành. Bản đang dùng chỉ đổi khi
            phát hành thành công.
          </p>
          <div className="knowledge-tabs" role="group" aria-label="Khu vực tri thức">
            {[
              ['sources', 'Nguồn'],
              ['cards', 'Đề xuất'],
              ['releases', 'Phát hành'],
              ['feedback', 'Phản hồi'],
            ].map(([id, label]) => (
              <button key={id} aria-pressed={tab === id} onClick={() => navigate(id)}>
                {label}
              </button>
            ))}
            <button disabled={busy} onClick={refresh}>
              Tải lại dữ liệu
            </button>
          </div>
          {!data ? (
            <p role="status">{busy ? 'Đang đọc dữ liệu…' : 'Chưa đọc được dữ liệu.'}</p>
          ) : (
            <div aria-busy={busy}>
              <p className="knowledge-note">
                Nguồn hiện có: bộ tổng hợp phục vụ kiểm thử. Cập nhật {date(data.generated_at)}.
              </p>
              {data.truncated && <p>Đang hiển thị tối đa 100 mục mỗi nhóm.</p>}
              {tab === 'sources' && (
                <>
                  {can('editor') && (
                    <form className="panel block knowledge-form" onSubmit={register}>
                      <h2>Đăng ký nguồn</h2>
                      <label>
                        Mã nguồn
                        <input name="source_id" pattern="[A-Za-z0-9_-]{1,60}" required />
                      </label>
                      <label>
                        Tham chiếu quyền sử dụng
                        <input name="rights_ref" required placeholder="synthetic-fixture-v1" />
                      </label>
                      <label>
                        Phạm vi
                        <select name="scope">
                          <option value="INTERNAL">Nội bộ</option>
                          <option value="APPROVED_REFERENCE">Tham chiếu đã duyệt</option>
                        </select>
                      </label>
                      <label>
                        Connector
                        <select name="feed_id">
                          {data.connectors.map((c) => (
                            <option key={c.id} value={c.id}>
                              {c.label}
                            </option>
                          ))}
                        </select>
                      </label>
                      <label>
                        Hạn sử dụng
                        <input name="expires_at" type="datetime-local" required />
                      </label>
                      <button className="primary" disabled={busy}>
                        Đăng ký nguồn
                      </button>
                    </form>
                  )}
                  {data.sources.map((s) => (
                    <article className="panel block" key={s.source_id}>
                      <h2>Nguồn {s.source_id}</h2>
                      <p>
                        {s.enabled ? 'Đang có hiệu lực' : 'Đã ngừng'} · Phiên bản {s.version} · Hạn{' '}
                        {date(s.expires_at)}
                      </p>
                      <p>Quyền · {s.rights_ref}</p>
                      <div className="knowledge-actions">
                        {can('editor') && (
                          <>
                            <button
                              disabled={busy || !s.enabled}
                              onClick={() =>
                                send('/knowledge/scan', {
                                  source_id: s.source_id,
                                })
                              }
                            >
                              Quét nguồn {s.source_id}
                            </button>
                            <button
                              disabled={busy}
                              onClick={() =>
                                send(
                                  '/knowledge/sources/' + s.source_id,
                                  {
                                    expected_version: s.version,
                                    rights_ref: s.rights_ref,
                                    scope: s.scope,
                                    expires_at: s.expires_at,
                                    enabled: !s.enabled,
                                  },
                                  'PUT',
                                )
                              }
                            >
                              {s.enabled ? 'Ngừng nguồn' : 'Bật lại nguồn'}
                            </button>
                          </>
                        )}
                        {can('publisher') && (
                          <button
                            disabled={busy}
                            onClick={() =>
                              send('/knowledge/revoke', {
                                target_kind: 'SOURCE',
                                target_id: s.source_id,
                                expected_version: s.version,
                                reason: 'SOURCE_WITHDRAWN',
                              })
                            }
                          >
                            Thu hồi nguồn {s.source_id}
                          </button>
                        )}
                      </div>
                    </article>
                  ))}
                  <section className="panel block">
                    <h2>Tác vụ quét</h2>
                    {!data.jobs.length && <p>Chưa có tác vụ.</p>}
                    {data.jobs.map((j) => (
                      <p key={j.job_id}>
                        {states[j.state]} · Nhận {j.received} · Trùng {j.duplicate} · Cách ly{' '}
                        {j.quarantined}
                      </p>
                    ))}
                  </section>
                </>
              )}
              {tab === 'cards' && (
                <>
                  <div className="knowledge-grid">
                    <section className="panel block">
                      <h2>Đề xuất</h2>
                      {!data.cards.length && <p>Quét nguồn để nhận đề xuất.</p>}
                      {data.cards.map((c) => (
                        <button
                          className="knowledge-card"
                          key={c.card_id}
                          aria-pressed={c.card_id === selected}
                          onClick={() => {
                            select(c.card_id)
                            setReport(undefined)
                          }}
                        >
                          <b>{c.draft?.title ?? 'Nội dung không còn được phục vụ'}</b>
                          <span>
                            {states[c.state]} · v{c.version} · {c.source_id}
                          </span>
                        </button>
                      ))}
                    </section>
                    {card && (
                      <section className="panel block" key={card.card_id}>
                        <h2>Rà đề xuất</h2>
                        <p>
                          {states[card.state]} · Phiên bản {card.version}
                        </p>
                        {!card.draft ? (
                          <p>Nội dung đã bị ngừng phục vụ hoặc thu hồi.</p>
                        ) : (
                          <>
                            <h3>{card.draft.title}</h3>
                            <p>{card.draft.redacted_text}</p>
                            <p>
                              Mã bắt buộc · {card.draft.required_facts.join(', ')}; mã loại trừ ·{' '}
                              {card.draft.excluded_facts.join(', ') || 'Không có'}
                            </p>
                            {can('reviewer') && (
                              <>
                                <div className="knowledge-actions">
                                  <button
                                    disabled={
                                      busy || card.is_author || card.state !== 'PENDING_PRIVACY'
                                    }
                                    onClick={() => review('PRIVACY_PASS')}
                                  >
                                    Xác nhận đã kiểm riêng tư
                                  </button>
                                  <button
                                    disabled={
                                      busy ||
                                      card.is_author ||
                                      !['DRAFT', 'PENDING_PRIVACY', 'APPROVED'].includes(card.state)
                                    }
                                    onClick={() => review('REJECT')}
                                  >
                                    Loại đề xuất
                                  </button>
                                </div>
                                <form
                                  className="knowledge-form"
                                  onSubmit={(e) => {
                                    e.preventDefault()
                                    const f = new FormData(e.currentTarget)
                                    send<Report>(
                                      '/knowledge/test',
                                      {
                                        card_id: card.card_id,
                                        expected_version: card.version,
                                        positive_case: f.get('positive_case'),
                                        negative_case: f.get('negative_case'),
                                      },
                                      'POST',
                                      setReport,
                                    )
                                  }}
                                  key={card.card_id + ':' + card.version}
                                >
                                  <h3>Kiểm thử thẻ</h3>
                                  <p>Dùng mã phân cách bằng dấu phẩy; NONE biểu thị không có mã.</p>
                                  <label>
                                    Ca dương
                                    <input
                                      name="positive_case"
                                      defaultValue={card.draft.positive_case ?? ''}
                                      required
                                    />
                                  </label>
                                  <label>
                                    Ca loại trừ
                                    <input
                                      name="negative_case"
                                      defaultValue={card.draft.negative_case}
                                      required
                                    />
                                  </label>
                                  <button disabled={busy || card.state !== 'DRAFT'}>
                                    Chạy kiểm thử
                                  </button>
                                </form>
                                {report?.card_id === card.card_id && (
                                  <p role="status">
                                    {report.passed ? 'Kiểm thử đạt' : 'Kiểm thử chưa đạt'} ·{' '}
                                    {report.checks.join(' · ')}
                                  </p>
                                )}
                                <div className="knowledge-actions">
                                  <button
                                    className="primary"
                                    disabled={
                                      busy ||
                                      card.is_author ||
                                      card.state !== 'DRAFT' ||
                                      !card.test_ref ||
                                      !card.test_passed
                                    }
                                    onClick={() => review('APPROVE')}
                                  >
                                    Duyệt đề xuất
                                  </button>
                                  <button
                                    disabled={
                                      busy ||
                                      card.is_author ||
                                      !['APPROVED', 'REJECTED', 'DRAFT'].includes(card.state)
                                    }
                                    onClick={() => review('RETURN_DRAFT')}
                                  >
                                    Trả lại bản nháp
                                  </button>
                                </div>
                                {card.is_author && <p>Người soạn cần một người duyệt khác.</p>}
                              </>
                            )}
                            {can('editor') && (
                              <details>
                                <summary>Chỉnh sửa nội dung</summary>
                                <DraftForm data={data} card={card} busy={busy} submit={draft} />
                              </details>
                            )}
                          </>
                        )}
                      </section>
                    )}
                  </div>
                  {can('editor') && (
                    <details className="panel block">
                      <summary>Tạo đề xuất từ tài liệu đã thu nhận</summary>
                      <DraftForm data={data} busy={busy} submit={draft} />
                    </details>
                  )}
                  <section className="panel block">
                    <h2>Chủ đề người dùng đồng ý góp</h2>
                    <p>
                      Số đóng góp chỉ gợi ý nghiên cứu. Thẻ vẫn cần nguồn độc lập và quy trình
                      duyệt.
                    </p>
                    {data.topics.map((t) => (
                      <p key={t.topic_code + t.evidence_group}>
                        {t.topic_code} · {t.count} hồ sơ
                      </p>
                    ))}
                  </section>
                </>
              )}
              {tab === 'releases' && (
                <>
                  {can('publisher') && (
                    <section className="panel block">
                      <h2>Dựng bản phát hành</h2>
                      {data.cards
                        .filter((c) => c.available && ['APPROVED', 'PUBLISHED'].includes(c.state))
                        .map((c) => (
                          <label className="knowledge-choice" key={c.card_id}>
                            <input
                              type="checkbox"
                              checked={chosen.includes(c.card_id)}
                              onChange={(e) => {
                                choose((ids) =>
                                  e.target.checked
                                    ? [...ids, c.card_id]
                                    : ids.filter((id) => id !== c.card_id),
                                )
                                setBuild(undefined)
                                confirm(false)
                              }}
                            />
                            {c.draft?.title} · v{c.version}
                          </label>
                        ))}
                      <button
                        disabled={busy || !chosen.length}
                        onClick={() =>
                          send<Build>(
                            '/knowledge/build',
                            {
                              expected_current: data.current,
                              card_ids: chosen,
                            },
                            'POST',
                            setBuild,
                          )
                        }
                      >
                        Dựng bản để kiểm tra
                      </button>
                      {built && (
                        <div className="knowledge-build">
                          <h3>Bản dựng chờ phát hành</h3>
                          <p>
                            {built.card_ids.length} thẻ · Hết hạn {date(built.expires_at)}
                          </p>
                          <p>
                            Mã đối chiếu · <code>{built.manifest_hash}</code>
                          </p>
                          <label className="knowledge-choice">
                            <input
                              type="checkbox"
                              checked={confirmed}
                              onChange={(e) => confirm(e.target.checked)}
                            />
                            Tôi đã kiểm tra danh sách thẻ và bản dựng
                          </label>
                          <button
                            className="primary"
                            disabled={busy || !confirmed}
                            onClick={() =>
                              send(
                                '/knowledge/publish',
                                {
                                  expected_current: built.expected_current,
                                  card_ids: built.card_ids,
                                  manifest_hash: built.manifest_hash,
                                  question_bank_hash: built.question_bank_hash,
                                  index_hash: built.index_hash,
                                  test_ref: built.test_ref,
                                },
                                'POST',
                                () => {
                                  setBuild(undefined)
                                  confirm(false)
                                },
                              )
                            }
                          >
                            Phát hành bản dựng
                          </button>
                        </div>
                      )}
                    </section>
                  )}
                  <section className="panel block">
                    <h2>Lịch sử phát hành</h2>
                    {!data.releases.length && <p>Chưa có bản phát hành.</p>}
                    {data.releases.map((r) => (
                      <article className="knowledge-release" key={r.release_id}>
                        <h3>
                          Bản {r.release_id.slice(0, 8)} {r.active ? '· Hiện hành' : ''}
                        </h3>
                        <p>{date(r.published_at)}</p>
                        <code>{r.manifest_hash}</code>
                        {can('publisher') && (
                          <div className="knowledge-actions">
                            <button
                              disabled={busy || r.active}
                              onClick={() => target(r.release_id)}
                            >
                              Chọn quay lui về bản này
                            </button>
                            <button
                              disabled={busy}
                              onClick={() =>
                                send('/knowledge/revoke', {
                                  target_kind: 'RELEASE',
                                  target_id: r.release_id,
                                  expected_version: data.head_version,
                                  reason: 'INCORRECT_CONTENT',
                                })
                              }
                            >
                              Thu hồi bản
                            </button>
                          </div>
                        )}
                      </article>
                    ))}
                    {rollback && (
                      <div className="knowledge-build">
                        <p>Quay lui về {rollback}. Danh sách thu hồi vẫn có hiệu lực.</p>
                        <button
                          disabled={busy}
                          onClick={() =>
                            send(
                              '/knowledge/rollback',
                              {
                                target_release_id: rollback,
                                expected_current: data.current,
                                reason: 'NEEDS_CHANGES',
                              },
                              'POST',
                              () => target(''),
                            )
                          }
                        >
                          Xác nhận quay lui
                        </button>
                        <button onClick={() => target('')}>Hủy quay lui</button>
                      </div>
                    )}
                  </section>
                  {can('publisher') && (
                    <section className="panel block">
                      <h2>Thu hồi thẻ</h2>
                      {data.cards
                        .filter((c) => c.state === 'PUBLISHED')
                        .map((c) => (
                          <p key={c.card_id}>
                            {c.draft?.title}
                            <button
                              disabled={busy}
                              onClick={() =>
                                send('/knowledge/revoke', {
                                  target_kind: 'CARD',
                                  target_id: c.card_id,
                                  expected_version: c.version,
                                  reason: 'INCORRECT_CONTENT',
                                })
                              }
                            >
                              Thu hồi thẻ {c.card_id.slice(0, 8)}
                            </button>
                          </p>
                        ))}
                    </section>
                  )}
                </>
              )}
              {tab === 'feedback' && (
                <section className="panel block">
                  <h2>Rà phản hồi</h2>
                  <p>Rà phản hồi không tự tạo thẻ hoặc bật quyền góp dữ liệu.</p>
                  {!data.feedback.length && <p>Chưa có phản hồi còn hiệu lực.</p>}
                  {data.feedback.map((f) => (
                    <article key={f.event_id}>
                      <p>
                        {f.target} · {f.reason} · {f.review_state}
                      </p>
                      {can('reviewer') && (
                        <div className="knowledge-actions">
                          {[
                            ['REVIEWED', 'Đã xem'],
                            ['REJECTED', 'Loại phản hồi'],
                            ['NEEDS_RESEARCH', 'Cần nghiên cứu'],
                          ].map(([outcome, label]) => (
                            <button
                              key={outcome}
                              disabled={busy}
                              onClick={() =>
                                send('/feedback/review', {
                                  event_id: f.event_id,
                                  expected_version: f.version,
                                  outcome,
                                })
                              }
                            >
                              {label}
                            </button>
                          ))}
                        </div>
                      )}
                    </article>
                  ))}
                </section>
              )}
            </div>
          )}
        </>
      )}
    </main>
  )
}

function DraftForm({
  data,
  card,
  busy,
  submit,
}: {
  data: Workspace
  card?: Card
  busy: boolean
  submit: (e: FormEvent<HTMLFormElement>, card?: Card) => void
}) {
  const d = card?.draft
  const local = (value: string) => {
    const t = new Date(value)
    return new Date(t.getTime() - t.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
  }
  return (
    <form
      className="knowledge-form"
      key={card ? card.card_id + ':' + card.version : 'new'}
      onSubmit={(e) => submit(e, card)}
    >
      {!card && (
        <label>
          Tài liệu nguồn
          <select name="document_id" required>
            {data.documents
              .filter((doc) => !data.cards.some((c) => c.draft?.document_id === doc.document_id))
              .map((doc) => (
                <option key={doc.document_id} value={doc.document_id}>
                  {doc.source_id} · {doc.external_id} · {doc.privacy_state}
                </option>
              ))}
          </select>
        </label>
      )}
      <label>
        Tiêu đề
        <input name="title" defaultValue={d?.title ?? ''} required maxLength={120} />
      </label>
      <label>
        Nội dung đã lược thông tin riêng
        <textarea
          name="redacted_text"
          defaultValue={d?.redacted_text ?? ''}
          required
          maxLength={2000}
        />
      </label>
      <label>
        Mã chủ đề
        <input name="topic" defaultValue={d?.topic ?? 'FIRST'} required />
      </label>
      <label>
        Mã bắt buộc
        <input
          name="required_facts"
          defaultValue={d?.required_facts.join(',') ?? 'FIRST,PRESS'}
          required
        />
      </label>
      <label>
        Mã loại trừ
        <input name="excluded_facts" defaultValue={d?.excluded_facts.join(',') ?? ''} />
      </label>
      <label>
        Alias gợi ý
        <input name="aliases" defaultValue={d?.aliases.join(',') ?? 'FIRST'} />
      </label>
      <label>
        Ca dương
        <input name="positive_case" defaultValue={d?.positive_case ?? 'FIRST,PRESS'} />
      </label>
      <label>
        Ca loại trừ
        <input name="negative_case" defaultValue={d?.negative_case ?? 'FIRST'} required />
      </label>
      <label>
        Mã câu hỏi
        <input name="question_fact" defaultValue={d?.question_fact ?? ''} />
      </label>
      <label>
        Câu hỏi
        <textarea name="question" defaultValue={d?.question ?? ''} maxLength={350} />
      </label>
      <label>
        Hạn thẻ
        <input
          name="expires_at"
          type="datetime-local"
          defaultValue={d ? local(d.expires_at) : ''}
          required
        />
      </label>
      <p>Sửa nội dung sẽ yêu cầu kiểm riêng tư và chạy test lại.</p>
      <button disabled={busy} className="primary">
        {card ? 'Lưu bản sửa' : 'Tạo đề xuất'}
      </button>
    </form>
  )
}
