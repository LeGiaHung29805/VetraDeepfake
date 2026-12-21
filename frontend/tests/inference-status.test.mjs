import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import ts from 'typescript'

const source = await readFile(
  new URL('../src/shared/inferenceBlockers.ts', import.meta.url),
  'utf8',
)
const compiled = ts.transpileModule(source, {
  compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
}).outputText
const { inferenceBlockers } = await import(
  'data:text/javascript;base64,' + Buffer.from(compiled).toString('base64')
)

test('storage failure has an actionable explanation without saying no bundle exists', () => {
  const [message] = inferenceBlockers(['INFERENCE_RESOURCES_UNAVAILABLE'])
  assert.match(message, /Kho tạm.*dung lượng/)
  assert.doesNotMatch(message, /Chưa chọn gói/)
})

test('expired or withdrawn approval is separate from not registered', () => {
  assert.match(inferenceBlockers(['BUNDLE_REVOKED'])[0], /hết hạn hoặc bị rút/)
  assert.match(inferenceBlockers(['MISSING_BUNDLE'])[0], /Chưa chọn gói/)
})

test('unknown values, paths and object keys never reach the operator as raw data', () => {
  const messages = inferenceBlockers(['C:/private/approval-key.json', '__proto__', 'toString'])
  assert.equal(messages.length, 1)
  assert.match(messages[0], /cần kiểm tra lại/)
  assert.doesNotMatch(messages.join(' '), /private|approval-key|__proto__|toString/)
})

test('runtime-only block is already visible separately and duplicate reasons collapse', () => {
  assert.deepEqual(inferenceBlockers(['INFERENCE_RUNTIME_NOT_INTEGRATED']), [])
  assert.equal(inferenceBlockers(['BUNDLE_REVOKED', 'BUNDLE_REVOKED']).length, 1)
})
