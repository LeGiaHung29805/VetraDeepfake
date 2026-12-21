import { useEffect, useRef, useState } from 'react'
import { ApiError, call, type User } from '../../shared/api'
import { signalPresentation, type SignalReport } from '../../shared/inferenceSignals'

type View = ReturnType<typeof signalPresentation>
export function InferenceSignals({
  user,
  requestId,
  lost,
}: {
  user: User
  requestId: string
  lost: () => void
}) {
  const scope = [user.id, user.csrf_token, requestId].join(':')
  const [state, setState] = useState<{ scope: string; busy: boolean; view?: View; error?: string }>(
    {
      scope: '',
      busy: true,
    },
  )
  const [refresh, setRefresh] = useState(0)
  const lostRef = useRef(lost)
  lostRef.current = lost
  const current = state.scope === scope ? state : { busy: true, view: undefined, error: undefined }
  useEffect(() => {
    const controller = new AbortController()
    setState({ scope, busy: true })
    void call<SignalReport>(
      '/web/api/v1/deepfake/assessments/' + encodeURIComponent(requestId) + '/signals',
      'GET',
      undefined,
      user,
      undefined,
      undefined,
      controller.signal,
    )
      .then((value) => {
        if (value.request_id !== requestId) throw new Error('Wrong signal summary')
        const view = signalPresentation(value)
        if (!controller.signal.aborted) setState({ scope, busy: false, view })
      })
      .catch((cause: unknown) => {
        if (controller.signal.aborted) return
        if (cause instanceof ApiError && [401, 403].includes(cause.status)) lostRef.current()
        setState({ scope, busy: false, error: 'Chưa đọc được chi tiết tín hiệu. Hãy thử lại.' })
      })
    return () => controller.abort()
  }, [scope, refresh])
  return (
    <section aria-label="Tín hiệu kỹ thuật đã lưu" aria-busy={current.busy}>
      {current.busy ? (
        <p role="status">Đang đọc chi tiết tín hiệu…</p>
      ) : current.error ? (
        <p role="alert">{current.error}</p>
      ) : (
        current.view && (
          <>
            <p>{current.view.score}</p>
            <p>{current.view.mode}</p>
            <p>{current.view.notice}</p>
            <dl>
              {current.view.channels.map((c) => (
                <div key={c.channel}>
                  <dt>{c.label}</dt>
                  <dd>
                    {c.status}
                    {c.quality && <> · {c.quality}</>}
                    {c.reason && <p>{c.reason}</p>}
                  </dd>
                </div>
              ))}
            </dl>
            {current.view.fusion && (
              <section aria-label="Kết quả Fusion đã lưu">
                <h3>{current.view.fusion.label}</h3>
                <p>{current.view.fusion.temperature}</p>
                {current.view.fusion.gate !== null && <p>{current.view.fusion.gate}</p>}
              </section>
            )}
            {current.view.notes.map((note) => (
              <p key={note}>{note}</p>
            ))}
          </>
        )
      )}
      <small>Điểm kỹ thuật không xác minh danh tính hoặc mức an toàn của lời nhắn.</small>
      <p>
        <button
          type="button"
          className="secondary"
          disabled={current.busy}
          onClick={() => setRefresh((n) => n + 1)}
        >
          Cập nhật chi tiết
        </button>
      </p>
    </section>
  )
}
