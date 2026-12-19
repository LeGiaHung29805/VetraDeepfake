export { call, ApiError, type User } from '../../../shared/api'
export const monitoring = '/web/api/v1/admin/monitoring'
export const accept = { Accept: 'application/vnd.vetra.ops-v2+json' }
export type Distribution = {
  n: number
  missing: number
  p50_ms: number | null
  p95_ms: number | null
  reason: string | null
}
export type Latency = Record<'wait' | 'process' | 'total', Distribution>
export type Overview = {
  schema_version: 'ops-v2'
  generated_at: string
  as_of: string | null
  partial: boolean
  missing_sources: string[]
  missing_fields: Record<string, string>
  window: {
    from: string
    before: string
    device: string | null
    model_id: string | null
    synthetic: boolean
    workers: number | null
  }
  services: Record<
    string,
    {
      state: 'ALIVE' | 'STALE' | 'UNKNOWN'
      observed_at: string | null
      live_instances: number
      expected_instances: number
      reason: string | null
    }
  >
  counts: Record<string, number | null>
  denominators: Record<string, number>
  latency: Latency
  coverage: Record<
    string,
    {
      usable: number
      observed: number
      unobserved: number
      ratio: number | null
      reason: string | null
    }
  >
  current_model: { model_id: string; model_version: string; calibration_id: string | null } | null
  candidate_model: { model_id: string; model_version: string; calibration_id: string | null } | null
  groups: {
    environment: string
    device: string
    workers: number
    model_id: string | null
    latency: Latency
    ram_peak_bytes: number | null
    ram_reason: string | null
    vram_peak_bytes: number | null
    vram_reason: string | null
  }[]
  case_traces: {
    case_ref: string
    trace_id: string
    opened_at: string
    state: string
    model_id: string
    has_timeout: boolean
  }[]
  case_traces_truncated: boolean
}
export type Trace = {
  trace_id: string
  case_ref: string | null
  synthetic: boolean
  generated_at: string
  as_of: string | null
  partial: boolean
  missing_sources: string[]
  pins: {
    model_id: string
    release_id: string | null
    calibration_id: string | null
    policy_id: string
  } | null
  events: {
    event_id: string
    kind: string
    stage: string
    observed_at: string
    duration_ms: number | null
  }[]
  truncated: boolean
}
