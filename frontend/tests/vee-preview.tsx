import { useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Vee } from '../src/features/verification/Vee'
import { veeStates, type VeeState } from '../src/features/verification/veeStates'

function Preview() {
  const [paused, pause] = useState(false)
  const dialog = useRef<HTMLDialogElement>(null)
  const [selected, select] = useState<VeeState>()
  return (
    <main data-paused={paused}>
      <header>
        <div>
          <h1>Vee · 36 trạng thái</h1>
          <p>{selected ? veeStates[selected].title : '12 tư thế · Bản xem thử giao diện'}</p>
        </div>
        <button onClick={() => pause(!paused)}>{paused ? 'Tiếp tục' : 'Tạm dừng hoạt họa'}</button>
      </header>
      <section>
        {(Object.keys(veeStates) as VeeState[]).map((id) => (
          <button
            key={id}
            aria-pressed={selected === id}
            aria-haspopup="dialog"
            onClick={() => {
              select(id)
              dialog.current?.showModal()
            }}
          >
            <Vee state={id} />
            <strong>{veeStates[id].title}</strong>
            <small>{id}</small>
          </button>
        ))}
      </section>
      <dialog ref={dialog} onClose={() => select(undefined)} aria-label="Xem toàn thân">
        {selected && (
          <>
            <small>{selected}</small>
            <h2>{veeStates[selected].title}</h2>
            <img alt="Vee toàn thân" src={'/vee/vee_' + veeStates[selected].pose + '.webp'} />
            <button onClick={() => dialog.current?.close()}>Đóng</button>
          </>
        )}
      </dialog>
    </main>
  )
}
createRoot(document.getElementById('root')!).render(<Preview />)
