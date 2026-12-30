import { useEffect, useRef, useState } from 'react'
import { previewBody, textLength, type Draft } from './veeContext'
import type { Session } from './veeSession'

const reasons: Record<string, string> = {
  AMBIGUOUS_TARGET: 'Câu này có thể nói về nhiều việc. Hãy chọn đúng mục cần thay đổi.',
  AMBIGUOUS_VALUE: 'Chưa đủ rõ để chọn một đáp án. Bạn có thể chọn bằng nút.',
  MULTIPLE_CHANGES: 'Có nhiều thay đổi trong câu này. Hãy chọn từng mục để kiểm tra.',
  OTHER_ACTOR: 'Vee chưa ghi hành động của người khác vào phần bạn đã làm.',
  QUOTED_ONLY: 'Vee giữ nguyên hồ sơ khi câu này gồm lời trích dẫn.',
  HYPOTHETICAL: 'Đây có thể là tình huống giả định. Vee giữ nguyên hồ sơ.',
  NO_ELIGIBLE_TARGET: 'Chưa có mục phù hợp. Nếu muốn bổ sung tiến độ hoặc nguồn, hãy tự mở câu tương ứng.',
  UNSUPPORTED: 'Vee chưa hiểu đủ để đề xuất. Bạn vẫn có thể chọn bằng nút.',
  FOLLOW_UP: 'Hãy xem lại hướng dẫn hiện tại ở trên. Hồ sơ vẫn giữ nguyên.',
  SENSITIVE: 'Nội dung có thể chứa thông tin riêng tư. Hãy dùng các lựa chọn có sẵn.',
}

function Facts({ label, items }: { label: string; items: string[] }) {
  if (!items.length) return null
  return (
    <div>
      <h4>{label}</h4>
      <ul>
        {items.map((item, index) => (
          <li key={index}>{item}</li>
        ))}
      </ul>
    </div>
  )
}

export function VeeDraft({
  session,
  draft,
  disabled,
  cancel,
  preview,
  confirm,
  touch,
  choose,
  openQuestion,
}: {
  session: Session
  draft: Draft
  disabled: boolean
  cancel: () => void
  preview: (text: string) => void
  confirm: () => void
  touch: () => void
  choose: (issue: number) => void
  openQuestion?: number
}) {
  const heading = useRef<HTMLHeadingElement>(null)
  const input = useRef<HTMLTextAreaElement>(null)
  const [text, setText] = useState('')
  const result = draft.preview
  const impact = result?.impact
  const fact = session.context?.facts.find(
    (f) => f.issue !== null && f.issue === (result?.issue ?? draft.issue),
  )
  const pending = draft.mode === 'TEXT'
  const label = fact?.label ?? session.question?.prompt
  useEffect(() => {
    if (pending) input.current?.focus()
    else if (draft.mode !== 'BUSY') heading.current?.focus()
    if (!pending) setText('')
  }, [draft.mode, pending])
  const line = text.replace(/\r?\n/g, ' ')
  const length = textLength(line)
  const invalid = !previewBody(session, { mode: 'TEXT', text: line })
  const suggest = result?.decision === 'SUGGEST' && impact
  return (
    <section className="vee-draft" aria-labelledby="vee-draft-title" aria-busy={draft.mode === 'BUSY'}>
      <h3 ref={heading} tabIndex={-1} id="vee-draft-title">
        {pending ? 'Viết câu trả lời hoặc đính chính' : suggest ? 'Kiểm tra thay đổi' : 'Xem trước'}
      </h3>
      {(pending || suggest || draft.mode === 'BUSY') && <span className="vee-pending">Chưa xác nhận</span>}
      {pending ? (
        <>
          <label htmlFor="vee-draft-text">{label ?? 'Bạn muốn điều chỉnh mục nào?'}</label>
          <p id="vee-draft-help">
            Chỉ viết về một việc. Đừng nhập mã, mật khẩu, số tài khoản hoặc đường dẫn.
          </p>
          <textarea
            ref={input}
            id="vee-draft-text"
            rows={3}
            autoComplete="off"
            spellCheck={false}
            value={text}
            disabled={disabled}
            aria-describedby="vee-draft-help vee-draft-count"
            onChange={(event) => {
              setText(event.target.value)
              touch()
            }}
          />
          <small id="vee-draft-count">
            {length}/512 ký tự{invalid && length > 0 && ' · Hãy kiểm tra độ dài và ký tự đặc biệt.'}
          </small>
        </>
      ) : draft.mode === 'BUSY' ? (
        <p role="status">Đang kiểm tra ảnh hưởng…</p>
      ) : suggest && impact ? (
        <>
          <h4>{label}</h4>
          {draft.parts?.length ? (
            <p className="vee-support">
              {draft.parts.map(({ value, hit }, i) =>
                hit ? <mark key={i}>{value}</mark> : <span key={i}>{value}</span>,
              )}
            </p>
          ) : null}
          <dl>
            <div>
              <dt>Hiện tại</dt>
              <dd>{impact.before ?? 'Chưa trả lời'}</dd>
            </div>
            <div>
              <dt>Sau khi xác nhận</dt>
              <dd>{impact.after}</dd>
            </div>
          </dl>
          <Facts label="Sẽ mất căn cứ" items={impact.removed_facts} />
          <Facts label="Vẫn giữ" items={impact.kept_facts} />
          {impact.closes_progress && (
            <p className="vee-draft-warning">
              Tiến độ sẽ để trống. Bạn không thể mở lại câu hỏi này cho cùng việc. Nếu muốn đổi câu trả lời,
              hãy hủy nháp rồi chọn Sửa.
            </p>
          )}
        </>
      ) : (
        <p role="status">
          {reasons[result?.reason ?? ''] ??
            'Chưa xem trước được thay đổi. Vee chưa ghi gì. Hãy dùng các nút có sẵn.'}
        </p>
      )}
      {result?.decision === 'CHOOSE' && (
        <div className="vee-draft-fields" role="group" aria-label="Chọn một mục để kiểm tra">
          {openQuestion !== undefined && (
            <button
              type="button"
              className="secondary"
              disabled={disabled}
              onClick={() => choose(openQuestion)}
            >
              Trả lời câu đang mở
            </button>
          )}
          {session.context?.facts.map((f) => {
            const issue = f.issue
            if (issue === null || !f.editable || f.source !== 'SELF_REPORT') return null
            return (
              <button
                key={issue}
                type="button"
                className="secondary"
                disabled={disabled}
                onClick={() => choose(issue)}
              >
                Chọn · {f.label}
              </button>
            )
          })}
        </div>
      )}
      <div className="actions">
        {pending && (
          <button
            type="button"
            className="primary"
            disabled={disabled || invalid}
            onClick={() => preview(line)}
          >
            Xem đề xuất
          </button>
        )}
        {suggest && (
          <button type="button" className="primary" disabled={disabled} onClick={confirm}>
            {result?.intent === 'RETRACT' ? 'Xác nhận rút' : 'Xác nhận thay đổi'}
          </button>
        )}
        <button type="button" className="secondary" disabled={disabled} onClick={cancel}>
          {pending || suggest || draft.mode === 'BUSY' ? 'Hủy nháp' : 'Trở lại hồ sơ'}
        </button>
      </div>
    </section>
  )
}
