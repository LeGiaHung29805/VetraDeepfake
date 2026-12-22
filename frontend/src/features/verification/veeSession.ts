import { useCallback, useEffect, useRef, useState } from 'react'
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

export type Session = {
  request_id: string
  version: number
  bundle_digest: string
  state: 'ACTIVE' | 'STOPPED' | 'FINALIZED'
  asked_count: number
  knowledge?: Knowledge | null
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
type Command =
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
  const [pending, setPending] = useState<Intent>()
  const [focus, setFocus] = useState(0)
  const active = useRef<AbortController | null>(null)
  const current = useRef<Session | undefined>(undefined)
  const lostAccess = useRef(false)
  const accept = useCallback((session: Session | undefined) => {
    current.current = session
    setData(session)
    setPhase(session ? 'ready' : 'new')
    setPending(undefined)
  }, [])
  const read = useCallback(
    async (signal: AbortSignal) => {
      try {
        const session = await call<Session>(
          path,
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
    async (intent?: Intent, moveFocus = false) => {
      if (!enabled || active.current || lostAccess.current) return
      const controller = new AbortController()
      active.current = controller
      const signal = controller.signal
      setBusy(true)
      setError('')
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
          : await read(signal)
        if (session && session.request_id !== rid) throw new Error('Mã hồ sơ phiên không khớp')
        if (signal.aborted) return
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
          return
        }
        if (e instanceof ApiError && e.status === 422 && current.current) {
          setError('Vee chưa ghi lựa chọn này. Hãy kiểm tra lại các mục bạn chọn.')
          return
        }
        // For an ambiguous write, keep the exact body and key in memory.
        current.current = undefined
        setData(undefined)
        setPhase('error')
        setPending(intent)
        setError(e instanceof ApiError ? e.message : 'Chưa nhận được phản hồi từ Vee.')
      } finally {
        if (active.current === controller) {
          active.current = null
          setBusy(false)
        }
      }
    },
    [accept, enabled, read, rid, user.csrf_token],
  )

  useEffect(() => {
    const hide = () => {
      active.current?.abort()
      active.current = null
      current.current = undefined
      setData(undefined)
      setPending(undefined)
      setBusy(false)
      setPhase(lostAccess.current ? 'denied' : 'loading')
    }
    const recheck = () => {
      if (document.hidden || active.current || lostAccess.current) return
      hide()
      void run()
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
      active.current?.abort()
      active.current = null
      document.removeEventListener('visibilitychange', visibility)
      window.removeEventListener('pagehide', hide)
      window.removeEventListener('pageshow', restore)
      window.removeEventListener('focus', recheck)
    }
  }, [enabled, run])

  const showingKnowledge = !!data?.knowledge
  const explainStatus = data?.explanation?.status
  useEffect(() => {
    if (!enabled || (!showingKnowledge && explainStatus !== 'PENDING' && explainStatus !== 'READY')) return
    const interval = explainStatus === 'PENDING' ? 250 : 5000
    const timer = window.setInterval(() => {
      if (!document.hidden) void run()
    }, interval)
    return () => window.clearInterval(timer)
  }, [enabled, showingKnowledge, explainStatus, run])

  const lastJob = useRef(jobState)
  useEffect(() => {
    if (lastJob.current === jobState || busy) return
    lastJob.current = jobState
    if (current.current) void run()
  }, [jobState, busy, run])

  return {
    phase,
    busy,
    data,
    error,
    pending: !!pending,
    focus,
    read: () => void run(undefined, true),
    retry: () => {
      if (pending) void run(pending, true)
    },
    start: (topic: VeeTopic | null) => {
      if (phase === 'new' && !current.current)
        void run({ path, body: { topic }, key: crypto.randomUUID() }, true)
    },
    withdrawExplanation: () => {
      if (current.current?.explanation?.status !== 'READY') return
      void run({ path: path + '/explanation/withdraw', key: crypto.randomUUID(), body: {} }, true)
    },
    send: (command: Command) => {
      const session = current.current
      if (!session || phase !== 'ready') return
      void run(
        {
          path: path + '/commands',
          key: crypto.randomUUID(),
          body: {
            ...command,
            expected_version: session.version,
            bundle_digest: session.bundle_digest,
            client_event_id: crypto.randomUUID(),
          },
        },
        true,
      )
    },
  }
}
