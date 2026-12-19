import type { Advice, Session } from '../../shared/context'
export function Update({
  item,
  advice,
  again,
}: {
  item: Session
  advice: Advice
  again: () => void
}) {
  const relevant: Record<string, string> = { '01': 'K03', '02': 'K01', '10': 'K02', '14': 'K05' }
  const revoked = advice.cards.some(
    (c) =>
      c.status === 'Đã rút' &&
      advice.releases[item.version - 1]?.includes(c.id) &&
      (c.id === relevant[item.scenario.id] || item.traces.some((t) => t.card === c.id)),
  )
  const changed = revoked || item.version !== advice.version || item.model !== advice.model
  return (
    <>
      {' '}
      {changed && (
        <aside className="notice" role="status">
          {revoked
            ? 'Hướng dẫn bổ sung đã được thu hồi và không còn được sử dụng.'
            : 'Có hướng dẫn mới. Hồ sơ này vẫn giữ hướng dẫn ban đầu.'}
          <details>
            <summary>Chi tiết thay đổi</summary>Bản hồ sơ R{item.version} · Bản hiện tại R
            {advice.version}. Gói {item.model} → {advice.model}. Tín hiệu video không đổi.
          </details>
          {(item.version !== advice.version || item.model !== advice.model) && (
            <button className="link" onClick={again}>
              Thử lại với hướng dẫn mới
            </button>
          )}
        </aside>
      )}
    </>
  )
}
