import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import ts from 'typescript'

const source = await readFile(new URL('../src/shared/inferenceSignals.ts', import.meta.url), 'utf8')
const compiled = ts.transpileModule(source, {
  compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ESNext },
}).outputText
const { signalPresentation } = await import(
  'data:text/javascript;base64,' + Buffer.from(compiled).toString('base64')
)
const sample = {
  schema_version: 'inference-signals/v1',
  request_id: 'case-a',
  source: 'ILLUSTRATIVE',
  mode: 'B3',
  status: 'OK',
  p1: 0.79,
  channels: ['VISUAL', 'AUDIO'].map((channel) => ({
    channel,
    status: 'NOT_RECORDED',
    quality: null,
    reason: 'MODEL_MEASUREMENTS_NOT_RECORDED',
    model_version: null,
  })),
  fusion_state: 'NOT_RECORDED',
  missing_reasons: { fusion: 'FUSION_METADATA_NOT_RECORDED', evidence: 'XAI_NOT_AVAILABLE' },
}

test('legacy samples remain illustrative, with no invented channel quality', () => {
  const view = signalPresentation(sample)
  assert.match(view.notice, /minh họa.*không phải/)
  assert.ok(view.channels.every((c) => c.quality === null && c.status === 'Chưa lưu số đo'))
  assert.match(view.notes[0], /không tính lại/)
})
test('single-channel and abstention never fabricate calibrated scores', () => {
  for (const mode of ['B1', 'B2', 'NONE']) {
    const view = signalPresentation({
      ...sample,
      mode,
      p1: null,
      status: mode === 'NONE' ? 'ABSTAIN' : 'DEGRADED',
    })
    assert.match(view.score, /Chưa có điểm/)
    assert.throws(() => signalPresentation({ ...sample, mode, p1: 0.5 }))
  }
})
test('zero remains a recorded score and unknown source or non-finite quality is rejected', () => {
  assert.match(signalPresentation({ ...sample, p1: 0 }).score, /mẫu 0/)
  assert.throws(() => signalPresentation({ ...sample, source: 'unknown' }))
  assert.throws(() => signalPresentation({ ...sample, p1: NaN }))
  assert.throws(() =>
    signalPresentation({
      ...sample,
      channels: [
        ...sample.channels.slice(0, 1),
        { ...sample.channels[1], status: 'OK', quality: Infinity },
      ],
    }),
  )
})
test('unknown reasons never disclose raw backend data', () => {
  const view = signalPresentation({
    ...sample,
    missing_reasons: { private: 'C:/private/checkpoint.pth' },
  })
  assert.doesNotMatch(JSON.stringify(view), /private|checkpoint|pth/)
})
