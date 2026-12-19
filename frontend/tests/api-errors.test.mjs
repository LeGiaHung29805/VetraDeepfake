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
