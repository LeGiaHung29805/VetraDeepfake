import { useEffect, useRef, useState } from 'react'
import { ApiError, call, type User } from './api'
import { inferenceBlockers } from './inferenceBlockers'

export type InferenceStatus = {
  schema_version: 'inference-readiness/v1'
  mode: 'fixture' | 'real'
  state: 'BLOCKED'
  sample_mode: boolean
  private_media_enabled: false
  runtime_ready: false
  config_state: 'MISSING' | 'INVALID' | 'VALID'
  handoff_state: 'MISSING' | 'PRESENT' | 'VERIFIED'
  bundle_state: 'MISSING' | 'REGISTERED' | 'VERIFIED' | 'INVALID'
  environment: 'research' | 'inference-test' | null
  device: 'cpu' | 'cuda' | null
  reasons: string[]
}
const labels: Record<string, string> = {
  MISSING: 'Chưa có',
  INVALID: 'Cần kiểm tra',
  VALID: 'Hợp lệ',
  PRESENT: 'Đã có, chưa đối chiếu',
  VERIFIED: 'Đã đối chiếu',
  REGISTERED: 'Đã đăng ký, chưa đối chiếu',
}

export function InferenceReadiness({
  user,
  operator = false,
  lost,
}: {
  user: User
  operator?: boolean
  lost?: () => void
}) {
  const [data, setData] = useState<InferenceStatus>()
  const [error, setError] = useState('')
  const [refresh, setRefresh] = useState(0)
  const [busy, setBusy] = useState(false)
  const lostRef = useRef(lost)
  lostRef.current = lost
  const blockers = operator && data ? inferenceBlockers(data.reasons) : []
  useEffect(() => {
    const controller = new AbortController()
    setData(undefined)
    setError('')
    setBusy(true)
    void call<InferenceStatus>(
      '/web/api/v1/' + (operator ? 'admin' : 'deepfake') + '/inference/readiness',
      'GET',
      undefined,
      user,
      undefined,
      undefined,
      controller.signal,
    )
      .then((value) => {
        if (!controller.signal.aborted) setData(value)
      })
      .catch((cause: unknown) => {
        if (controller.signal.aborted) return
        if (cause instanceof ApiError && [401, 403].includes(cause.status)) lostRef.current?.()
        setError('Chưa kiểm tra được phạm vi phân tích. Hãy cập nhật lại.')
      })
      .finally(() => {
        if (!controller.signal.aborted) setBusy(false)
      })
    return () => controller.abort()
  }, [user.id, user.csrf_token, operator, refresh])
  return (
    <section
      className="panel block inference-readiness"
      aria-label={operator ? 'Điều kiện suy luận thật' : 'Phạm vi phân tích'}
      aria-busy={busy}
    >
      <h2>{operator ? 'Điều kiện suy luận thật' : 'Phạm vi phân tích'}</h2>
      {busy ? (
        <p role="status">Đang kiểm tra dịch vụ…</p>
      ) : error ? (
        <p role="alert">{error}</p>
      ) : (
        data && (
          <>
            <p>
              {data.sample_mode
                ? 'Bạn đang dùng video mẫu. Phân tích video riêng chưa được bật.'
                : 'Dịch vụ phân tích chưa sẵn sàng. Bạn vẫn có thể xem lại hồ sơ còn hạn.'}
            </p>
            {operator && (
              <>
                <dl>
                  <div>
                    <dt>Phạm vi kiểm</dt>
                    <dd>
                      {data.environment === 'inference-test'
                        ? 'Dữ liệu dựng, kho thử riêng'
                        : data.environment === 'research'
                          ? 'Nghiên cứu'
                          : 'Chưa cấu hình'}
                    </dd>
                  </div>
                  <div>
                    <dt>Cấu hình môi trường</dt>
                    <dd>{labels[data.config_state]}</dd>
                  </div>
                  <div>
                    <dt>Biên bản bàn giao</dt>
                    <dd>{labels[data.handoff_state]}</dd>
                  </div>
                  <div>
                    <dt>Gói mô hình</dt>
                    <dd>{labels[data.bundle_state]}</dd>
                  </div>
                  <div>
                    <dt>Bộ suy luận</dt>
                    <dd>Chưa tích hợp</dd>
                  </div>
                </dl>
                {blockers.length > 0 && (
                  <div role="status" aria-label="Điều kiện gói chưa đạt">
                    <p>Cần kiểm tra thêm:</p>
                    <ul>
                      {blockers.map((message) => (
                        <li key={message}>{message}</li>
                      ))}
                    </ul>
                  </div>
                )}
                <p>Đăng ký gói không bật phân tích thật hoặc cho phép nhận video cá nhân.</p>
              </>
            )}
          </>
        )
      )}
      <button
        className="secondary"
        type="button"
        disabled={busy}
        onClick={() => setRefresh((n) => n + 1)}
      >
        Kiểm tra lại dịch vụ
      </button>
    </section>
  )
}
