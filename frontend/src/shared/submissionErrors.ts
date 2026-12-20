import { ApiError } from './api'

const preAdmissionFailures = new Set([
  'MISSING_BUNDLE',
  'DECODER_UNAVAILABLE',
  'PROBE_UNAVAILABLE',
  'PRIVATE_STORAGE_UNAVAILABLE',
  'CONTAINER_PROBE_FAILED',
  'FIXTURE_UNAVAILABLE',
  'POLICY_UNAVAILABLE',
  'RECOVERY_PENDING',
  'REAL_INFERENCE_BLOCKED',
])

/** Only wrap failures of the analyze POST; its transaction may already have committed. */
export function submissionError(error: unknown): unknown {
  if (
    error instanceof ApiError &&
    (error.status < 500 || preAdmissionFailures.has(error.code ?? ''))
  )
    return error
  const failure = new ApiError(
    error instanceof ApiError ? error.status : 503,
    'Chưa rõ mẫu đã được nhận hay chưa. Hãy thử gửi lại để kiểm tra cùng yêu cầu.',
  )
  failure.code = 'ACCEPTANCE_UNCONFIRMED'
  failure.retryAfterS = error instanceof ApiError ? (error.retryAfterS ?? 5) : 5
  failure.cause = error
  return failure
}
