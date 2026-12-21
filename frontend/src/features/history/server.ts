import type { Permission } from '../../shared/context'
export type { User } from '../../shared/api'
export { call, ApiError } from '../../shared/api'
export type Summary = { session_id?: string; request_id: string; state: string; created_at: string }
export type Page = { items: Summary[]; next_cursor?: string }
export type Observation = {
  id: string
  source: string
  label: string
  polarity: string
  quality: string[]
}
export function hasDirectAuth(events?: Observation[]) {
  return events?.some((e) => e.label === 'AUTH' && e.polarity === 'DIRECT') ?? false
}
export type Assessment = Pick<Summary, 'state' | 'request_id'> & {
  session_id?: string
  simulated: boolean
  vee_protocol?: "V2" | "V2_DISABLED"
  vee_state?: string
  knowledge_update_available?: boolean
  events?: Observation[]
  reason_code?: string
  technical?: {
    mode: string
    status: string
    p1: number | null
    model_version: string
    reason?: string | null
  }
}
export type Grants = {
  version: number
  notice_version: string
  scopes: Record<Permission | 'share_codes', boolean>
  history: {
    scope: Permission | 'share_codes'
    version: number
    enabled: boolean
    changed_at: string
    receipt_id: string
  }[]
}
export const U = '/api/v1/deepfake'
export const W = '/web' + U
