import type { MemoryView } from './veeContext'

export function VeeMemory({
  memory,
  disabled,
  edit,
  retract,
}: {
  memory: MemoryView
  disabled: boolean
  edit: (issue: number) => void
  retract: (issue: number) => void
}) {
  if (!memory.facts.length && !memory.missing_progress.length) return null
  return (
    <section className="vee-memory" aria-labelledby="vee-memory-title">
      <h3 id="vee-memory-title">Vee đang dựa vào đâu?</h3>
      <ul>
        {memory.facts.map((fact, index) => {
          const issue = fact.issue
          return (
            <li key={issue ?? 'direct-' + index}>
              <div>
                <span className="vee-memory-source">
                  {fact.source === 'DIRECT' ? 'Căn cứ từ hồ sơ' : 'Bạn xác nhận'}
                </span>
                <strong>{fact.label}</strong>
                <p>{fact.value}</p>
              </div>
              {issue !== null && fact.editable && fact.source === 'SELF_REPORT' && (
                <div className="actions">
                  <button
                    type="button"
                    className="link"
                    disabled={disabled}
                    aria-label={'Sửa ' + fact.label}
                    onClick={() => edit(issue)}
                  >
                    Sửa
                  </button>
                  <button
                    type="button"
                    className="link"
                    disabled={disabled}
                    aria-label={'Rút ' + fact.label}
                    onClick={() => retract(issue)}
                  >
                    Rút
                  </button>
                </div>
              )}
            </li>
          )
        })}
      </ul>
      {memory.missing_progress.map((text) => (
        <p key={text}>{text}</p>
      ))}
    </section>
  )
}
