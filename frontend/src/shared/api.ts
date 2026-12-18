export type User = { id: string; display_name: string; csrf_token: string }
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
  key: string = crypto.randomUUID(),
  extra?: Record<string, string>,
  signal?: AbortSignal,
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
    signal: signal
      ? AbortSignal.any([signal, AbortSignal.timeout(20000)])
      : AbortSignal.timeout(20000),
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
