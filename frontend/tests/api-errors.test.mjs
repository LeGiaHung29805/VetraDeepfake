import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import ts from 'typescript'

const source = await readFile(new URL('../src/shared/api.ts', import.meta.url), 'utf8')
const compiled = ts.transpileModule(source, {
  compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
}).outputText
const { call, ApiError } = await import(
  'data:text/javascript;base64,' + Buffer.from(compiled).toString('base64')
)

test('429 retains retry interval and resubmits the same intent', async (t) => {
  const keys = []
  t.mock.method(globalThis, 'fetch', async (_url, options) => {
    keys.push(options.headers.get('Idempotency-Key'))
    return new Response(
      JSON.stringify({
        code: 'QUEUE_FULL',
        retry_after_s: 3,
        message_vi: 'Vui lòng thử lại sau.',
      }),
      { status: 429 },
    )
  })
  for (let index = 0; index < 2; index++) {
    await assert.rejects(
      call('/analyze', 'POST', {}, undefined, 'same-intent'),
      (error) =>
        error instanceof ApiError &&
        error.status === 429 &&
        error.code === 'QUEUE_FULL' &&
        error.retryAfterS === 3,
    )
  }
  assert.deepEqual(keys, ['same-intent', 'same-intent'])
})

test('non-JSON proxy outage remains a retryable 503', async (t) => {
  t.mock.method(
    globalThis,
    'fetch',
    async () => new Response('Unavailable', { status: 503, headers: { 'Retry-After': '8' } }),
  )
  await assert.rejects(
    call('/ready'),
    (error) => error instanceof ApiError && error.status === 503 && error.retryAfterS === 8,
  )
})

test('invalid retry metadata cannot create an endless countdown', async (t) => {
  t.mock.method(
    globalThis,
    'fetch',
    async () => new Response(JSON.stringify({ retry_after_s: 'Infinity' }), { status: 503 }),
  )
  await assert.rejects(
    call('/ready'),
    (error) => error instanceof ApiError && error.retryAfterS === undefined,
  )
})

test('successful non-JSON response never becomes a false acceptance', async (t) => {
  t.mock.method(
    globalThis,
    'fetch',
    async () => new Response('<html>proxy</html>', { status: 200 }),
  )
  await assert.rejects(
    call('/analyze', 'POST', {}, undefined, 'same-intent'),
    (error) => error instanceof ApiError && error.status === 503,
  )
})

// Match the adapter to the exact API error class used by the transport tests.
const apiModuleUrl = 'data:text/javascript;base64,' + Buffer.from(compiled).toString('base64')
const submissionSource = await readFile(
  new URL('../src/shared/submissionErrors.ts', import.meta.url),
  'utf8',
)
const submissionCompiled = ts
  .transpileModule(submissionSource, {
    compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
  })
  .outputText.replaceAll("'./api'", JSON.stringify(apiModuleUrl))
  .replaceAll('"./api"', JSON.stringify(apiModuleUrl))
const { submissionError } = await import(
  'data:text/javascript;base64,' + Buffer.from(submissionCompiled).toString('base64')
)

test('lost POST confirmation explains uncertainty and retries the same intent', async (t) => {
  const keys = []
  t.mock.method(globalThis, 'fetch', async (_url, options) => {
    keys.push(options.headers.get('Idempotency-Key'))
    return keys.length === 1
      ? new Response('', { status: 500 })
      : new Response(JSON.stringify({ request_id: 'already-accepted' }), { status: 202 })
  })
  let interrupted
  try {
    await call('/analyze', 'POST', {}, undefined, 'lost-intent')
  } catch (error) {
    interrupted = submissionError(error)
  }
  assert.equal(interrupted.code, 'ACCEPTANCE_UNCONFIRMED')
  assert.match(interrupted.message, /Chưa rõ.*đã được nhận/)
  assert.equal(interrupted.retryAfterS, 5)
  assert.deepEqual(await call('/analyze', 'POST', {}, undefined, 'lost-intent'), {
    request_id: 'already-accepted',
  })
  assert.deepEqual(keys, ['lost-intent', 'lost-intent'])
})

test('known pre-admission errors preserve their reason and retry interval', () => {
  for (const [status, code, retry] of [
    [429, 'QUEUE_FULL', 3],
    [503, 'MISSING_BUNDLE', 12],
    [503, 'POLICY_UNAVAILABLE', 7],
    [503, 'PRIVATE_STORAGE_UNAVAILABLE', 2],
    [503, 'INFERENCE_CONFIG_MISSING', 10],
    [503, 'INFERENCE_RUNTIME_NOT_INTEGRATED', 10],
    [503, 'BUNDLE_REVOKED', 10],
    [503, 'BUNDLE_HASH_MISMATCH', 10],
    [503, 'HANDOFF_REPORT_MISMATCH', 10],
    [409, 'CONFLICT', undefined],
    [401, 'AUTH', undefined],
  ]) {
    const error = new ApiError(status, 'Known failure')
    error.code = code
    error.retryAfterS = retry
    assert.equal(submissionError(error), error)
  }
})

test('network timeout after POST remains an unknown acceptance', () => {
  const timeout = new DOMException('Timed out', 'TimeoutError')
  const error = submissionError(timeout)
  assert.equal(error.code, 'ACCEPTANCE_UNCONFIRMED')
  assert.equal(error.cause, timeout)
})

test('a coded storage failure can still leave acceptance unconfirmed', () => {
  const original = new ApiError(503, 'Storage unavailable')
  original.code = 'STORAGE'
  original.retryAfterS = 60
  const error = submissionError(original)
  assert.equal(error.code, 'ACCEPTANCE_UNCONFIRMED')
  assert.equal(error.retryAfterS, 60)
  assert.equal(error.cause, original)
})
