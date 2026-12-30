import type { Command, Session } from './veeSession'

export type MemoryFact = {
  source: 'DIRECT' | 'SELF_REPORT'
  issue: number | null
  action_ref: string
  operation: string | null
  label: string
  value: string
  editable: boolean
}

export type MemoryView = {
  profile: 'CONTEXT_V2'
  revision: number
  binding: string
  facts: MemoryFact[]
  missing_progress: string[]
}

export type Edit = Extract<Command, { op: 'retract' | 'answer' | 'replace' }>
export type PreviewRequest = { mode: 'TEXT'; text: string; issue?: number } | ({ mode: 'CHOICE' } & Edit)
export type Preview = {
  decision: 'SUGGEST' | 'CHOOSE' | 'READ_ONLY' | 'BLOCK'
  intent: 'ANSWER' | 'REPLACE' | 'RETRACT' | 'FOLLOW_UP' | 'NONE'
  reason: string
  version: number
  binding: string
  issue: number | null
  selections: string[]
  spans: [number, number][]
  impact: {
    before: string | null
    after: string
    kept_facts: string[]
    removed_facts: string[]
    closes_progress: boolean
  } | null
}

export function hasCurrentPreview(session: Session | undefined, rid: string, preview: Preview) {
  return (
    !!session?.context &&
    session.request_id === rid &&
    session.version === preview.version &&
    session.context.binding === preview.binding
  )
}

export function commandBody(session: Session, command: Command, event: string) {
  const bound = session.context && ['answer', 'replace', 'retract'].includes(command.op)
  return {
    ...command,
    expected_version: session.version,
    bundle_digest: session.bundle_digest,
    client_event_id: event,
    ...(bound ? { binding: session.context!.binding } : {}),
  }
}

const mapped = new Set(['Q01', 'Q04', 'Q07', 'Q10', 'Q11', 'Q13', 'Q14', 'Q15'])

export function canSuggest(session: Session, issue?: number) {
  if (!session.context || session.state === 'FINALIZED') return false
  return [session.question, ...session.answers.map((a) => a.edit_question)].some(
    (q) => q && mapped.has(q.question_id) && (issue === undefined || q.issue === issue),
  )
}

export function textLength(text: string) {
  return Array.from(text.normalize('NFC')).length
}

export function previewBody(session: Session, draft: PreviewRequest) {
  if (!session.context || session.state === 'FINALIZED') return
  const scope = {
    expected_version: session.version,
    binding: session.context.binding,
    bundle_digest: session.bundle_digest,
  }
  const { mode, issue } = draft
  if (mode === 'TEXT') {
    const text = draft.text.normalize('NFC')
    if (
      !text.trim() ||
      textLength(text) > 512 ||
      new TextEncoder().encode(draft.text).length > 2048 ||
      /[\p{Cc}\p{Cf}\p{Cs}]/u.test(text)
    )
      return
    return { ...scope, mode, text, ...(issue !== undefined ? { issue } : {}) }
  }
  return {
    ...scope,
    mode,
    issue,
    op: draft.op,
    ...(draft.op === 'retract' ? {} : { selections: draft.selections }),
  }
}

export function supportParts(text: string, spans: Preview['spans']) {
  const points = Array.from(text.normalize('NFC'))
  const parts: { value: string; hit: boolean }[] = []
  let offset = 0
  for (const [start, end] of spans) {
    if (
      !Number.isInteger(start) ||
      !Number.isInteger(end) ||
      start < offset ||
      end <= start ||
      end > points.length
    )
      return []
    if (start > offset) parts.push({ value: points.slice(offset, start).join(''), hit: false })
    parts.push({ value: points.slice(start, end).join(''), hit: true })
    offset = end
  }
  if (offset < points.length) parts.push({ value: points.slice(offset).join(''), hit: false })
  return parts
}

export function confirmedEdit(session: Session | undefined, rid: string, result: Preview): Edit | undefined {
  if (
    !session ||
    !hasCurrentPreview(session, rid, result) ||
    session.state === 'FINALIZED' ||
    result.decision !== 'SUGGEST' ||
    result.issue === null ||
    !result.impact
  )
    return
  const { issue, selections, intent } = result
  const q =
    intent === 'ANSWER' ? session.question : session.answers.find((a) => a.issue === issue)?.edit_question
  if (!q || q.issue !== issue) return
  if (intent === 'RETRACT') return selections.length === 0 ? { op: 'retract', issue } : undefined
  if (intent !== 'REPLACE' && intent !== 'ANSWER') return
  const skip = intent === 'ANSWER' && selections.length === 1 && selections[0] === 'SKIP'
  if (
    !skip &&
    (!selections.length ||
      !selections.every((code) => code !== 'PARTIAL' && q.options.some((option) => option.code === code)))
  )
    return
  return { op: intent === 'ANSWER' ? 'answer' : 'replace', issue, selections }
}

export type Draft = {
  mode: 'PICK' | 'TEXT' | 'BUSY' | 'RESULT' | 'ERROR'
  issue?: number
  preview?: Preview
  parts?: ReturnType<typeof supportParts>
}
