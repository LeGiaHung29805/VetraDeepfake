import { call, type User } from '../history/server'

export const admin = '/api/v1/admin'
export type Operator = User & { capabilities: string[]; expires_at: string }
export type Subject = {
  subject_ref: string
  alias: string
  created_at: string
  last_case_at: string | null
  opened_count: number
  finalized_count: number
}
export const states = {
  QUEUED: 'Đang chờ',
  RUNNING: 'Đang xử lý',
  COMPLETED: 'Hoàn tất',
  CANCELLED: 'Đã hủy',
  FAILED: 'Thất bại',
}
export const actions = {
  PAUSE: 'Tạm dừng',
  VERIFY: 'Xác minh thêm',
  NO_MATCH: 'Chưa thấy dấu hiệu',
  INSUFFICIENT: 'Chưa đủ thông tin',
}
export type CaseRow = {
  case_ref: string
  subject_ref: string
  scenario_code: string | null
  state: keyof typeof states
  action_risk: keyof typeof actions | null
  opened_at: string
  model_id: string
  release_id: string | null
  has_timeout: boolean
}
export type CaseDetail = CaseRow & {
  trace_id: string
  synthetic: boolean
  answer_count: number
  p1: number | null
  calibration_id: string | null
  policy_id: string
  model_version: string
  revisions: {
    revision: number
    decision: keyof typeof actions
    created_at: string
    finalized_at: string | null
    trace_id: string
    method: string | null
    policy_id: string
    calls: number | null
    card_id: string | null
  }[]
}
type Results<T> = { items: T[]; truncated: boolean }
export type CasePage = Results<CaseRow> & {
  page_cursor: string
  next_cursor: string | null
  as_of: string
  snapshot_expires_at: string
}
export type Listing =
  { kind: 'users'; results: Results<Subject> } | { kind: 'cases'; results: CasePage }
export type Search = { kind: Listing['kind']; query: string; cursor?: string }
export const date = (s: string) => new Date(s).toLocaleString('vi-VN')
export async function list(user: Operator, { kind, query, cursor }: Search): Promise<Listing> {
  const params = new URLSearchParams(query)
  if (kind === 'cases' && cursor) params.set('cursor', cursor)
  const path = admin + '/' + kind + '?' + params.toString()
  if (kind === 'users')
    return {
      kind,
      results: await call<Results<Subject>>(path, 'GET', undefined, user),
    }
  return { kind, results: await call<CasePage>(path, 'GET', undefined, user) }
}
export function detail(user: Operator, ref: string) {
  return call<CaseDetail>(admin + '/cases/' + ref, 'GET', undefined, user)
}
export async function download(user: Operator, ref: string, valid: () => boolean) {
  const data = await call<Record<string, unknown>>(
    admin + '/cases/' + ref + '/summary',
    'GET',
    undefined,
    user,
  )
  if (!valid() || data.case_ref !== ref) return
  const fields = [
    'case_ref',
    'synthetic',
    'scenario_code',
    'model_id',
    'release_id',
    'p1',
    'revision',
    'decision',
    'review_state',
  ]
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(data, fields, 2)], { type: 'application/json' }),
  )
  const link = document.createElement('a')
  link.href = url
  link.download = 'vetra-' + ref + '.json'
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}
