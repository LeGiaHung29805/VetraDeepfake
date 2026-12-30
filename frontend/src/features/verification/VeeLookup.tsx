import { useEffect, useRef, useState } from 'react'
import { call, W, type User } from '../history/server'
import type { RagOffer, Session } from './veeSession'

type Answer = {
  version: number
  release: string
  binding: string
  code: string
  status: 'GROUNDED' | 'ABSTAIN' | 'FALLBACK'
  reason: string
  sources: { reference: string; title: string; excerpt: string }[]
}

const stage = {
  NOT_STARTED: 'Chưa bắt đầu',
  PREPARING: 'Đang chuẩn bị',
  DONE: 'Đã chia sẻ',
}

const fallback = 'Chưa thể kiểm tra nguồn. Bạn vẫn có thể dùng hướng dẫn của Vee và chốt hồ sơ.'

export function VeeLookup({
  view, user, offer,
}: { view: Session; user: User; offer: RagOffer }) {
  const [selection, select] = useState('')
  const [answer, present] = useState<{ text: string; data: Answer }>()
  const [note, notify] = useState('')
  const [waiting, wait] = useState(false)
  const pending = useRef<AbortController | null>(null)
  const used = useRef(new Set<string>())
  const choices = offer.questions.filter(q => !used.current.has(q.code))
  const selected = choices.find(q => q.code === selection)
  const path = W + '/vee/v2/sessions/' + encodeURIComponent(view.request_id)

  useEffect(() => () => pending.current?.abort(), [])
  useEffect(() => {
    if (!answer) return
    const timer = window.setTimeout(() => present(undefined), 30_000)
    return () => window.clearTimeout(timer)
  }, [answer])

  async function lookup() {
    if (!selected || pending.current || document.hidden || !view.context) return
    const { code, text } = selected
    if (used.current.has(code)) return
    const controller = new AbortController()
    pending.current = controller
    used.current.add(code)
    select('')
    present(undefined)
    notify('')
    wait(true)
    const request = {
      expected_version: view.version, bundle_digest: view.bundle_digest,
      binding: view.context.binding, release: offer.release, code,
    }
    try {
      const data = await call<Answer>(path + '/rag-lookup', 'POST', request, user,
        crypto.randomUUID(), undefined, controller.signal)
      if (data.code !== code || data.version !== view.version || data.release !== offer.release
        || data.binding !== request.binding || data.status === 'FALLBACK') {
        notify(data.reason === 'TIMEOUT' ? 'Đã hết thời gian tra cứu. ' + fallback : fallback)
        return
      }
      // A different tab can finalize or replace a fact during transport.
      const fresh = await call<Session>(path, 'GET', undefined, undefined, undefined, undefined, controller.signal)
      if (fresh.request_id !== view.request_id || fresh.state !== 'ACTIVE' || fresh.version !== view.version
        || fresh.context?.binding !== request.binding || fresh.bundle_digest !== request.bundle_digest
        || fresh.rag?.release !== offer.release || fresh.rag.stage !== offer.stage
        || fresh.decision.action !== 'VERIFY' || fresh.decision.rule !== 'R08') {
        notify('Hồ sơ hoặc nguồn vừa thay đổi. Hãy tải lại hồ sơ để kiểm tra.')
        return
      }
      if (!document.hidden && !controller.signal.aborted) present({ text, data })
    } catch {
      if (!controller.signal.aborted) notify(fallback)
    } finally {
      pending.current = null
      if (!controller.signal.aborted) wait(false)
    }
  }

  if (!choices.length && !answer && !waiting && !note) return null
  return (
    <section className="vee-lookup" aria-labelledby="vee-lookup-title">
      <div className="vee-lookup-heading">
        <small>Tra cứu thực hành · {stage[offer.stage]}</small>
        <h3 id="vee-lookup-title">Hướng dẫn trong {offer.interface}</h3>
      </div>
      {choices.length > 0 && (
        <>
          <p>{offer.mode === 'GEMINI'
            ? 'Gemini chỉ nhận câu mẫu và nội dung thực hành. Video và lời khai ở lại máy.'
            : 'Chế độ kiểm thử cục bộ. Dữ liệu minh họa không gửi đến Gemini.'}</p>
          <fieldset disabled={waiting}>
            <legend>Chọn một câu để tra cứu</legend>
            {choices.map(q => (
              <label key={q.code}>
                <input type="radio" name="vee-lookup" checked={selection === q.code}
                  onChange={() => { select(q.code); present(undefined); notify('') }} />
                <span>{q.text}</span>
              </label>
            ))}
          </fieldset>
          <button type="button" className="secondary" disabled={!selected || waiting}
            onClick={() => void lookup()}>
            {offer.mode === 'GEMINI' ? 'Tra cứu với Gemini' : 'Tra cứu thử'}
          </button>
        </>
      )}
      <div role="status" aria-live="polite" aria-atomic="true">
        {waiting ? 'Đang đối chiếu nguồn…' : note}
        {answer && (
          <>
            <strong>{answer.text}</strong>
            {answer.data.status === 'GROUNDED' && answer.data.sources.length
              ? answer.data.sources.map(s => (
                <blockquote key={s.reference}>
                  <p>{s.excerpt}</p>
                  <cite>{s.title} · {s.reference}</cite>
                </blockquote>
              ))
              : <p>Chưa đủ căn cứ trong kho thực hành để trả lời câu này.</p>}
            <small>Kết quả chỉ hiện trong 30 giây và không làm thay đổi hồ sơ.</small>
          </>
        )}
      </div>
    </section>
  )
}
