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
      fusion_state: 'NOT_APPLICABLE',
      missing_reasons: { evidence: 'XAI_NOT_AVAILABLE' },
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

test('recorded M3 and M4 use their stored parameters, including a zero gate', () => {
  const base = { ...sample, source: 'TEST_ONLY', fusion_state: 'AVAILABLE', missing_reasons: {} }
  const logistic = signalPresentation({
    ...base,
    fusion: { variant: 'LOGISTIC', g: null, temperature: 1.2, sync_valid: false },
  })
  assert.match(logistic.fusion.label, /M3/)
  assert.equal(logistic.fusion.gate, null)
  assert.match(logistic.fusion.temperature, /1,2/)
  const gated = signalPresentation({
    ...base,
    fusion: { variant: 'GATED', g: 0, temperature: 1e-12, sync_valid: false },
  })
  assert.match(gated.fusion.label, /M4/)
  assert.match(gated.fusion.gate, /0$/)
  assert.match(gated.fusion.temperature, /[Ee]-12/)
  assert.doesNotMatch(JSON.stringify(gated), /mẫu|chưa lưu/)
})

test('a fusion state never fabricates or accepts contradictory saved parameters', () => {
  const valid = { variant: 'LOGISTIC', g: null, temperature: 1.2, sync_valid: false }
  for (const change of [
    { fusion_state: 'AVAILABLE' },
    { fusion: valid },
    { fusion_state: 'NOT_APPLICABLE' },
    { fusion_state: 'AVAILABLE', fusion: { ...valid, g: 0.5 } },
    { fusion_state: 'AVAILABLE', fusion: { ...valid, temperature: 0 } },
    { fusion_state: 'AVAILABLE', fusion: { ...valid, temperature: Infinity } },
    { fusion_state: 'AVAILABLE', fusion: { ...valid, sync_valid: true } },
    { fusion_state: 'unknown' },
  ])
    assert.throws(() => signalPresentation({ ...sample, ...change }))
})

test('recorded channels must agree with the stored mode and result status', () => {
  const channels = sample.channels.map((c) => ({ ...c, status: 'OK', quality: 0.8, reason: null }))
  assert.throws(() => signalPresentation({ ...sample, status: 'ABSTAIN' }))
  assert.throws(() => signalPresentation({ ...sample, mode: 'NONE', p1: null }))
  assert.throws(() =>
    signalPresentation({
      ...sample,
      channels: channels.map((c) => ({
        ...c,
        status: 'MISSING',
        quality: null,
        reason: 'NO_FACE',
      })),
    }),
  )
})
