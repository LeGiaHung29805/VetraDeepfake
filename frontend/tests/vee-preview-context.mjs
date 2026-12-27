import test from 'node:test'
import assert from 'node:assert/strict'
import { previewBody, textLength, supportParts, canSuggest } from '../src/features/verification/veeContext.ts'

const base = {
  request_id: 'one',
  version: 2,
  context: { binding: 'pin' },
  bundle_digest: 'digest',
  state: 'ACTIVE',
  answers: [],
  question: null,
}
test('preview is only for an existing session, and exactly one input type', () => {
  assert.equal(previewBody({ ...base, context: undefined }, { mode: 'TEXT', text: 'Hỏi' }), undefined)
  const body = previewBody(base, { mode: 'TEXT', text: 'co\u0301', issue: 0, rule: 'forged', op: 'answer' })
  assert.deepEqual(body, {
    mode: 'TEXT',
    text: 'có',
    issue: 0,
    expected_version: 2,
    binding: 'pin',
    bundle_digest: 'digest',
  })
  assert.equal(previewBody(base, { mode: 'TEXT', text: 'a'.repeat(513) }), undefined)
  assert.equal(previewBody(base, { mode: 'TEXT', text: '  ' }), undefined)
  assert.equal(previewBody(base, { mode: 'TEXT', text: 'x\u200by' }), undefined)
  assert.equal(textLength('🙂o\u0302\u0301'), 2)
})
test('an offered but unopened Q11 or Q07 does not accept free text', () => {
  const eligible = { ...base, context_options: [{ question_id: 'Q11' }, { question_id: 'Q07' }] }
  assert.equal(canSuggest(eligible), false)
  assert.equal(canSuggest({ ...eligible, question: { issue: 2, question_id: 'Q11', active: false } }), true)
  assert.equal(canSuggest({ ...eligible, question: { issue: 2, question_id: 'Q08', active: true } }), false)
  assert.equal(canSuggest({ ...base, answers: [{ edit_question: { question_id: 'Q15' } }] }), true)
})
test('NFC offsets highlight a repeated clause after a non-BMP code point', () => {
  const text = '🙂 co\u0301, có'
  assert.deepEqual(supportParts(text, [[6, 8]]), [
    { value: '🙂 có, ', hit: false },
    { value: 'có', hit: true },
  ])
  for (const bad of [
    [[6, 12]],
    [[-1, 2]],
    [
      [2, 5],
      [4, 5],
    ],
  ])
    assert.deepEqual(supportParts(text, bad), [])
})
