import { useState } from 'react'
import type { Session } from '../../shared/context'
export function FeedbackForm({
  item,
  update,
}: {
  item: Session
  update: (data: Partial<Session>) => void
}) {
  const [target, setTarget] = useState('Hướng dẫn'),
    [reason, setReason] = useState('Khó hiểu')
  const targets = ['Hướng dẫn', 'Giải thích']
  if (item.scenario.quote) targets.push('Đoạn lời nói')
  if (item.scenario.id === '01') targets.push('Câu hỏi')
  const saved = item.feedback.some((f) => f.target === target && f.reason === reason)
  return (
    <details className="feedback">
      <summary>Phản hồi</summary>
      <label>
        Phần cần góp ý
        <select value={target} onChange={(e) => setTarget(e.target.value)}>
          {targets.map((t) => (
            <option key={t}>{t}</option>
          ))}
        </select>
      </label>
      <label>
        Vấn đề
        <select value={reason} onChange={(e) => setReason(e.target.value)}>
          {[
            'Khó hiểu',
            'Không đúng ngữ cảnh',
            'Thiếu thông tin',
            'Có định kiến',
            'Lời lẽ không phù hợp',
          ].map((t) => (
            <option key={t}>{t}</option>
          ))}
        </select>
      </label>
      <p>Chỉ lưu hai lựa chọn này trong bản mẫu của tab. Phản hồi không thay đổi kết quả.</p>
      <div role="status">
        {saved ? (
          <p>Đã lưu phản hồi.</p>
        ) : (
          <button
            className="secondary"
            onClick={() => update({ feedback: [...item.feedback, { target, reason }] })}
          >
            Lưu phản hồi
          </button>
        )}
      </div>
    </details>
  )
}
