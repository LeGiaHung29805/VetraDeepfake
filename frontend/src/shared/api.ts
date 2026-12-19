export type User = { id: string; display_name: string; csrf_token: string }
export class ApiError extends Error {
  code?: string
  retryAfterS?: number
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
  let data: Record<string, any>
  try {
    data = await response.json()
  } catch {
    if (response.ok)
      throw new ApiError(503, 'Phản hồi chưa hợp lệ. Hãy thử lại để kiểm tra yêu cầu.')
    data = {}
  }
  if (!data || typeof data !== 'object') data = {}
  if (!response.ok) {
    const rawRetry = data.retry_after_s ?? response.headers.get('Retry-After')
    const seconds = Number(rawRetry)
    const retryAfterS =
      rawRetry != null && Number.isFinite(seconds) && seconds > 0
        ? Math.min(Math.ceil(seconds), 3600)
        : undefined
    const error = new ApiError(
      response.status,
      (data.message_vi ||
        (response.status === 503 ? 'Dịch vụ tạm chưa sẵn sàng.' : 'Không thể xử lý yêu cầu.')) +
        (retryAfterS ? ' Thử lại sau ' + retryAfterS + ' giây.' : ''),
    )
    error.code = data.code
    error.retryAfterS = retryAfterS
    throw error
  }
  return data as T
}
