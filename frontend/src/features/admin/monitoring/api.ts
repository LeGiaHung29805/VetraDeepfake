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
  vee?: VeeMetrics
  schema_version: 'ops-v2' | 'ops-v3'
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
    protocol?: string | null
    vee_state?: string | null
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
  vee?: VeeSummary | null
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
    context?: Step['context']
    event_id: string
    kind: string
    stage: string
    observed_at: string
    duration_ms: number | null
  }[]
  truncated: boolean
}

export type VeeSummary = {
  decision_at: string | null
  decision_version: number | null
  digest?: {
    first_rule: string | null
    latest_rule: string | null
    pause_attachment: string | null
    questions: string[]
    stop_reason: string | null
    deferred: boolean
    lookup: string | null
    knowledge_reason: string | null
    cards: string[]
    shadow_results: Record<string, number>
    explain_reason: string | null
    replayed: boolean
  }
  version: number
  state: string
  revision: number | null
  action: string | null
  asked: number
  attachment: string | null
  shadow_records: number | null
  finalizations: number | null
  release: string | null
  risk_policy: string | null
  explain: string | null
}
export type RagStep = {
  phase: 'GATE' | 'EMBED' | 'DENSE' | 'SELECT' | 'EVIDENCE' | 'RESPONSE'
  mode: 'TEST' | 'GEMINI'
  turn: string
  progress?: 'NOT_STARTED' | 'PREPARING' | 'DONE'
  candidates?: number
  sources?: number
  input_tokens?: number
  output_tokens?: number
  tenths_micro_usd?: number
}
export type RagMetrics = {
  cases: number
  attempts: number
  grounded: number
  abstained: number
  fallback: number
  blocked: number
  citations: number
  reserved: number
  provider_calls: number
  embed_calls: number
  select_calls: number
  test_calls: number
  unmetered: number
  input_tokens: number
  output_tokens: number
  tenths_micro_usd: number
  latency: Record<string, Distribution>
  reasons: Record<string, number>
  abstention_reasons?: Record<string, number>
  blocked_reasons?: Record<string, number>
}
export type Step = {
  status: string
  source: string
  reason: string
  version: number
  revision: number | null
  work_index: number | null
  context: {
    rag?: RagStep
    action?: string
    rule?: string
    question_id?: string
    issue?: number
    asked?: number
    active?: boolean
    template?: string
    mode?: string
    result?: string
    lookup?: string
    release?: string
    cards?: string[]
    card_count?: number
    attachment?: string
    winner?: boolean
    purpose?: string
    transition?: boolean
    operation_index?: number
  }
}
export const acceptV3 = { Accept: 'application/vnd.vetra.ops-v3+json' }

type Counts = Record<string, number | null> | null
export type VeeMetrics = {
  rag?: RagMetrics | null
  availability: string
  observed_through: string | null
  missing_sources: string[]
  missing_fields: Record<string, string>
  runtime: Record<string, string>
  modes?: Record<string, Counts>
  group_coverage?: Record<string, {
    source: string
    observed_cases: number | null
    expected_cases: number | null
    complete: boolean
    reason: string | null
  }>
  coverage: Record<
    string,
    { numerator: number | null; denominator: number | null; ratio: number | null }
  >
  sessions: number | null
  active: number | null
  stopped: number | null
  finalized_now: number | null
  finalizations: number | null
  finalized_cases: number | null
  never_finalized: number | null
  reopens: number | null
  questions: Counts
  knowledge: Counts
  decisions: Counts
  stop_reasons: Counts
  shadow: Counts
  explain: Counts
  latency: Record<string, Distribution> | null
}
