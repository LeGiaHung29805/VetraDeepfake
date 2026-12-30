import { useCallback, useEffect, useRef, useState } from 'react'
import {
  commandBody, confirmedEdit, hasCurrentPreview, previewBody, supportParts,
  type Draft, type MemoryView, type Preview, type PreviewRequest,
} from './veeContext'
import { ApiError, call, W, type User } from '../history/server'

export type VeeTopic = 'AUTH' | 'PAYMENT' | 'INSTALL' | 'SCREEN'
type Operation = 'AUTH' | 'PAY' | 'FIRST' | 'INSTALL_REQUEST' | 'SCREEN_REQUEST'
type ContextOption = {
  question_id: 'Q07' | 'Q11'
  action_ref: string
  operation: Operation | null
  label: string
}
export type VeeAdvice = {
  rule: string
  action_ref: string
  action: 'PAUSE' | 'VERIFY' | 'INSUFFICIENT' | 'NO_MATCH'
  text: string
}
export type VeeQuestion = {
  issue: number
  question_id: string
  action_ref: string
  active: boolean
  prompt: string
  reason: string
  help: string
  min_choices: number
  max_choices: number
  exclusive: string[]
  options: { code: string; label: string }[]
}
type KnowledgeCard = { id: string; version: number; title: string; guidance: string }
type KnowledgeCitation = {
  id: string
  version: number
  publisher: string
  title: string
  locator: string
}
type SampleReference = { id: string; publisher: string; title: string; url: string }

type Knowledge =
  | {
      release: 'TEST_R8'
      simulated: true
      cards: (KnowledgeCard & { references: SampleReference[] })[]
    }
  | {
      release: string
      simulated: false
      cards: (KnowledgeCard & { citations: KnowledgeCitation[] })[]
    }

export type ExplainScenario = 'SUCCESS' | 'BAD_GROUNDING' | 'TIMEOUT'
type Explanation =
  | { status: 'AVAILABLE' | 'PENDING' }
  | { status: 'READY'; sentences: string[] }
  | { status: 'FALLBACK'; reason: string }

export type RagOffer = {
  release: string
  mode: 'GEMINI' | 'TEST'
  stage: 'NOT_STARTED' | 'PREPARING' | 'DONE'
  interface: string
  questions: { code: string; text: string }[]
}

export type Session = {
  rag?: RagOffer
  context?: MemoryView
  request_id: string
  version: number
  bundle_digest: string
  state: 'ACTIVE' | 'STOPPED' | 'FINALIZED'
  asked_count: number
  knowledge?: Knowledge | null
  knowledge_deferred?: boolean
  explanation?: Explanation | null
  decision: VeeAdvice
  question: VeeQuestion | null
  context_options?: ContextOption[]
  source_hint?: string | null
  answers: {
    issue: number
    question_id: string
    action_ref: string
    selections: string[]
    edit_question?: VeeQuestion | null
  }[]
}
export type Command =
  | { op: 'answer' | 'replace'; issue: number; selections: string[] }
  | ({ op: 'open_context' } & Omit<ContextOption, 'label'>)
  | { op: 'retract'; issue: number }
  | { op: 'stop' | 'reopen' }
  | { op: 'finalize'; explain?: ExplainScenario }
type Intent = { path: string; body: object; key: string }
type Phase = 'loading' | 'new' | 'ready' | 'error' | 'denied'

export function useVeeSession(rid: string, user: User, enabled: boolean, jobState: string) {
  const path = W + '/vee/v2/sessions/' + encodeURIComponent(rid)
  const [phase, setPhase] = useState<Phase>('loading')
  const [data, setData] = useState<Session>()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [canRetry, setCanRetry] = useState(false)
  const [focus, setFocus] = useState(0)
  const active = useRef<{ controller: AbortController; background: boolean } | null>(null)
  const current = useRef<Session | undefined>(undefined)
  const unconfirmed = useRef<Intent | undefined>(undefined)
  const lostAccess = useRef(false)
  const [draft, setDraft] = useState<Draft>()
  const reading = useRef<AbortController | null>(null)
  const clearDraft = useCallback(() => {
    reading.current?.abort()
    reading.current = null
    setDraft(undefined)
  }, [])
  const [refreshNeeded, setRefreshNeeded] = useState(false)
  // Version alone cannot order callbacks or withdrawal. Retain only progress
  // across tab changes, never display text or a cached copy of the session.
  const latest = useRef({ version: -1, started: false, ready: false, closed: false })
  const accept = useCallback((session: Session | undefined) => {
    if (session) {
      const previous = latest.current
      const status = session.explanation?.status
      if (session.version < previous.version) {
        if (!current.current) {
          setPhase('error')
          setError('Phiên trả về đã cũ. Hãy tải lại phiên Vee.')
        }
        return
      }
      if (
        (previous.closed && (status === 'READY' || status === 'PENDING')) ||
        (previous.ready && status === 'PENDING')
      ) {
        // Ignore regressions, including responses at the same command version.
        // After rechecking a hidden tab there is no text to restore.
        if (current.current && session.version === previous.version) return
        session = { ...session, explanation: null }
      }
      latest.current = {
        version: session.version,
        started: previous.started || status === 'PENDING' || status === 'READY',
        ready: previous.ready || status === 'READY',
        closed: previous.closed || status === 'FALLBACK' || (previous.started && !status),
      }
    }
    if (!session || session.request_id !== current.current?.request_id
      || session.context?.binding !== current.current?.context?.binding) clearDraft()
    if (session?.explanation?.status !== 'PENDING') setRefreshNeeded(false)
    current.current = session
    setData(session)
    setPhase(session ? 'ready' : 'new')
    unconfirmed.current = undefined
    setCanRetry(false)
  }, [clearDraft])
  const read = useCallback(
    async (signal: AbortSignal, includePauseKnowledge = false) => {
      try {
        const session = await call<Session>(
          includePauseKnowledge ? path + '?include_pause_knowledge=true' : path,
          'GET',
          undefined,
          user,
          undefined,
          undefined,
          signal,
        )
        if (session.request_id !== rid) throw new Error('Mã hồ sơ phiên không khớp')
        return session
      } catch (e) {
        if (e instanceof ApiError && e.status === 404 && e.code === 'VEE_SESSION_NOT_FOUND') return
        throw e
      }
    },
    [path, rid, user.csrf_token],
  )
  const run = useCallback(
    async (options: {
      intent?: Intent
      moveFocus?: boolean
      discardPending?: boolean
      background?: boolean
      includePauseKnowledge?: boolean
      refreshExplanation?: boolean
    } = {}) => {
      const { intent, moveFocus, discardPending, background = false } = options
      const supplement = background && options.includePauseKnowledge === true
      if (!enabled || lostAccess.current) return
      if (active.current) {
        if (!active.current.background || background) return
        active.current.controller.abort()
      }
      if (intent) unconfirmed.current = intent
      const controller = new AbortController()
      active.current = { controller, background }
      const signal = controller.signal
      if (!background) setBusy(true)
      if (!supplement) setError('')
      if (!intent && !current.current) setPhase('loading')
      try {
        const session = intent
          ? await call<Session>(
              intent.path,
              'POST',
              intent.body,
              user,
              intent.key,
              undefined,
              signal,
            )
          : await read(signal, supplement)
        if (session && session.request_id !== rid) throw new Error('Mã hồ sơ phiên không khớp')
        if (signal.aborted) return
        // Rechecking access on tab return does not settle an interrupted write.
        if (!intent && !discardPending && unconfirmed.current) {
          setPhase('error')
          setCanRetry(true)
          setError('Vee chưa xác nhận thao tác trước đó. Bạn có thể thử lại hoặc tải trạng thái đã lưu.')
          if (moveFocus) setFocus((value) => value + 1)
          return
        }
        accept(session)
        if (moveFocus) setFocus((value) => value + 1)
      } catch (e) {
        if (signal.aborted) return
        if (e instanceof ApiError && e.status === 409 && e.code !== 'VEE_BUNDLE_UNAVAILABLE') {
          try {
            const session = await read(signal)
            if (signal.aborted) return
            accept(session)
            setError(
              e.code === 'VERIFICATION_PROTOCOL_CONFLICT'
                ? 'Hồ sơ đã có phiên xác minh ở giao thức khác. Hãy tải lại hồ sơ.'
                : 'Phiên đã thay đổi. Vee đã tải lại trạng thái hiện tại.',
            )
            setFocus((value) => value + 1)
            return
          } catch (readError) {
            e = readError
            if (signal.aborted) return
          }
        }
        if (e instanceof ApiError && [401, 403, 404].includes(e.status)) {
          lostAccess.current = true
          accept(undefined)
          setPhase('denied')
          if (moveFocus) setFocus((value) => value + 1)
          return
        }
        if (e instanceof ApiError && e.status === 422 && current.current) {
          unconfirmed.current = undefined
          setCanRetry(false)
          setError('Vee chưa ghi lựa chọn này. Hãy kiểm tra lại các mục bạn chọn.')
          if (moveFocus) setFocus((value) => value + 1)
          return
        }
        // A poll is a read, not a failed command. Keep the local guidance
        // usable offline, remove content requiring a fresh rights check and
        // let the owner request the current view without dispatching again.
        const status = current.current?.explanation?.status
        if (
          !intent &&
          current.current &&
          (options.refreshExplanation || (background && (status === 'PENDING' || status === 'READY')))
        ) {
          const local = { ...current.current, knowledge: null, explanation: null }
          current.current = local
          setData(local)
          setRefreshNeeded(true)
          return
        }
        // A failed optional refresh must never remove the local warning or
        // keep a card whose current display rights could not be verified.
        if (supplement && current.current?.decision.action === 'PAUSE') {
          accept({ ...current.current, knowledge: null, knowledge_deferred: false })
          return
        }
        // For an ambiguous write, keep the exact body and key in memory.
        current.current = undefined
        setData(undefined)
        setPhase('error')
        setCanRetry(!!unconfirmed.current)
        setError(e instanceof ApiError ? e.message : 'Chưa nhận được phản hồi từ Vee.')
        if (moveFocus) setFocus((value) => value + 1)
      } finally {
        if (active.current?.controller === controller) {
          active.current = null
          setBusy(false)
        }
      }
    },
    [accept, enabled, read, rid, user.csrf_token],
  )

  useEffect(() => {
    const hide = () => {
      clearDraft()
      active.current?.controller.abort()
      active.current = null
      current.current = undefined
      setData(undefined)
      setCanRetry(false)
      setBusy(false)
      setPhase(lostAccess.current ? 'denied' : 'loading')
    }
    const recheck = () => {
      if (document.hidden || (active.current && !active.current.background) || lostAccess.current) return
      hide()
      void run({ moveFocus: !!unconfirmed.current })
    }
    const visibility = () => (document.hidden ? hide() : recheck())
    const restore = (event: PageTransitionEvent) => {
      if (event.persisted) recheck()
    }
    if (enabled) {
      void run()
      document.addEventListener('visibilitychange', visibility)
      window.addEventListener('pagehide', hide)
      window.addEventListener('pageshow', restore)
      window.addEventListener('focus', recheck)
    }
    return () => {
      active.current?.controller.abort()
      active.current = null
      clearDraft()
      document.removeEventListener('visibilitychange', visibility)
      window.removeEventListener('pagehide', hide)
      window.removeEventListener('pageshow', restore)
      window.removeEventListener('focus', recheck)
    }
  }, [enabled, run, clearDraft])

  // Start the optional read only after React commits the warning. A write,
  // tab change or loss of access still cancels it via the shared controller.
  useEffect(() => {
    if (data?.knowledge_deferred && data.decision.action === 'PAUSE' && !document.hidden)
      void run({ background: true, includePauseKnowledge: true })
  }, [data, run])

  const paused = data?.decision.action === 'PAUSE'
  const showingKnowledge = !!data?.knowledge
  const explainStatus = data?.explanation?.status
  useEffect(() => {
    if (!enabled || explainStatus !== 'PENDING') return
    // Keep the original schedule across GETs. A finalize command
    // that leaves the attempt pending must not restart the three-second wait.
    const timers = [500, 1000, 2000, 3000].map((delay) =>
      window.setTimeout(() => {
        if (document.hidden || current.current?.explanation?.status !== 'PENDING') return
        if (delay === 3000) setRefreshNeeded(true)
        void run({ background: true })
      }, delay),
    )
    return () => timers.forEach((timer) => window.clearTimeout(timer))
  }, [enabled, explainStatus, run])

  useEffect(() => {
    if (
      !enabled ||
      explainStatus === 'PENDING' ||
      (!showingKnowledge && explainStatus !== 'READY')
    ) return
    const timer = window.setInterval(() => {
      if (!document.hidden) void run({ background: true, includePauseKnowledge: paused })
    }, 5000)
    return () => window.clearInterval(timer)
  }, [enabled, showingKnowledge, explainStatus, paused, run])

  const lastJob = useRef(jobState)
  useEffect(() => {
    if (lastJob.current === jobState || busy) return
    lastJob.current = jobState
    if (current.current) void run({ background: true })
  }, [jobState, busy, run])

  const cancelDraft = useCallback(() => {
    clearDraft()
    const session = current.current
    if (!session?.context || lostAccess.current) return
    // Keep the local warning visible, hide supplements until the new rights check.
    setData({ ...session, knowledge: null, explanation: null, source_hint: null })
    void run({ moveFocus: true })
  }, [clearDraft, run])
  useEffect(() => {
    if (!draft) return
    const timer = window.setTimeout(cancelDraft, 300_000)
    return () => window.clearTimeout(timer)
  }, [draft, cancelDraft])

  function send(command: Command) {
    const session = current.current
    if (!session || phase !== 'ready' || session.request_id !== rid || document.hidden) return
    if (session.context && data?.context?.binding !== session.context.binding) return
    if (active.current && !active.current.background) return
    clearDraft()
    void run({
      intent: {
        path: path + '/commands',
        key: crypto.randomUUID(),
        body: commandBody(session, command, crypto.randomUUID()),
      },
      moveFocus: true,
    })
  }

  async function preview(request: PreviewRequest) {
    const session = current.current
    if (!session?.context || session.request_id !== rid || phase !== 'ready' || document.hidden
      || data?.context?.binding !== session.context.binding || (active.current && !active.current.background)) return
    const body = previewBody(session, request)
    clearDraft()
    if (!body) {
      setDraft({ mode: 'ERROR' })
      return
    }
    const controller = new AbortController()
    reading.current = controller
    setDraft({ mode: 'BUSY' })
    try {
      const result = await call<Preview>(path + '/context-preview', 'POST', body, user,
        crypto.randomUUID(), undefined, controller.signal)
      if (reading.current !== controller || controller.signal.aborted || document.hidden) return
      if (!hasCurrentPreview(current.current, rid, result)) {
        cancelDraft()
        return
      }
      if (result.decision === 'READ_ONLY' && result.intent === 'FOLLOW_UP') {
        // Restore only current guidance, including fresh checks of card rights.
        cancelDraft()
        return
      }
      if (result.decision === 'SUGGEST' && !confirmedEdit(current.current, rid, result)) {
        setDraft({ mode: 'ERROR' })
        return
      }
      const parts = request.mode === 'TEXT' && result.decision === 'SUGGEST'
        ? supportParts(request.text, result.spans) : undefined
      setDraft({ mode: 'RESULT', preview: result, parts })
    } catch (e) {
      if (reading.current !== controller || controller.signal.aborted) return
      if (e instanceof ApiError && [401, 403, 404].includes(e.status)) {
        active.current?.controller.abort()
        active.current = null
        lostAccess.current = true
        accept(undefined)
        setPhase('denied')
        setFocus((value) => value + 1)
      } else if (e instanceof ApiError && e.status === 409) {
        cancelDraft()
        setError('Hồ sơ đã thay đổi. Hãy kiểm tra lại thông tin trước khi sửa.')
      } else {
        // Never retain the raw text in a retry, a log or an error message.
        setDraft({ mode: 'ERROR' })
      }
    } finally {
      if (reading.current === controller) reading.current = null
    }
  }

  return {
    phase,
    busy,
    data,
    error,
    pending: canRetry,
    refreshNeeded,
    refreshExplanation: () => void run({ refreshExplanation: true }),
    focus,
    read: () => void run({ moveFocus: true, discardPending: true }),
    retry: () => {
      if (canRetry && unconfirmed.current) void run({ intent: unconfirmed.current, moveFocus: true })
    },
    start: (topic: VeeTopic | null) => {
      if (phase === 'new' && !current.current)
        void run({ intent: { path, body: { topic }, key: crypto.randomUUID() }, moveFocus: true })
    },
    withdrawExplanation: () => {
      const status = current.current?.explanation?.status
      if (status !== 'READY' && status !== 'PENDING') return
      void run({
        intent: { path: path + '/explanation/withdraw', key: crypto.randomUUID(), body: {} },
        moveFocus: true,
      })
    },
    send,
    draft,
    cancelDraft,
    beginDraft: (mode: 'PICK' | 'TEXT', issue?: number) => {
      clearDraft()
      setDraft({ mode, issue })
    },
    touchDraft: () => setDraft((draft) => draft ? { ...draft } : undefined),
    preview,
    confirmDraft: () => {
      const edit = draft?.preview && confirmedEdit(current.current, rid, draft.preview)
      if (edit) send(edit)
      else cancelDraft()
    },
  }
}
