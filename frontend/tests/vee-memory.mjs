// A legacy command must keep its exact shape. Never serialize a draft into a command.
import test from 'node:test'
import assert from 'node:assert/strict'
import { commandBody, hasCurrentPreview } from '../src/features/verification/veeContext.ts'

const base = { version: 7, request_id: 'case-a', bundle_digest: 'd' }
const session = { ...base, context: { binding: 'one', revision: 5 } }
const preview = {
  version: 7,
  binding: 'one',
  decision: 'SUGGEST',
  intent: 'ANSWER',
  issue: 0,
  selections: ['YES'],
}

test('only a live answer/edit/retract carries a binding', () => {
  const command = { op: 'answer', issue: 0, selections: ['YES'] }
  const legacy = commandBody(base, command, 'evt')
  assert.deepEqual(legacy, { ...command, expected_version: 7, client_event_id: 'evt', bundle_digest: 'd' })
  for (const op of ['answer', 'replace', 'retract'])
    assert.equal(commandBody(session, { ...command, op }, 'evt').binding, 'one')
  for (const op of ['open_context', 'stop', 'finalize', 'reopen'])
    assert.equal('binding' in commandBody(session, { op }, 'evt'), false)
})

test('stale results and different cases cannot supply an intent', () => {
  assert.ok(hasCurrentPreview(session, 'case-a', preview))
  assert.equal(hasCurrentPreview(session, 'case-b', preview), false)
  assert.equal(hasCurrentPreview({ ...session, version: 8 }, 'case-a', preview), false)
  assert.equal(hasCurrentPreview(session, 'case-a', { ...preview, binding: 'old' }), false)
  assert.equal(hasCurrentPreview(base, 'case-a', preview), false)
})
