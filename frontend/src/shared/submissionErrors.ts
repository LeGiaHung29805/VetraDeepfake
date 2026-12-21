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
  'INFERENCE_CONFIG_MISSING',
  'INFERENCE_CONFIG_INVALID',
  'INFERENCE_RESOURCES_UNAVAILABLE',
  'INFERENCE_RUNTIME_NOT_INTEGRATED',
  'BUNDLE_STORAGE_UNAVAILABLE',
  'BUNDLE_ENVIRONMENT_MISMATCH',
  'BUNDLE_INVALID',
  'BUNDLE_NOT_APPROVED',
  'BUNDLE_REVOKED',
  'BUNDLE_HASH_MISMATCH',
  'BUNDLE_APPROVAL_MISMATCH',
  'BUNDLE_ARTIFACT_INVALID',
  'HANDOFF_APPROVAL_MISSING',
  'HANDOFF_REPORT_MISMATCH',
  'SELECTION_MISMATCH',
  'FUSION_HANDOFF_MISMATCH',
  'PAIRED_HANDOFF_MISMATCH',
  'BUNDLE_PATH_INVALID',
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
