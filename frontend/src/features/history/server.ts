import type { Permission } from '../../shared/context'
export type User = { id: string; display_name: string; csrf_token: string }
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
  events?: Observation[]
  reason_code?: string
  technical?: { mode: string; status: string; p1: number | null; model_version: string }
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
export class ApiError extends Error {
  code?: string
  constructor(
    public status: number,
    message: string,
  ) {
    super(message)
  }
}

export async function call<T>(
  path: string,
  method = 'GET',
  body?: object,
  user?: User,
  key = crypto.randomUUID(),
  extra?: Record<string, string>,
): Promise<T> {
  const headers = new Headers(extra)
  if (method !== 'GET') headers.set('Idempotency-Key', key)
  if (user) headers.set('X-CSRF-Token', user.csrf_token)
  const form = body instanceof FormData
  if (body && !form) headers.set('Content-Type', 'application/json')
  const response = await fetch(path, {
    method,
    headers,
    body: form ? body : JSON.stringify(body),
    cache: 'no-store',
    credentials: 'same-origin',
    redirect: 'error',
    signal: AbortSignal.timeout(20000),
  })
  if (response.status === 204) return undefined as T
  const data = await response.json()
  if (!response.ok) {
    const error = new ApiError(
      response.status,
      (data.message_vi || 'Không thể xử lý yêu cầu.') +
        (data.retry_after_s ? ' Thử lại sau ' + data.retry_after_s + ' giây.' : ''),
    )
    error.code = data.code
    throw error
  }
  return data as T
}
