import { useCallback, useEffect, useRef, useState } from 'react'
import {
  ApiError,
  call,
  U,
  W,
  type User,
  type Page,
  type Assessment,
  type Grants,
} from '../features/history/server'
import { knownVeeState, serviceErrorState, type VeeState } from '../features/verification/veeStates'
import { mediaPath, readManifest, type OwnerManifest } from '../features/evidence/manifest'
import type { CaseRetention, DeletionReceipt, DeletionPage, RetentionNotice } from './retention'
import { submissionError } from './submissionErrors'

export type WorkspaceCase = Assessment & {
  grants: Grants
  manifest?: OwnerManifest
  retention: CaseRetention
}
type EraseReceipt = DeletionReceipt
type WorkspaceOperation = 'command' | 'upload' | 'refresh' | 'logout'

function blocksLogout(kind?: WorkspaceOperation) {
  return kind !== undefined && kind !== 'refresh'
}

export function useWorkspace(requestId?: string) {
  const [user, setUser] = useState<User>()
  const [page, setPage] = useState<Page>({ items: [] })
  const [storedItem, setItem] = useState<WorkspaceCase>()
  const item = storedItem?.request_id === requestId ? storedItem : undefined
  const [pending, setPending] = useState<WorkspaceOperation>()
  const [checking, setChecking] = useState(true)
  const [error, setError] = useState('')
  const [retryUntil, setRetryUntil] = useState(0)
  const [retryIn, setRetryIn] = useState(0)
  useEffect(() => {
    const update = () => setRetryIn(Math.max(0, Math.ceil((retryUntil - Date.now()) / 1000)))
    update()
    const timer = window.setInterval(update, 500)
    return () => clearInterval(timer)
  }, [retryUntil])
  const [veeState, setVeeState] = useState<VeeState>()
  const [deletion, setDeletion] = useState<EraseReceipt>()
  const [deletions, setDeletions] = useState<DeletionPage>({ items: [] })
  const [admission, setAdmission] = useState<{ sample: string; notice: RetentionNotice }>()
  const admissionRef = useRef(admission)
  admissionRef.current = admission
  // undefined selects the latest on first load; null keeps a dismissed panel closed.
  const selectedDeletion = useRef<string | null | undefined>(undefined)
  const epoch = useRef(0)
  const active = useRef<{ kind: WorkspaceOperation; controller: AbortController } | null>(null)
  const userRef = useRef<User | undefined>(undefined)
  const requestRef = useRef(requestId)
  requestRef.current = requestId
  const intents = useRef(new Map<string, string>())
  const channel = useRef<BroadcastChannel | null>(null)
  const key = (name: string) => {
    const k = intents.current.get(name) ?? crypto.randomUUID()
    intents.current.set(name, k)
    return k
  }
  function clear() {
    epoch.current++
    active.current?.controller.abort()
    active.current = null
    userRef.current = undefined
    setUser(undefined)
    setItem(undefined)
    setPage({ items: [] })
    setPending(undefined)
    setChecking(false)
    setDeletion(undefined)
    setAdmission(undefined)
    setRetryUntil(0)
    selectedDeletion.current = undefined
    setDeletions({ items: [] })
    setVeeState(undefined)
    intents.current.clear()
  }
  async function run(
    task: (valid: () => boolean, signal: AbortSignal) => Promise<void>,
    kind: WorkspaceOperation = 'command',
  ) {
    // A background read can be interrupted by sign-out, never the reverse.
    if (active.current?.kind === 'logout') return
    if (kind === 'logout' && blocksLogout(active.current?.kind)) return
    const uploading = kind === 'upload'
    active.current?.controller.abort()
    const controller = new AbortController()
    active.current = { kind, controller }
    const version = ++epoch.current
    const valid = () => version === epoch.current && !controller.signal.aborted
    setPending(kind)
    setError('')
    setVeeState(undefined)
    try {
      await task(valid, controller.signal)
    } catch (e) {
      if (!valid()) return
      if (e instanceof ApiError) {
        if ([401, 403].includes(e.status)) clear()
        if (e.status === 404) {
          setItem(undefined)
          setPage({ items: [] })
        }
        setVeeState(serviceErrorState(e.status, e.code, uploading))
        setError(
          e.code === 'QUEUE_FULL'
            ? 'Hàng đợi đang đầy. Bạn có thể thử gửi lại mẫu này sau.'
            : e.message,
        )
        if (uploading && ([429, 503].includes(e.status) || e.code === 'ACCEPTANCE_UNCONFIRMED'))
          setRetryUntil(Date.now() + (e.retryAfterS ?? 5) * 1000)
      } else {
        setVeeState(serviceErrorState())
        setError('Chưa nhận được phản hồi. Hãy thử lại để kiểm tra trạng thái.')
      }
    } finally {
      if (valid()) {
        active.current = null
        setPending(undefined)
        setChecking(false)
      }
    }
  }
  async function loadCase(u: User, rid: string, signal: AbortSignal) {
    const [result, grants, history, retention] = await Promise.all([
      call<Assessment>(W + '/jobs/' + rid, 'GET', undefined, u, undefined, undefined, signal),
      call<Grants>(
        U + '/assessments/' + rid + '/consents',
        'GET',
        undefined,
        u,
        undefined,
        undefined,
        signal,
      ),
      call<Page>(W + '/assessments?limit=100', 'GET', undefined, u, undefined, undefined, signal),
      call<CaseRetention>(
        W + '/assessments/' + rid + '/retention',
        'GET',
        undefined,
        u,
        undefined,
        undefined,
        signal,
      ),
    ])
    let linked = history.items.find((s) => s.request_id === rid)
    let cursor = history.next_cursor
    while (!linked && cursor) {
      const next = await call<Page>(
        W + '/assessments?limit=100&cursor=' + encodeURIComponent(cursor),
        'GET',
        undefined,
        u,
        undefined,
        undefined,
        signal,
      )
      linked = next.items.find((s) => s.request_id === rid)
      cursor = next.next_cursor
    }
    const current: WorkspaceCase = {
      ...result,
      grants,
      retention,
      session_id: linked?.session_id,
    }
    if (result.state === 'COMPLETED') {
      try {
        current.manifest = await readManifest(u, rid)
      } catch (e) {
        if (e instanceof ApiError && [401, 403, 404].includes(e.status) && e.code !== 'NO_MANIFEST')
          throw e
      }
    }
    return current
  }
  const refresh = useCallback(() => {
    void run(async (valid, signal) => {
      let current: User
      try {
        current = await call<User>(
          U + '/auth/me',
          'GET',
          undefined,
          undefined,
          undefined,
          undefined,
          signal,
        )
      } catch (e) {
        if (e instanceof ApiError && e.status === 401) {
          if (valid()) clear()
          return
        }
        throw e
      }
      if (!valid()) return
      if (userRef.current?.id !== current.id) {
        setItem(undefined)
        setPage({ items: [] })
        intents.current.clear()
        setDeletion(undefined)
        setAdmission(undefined)
        selectedDeletion.current = undefined
        setDeletions({ items: [] })
      }
      userRef.current = current
      setUser(current)
      const rid = requestRef.current
      const chosen = selectedDeletion.current
      const [history, selected, deletions] = await Promise.all([
        call<Page>(
          W + '/assessments?limit=12',
          'GET',
          undefined,
          current,
          undefined,
          undefined,
          signal,
        ),
        rid ? loadCase(current, rid, signal) : undefined,
        call<DeletionPage>(
          W + '/deletions?limit=20',
          'GET',
          undefined,
          current,
          undefined,
          undefined,
          signal,
        ),
      ])
      let receipt =
        chosen === null
          ? undefined
          : deletions.items.find((receipt) => !chosen || receipt.event_id === chosen)
      if (chosen && !receipt) {
        try {
          receipt = await call<EraseReceipt>(
            W + '/deletions/' + chosen,
            'GET',
            undefined,
            current,
            undefined,
            undefined,
            signal,
          )
        } catch (e) {
          if (!(e instanceof ApiError && e.status === 404)) throw e
        }
      }
      if (valid()) {
        setPage(history)
        setItem(selected)
        setDeletions(deletions)
        if (selectedDeletion.current === chosen) {
          selectedDeletion.current = receipt?.event_id ?? (chosen ? null : chosen)
          setDeletion(receipt)
        }
      }
    }, 'refresh')
  }, [])
  useEffect(() => {
    refresh()
  }, [requestId, refresh])
  useEffect(() => {
    const events =
      typeof BroadcastChannel === 'function' ? new BroadcastChannel('vetra-session') : null
    channel.current = events
    if (events)
      events.onmessage = () => {
        clear()
        refresh()
      }
    const sync = () => {
      // Background focus/timers must not cancel a command or dismiss its retry message.
      // Broadcast session changes above still invalidate access immediately.
      if (!document.hidden && !active.current && !admissionRef.current) refresh()
    }
    window.addEventListener('focus', sync)
    window.addEventListener('pageshow', sync)
    document.addEventListener('visibilitychange', sync)
    const timer = window.setInterval(sync, 30000)
    return () => {
      epoch.current++
      active.current?.controller.abort()
      active.current = null
      events?.close()
      clearInterval(timer)
      window.removeEventListener('focus', sync)
      window.removeEventListener('pageshow', sync)
      document.removeEventListener('visibilitychange', sync)
    }
  }, [])
  useEffect(() => {
    if (!item || !user || !['QUEUED', 'RUNNING'].includes(item.state)) return
    const controller = new AbortController()
    let alive = true
    let timer: ReturnType<typeof setTimeout>
    let delay = 500
    const poll = async () => {
      try {
        const current = await loadCase(user, item.request_id, controller.signal)
        if (!alive) return
        setItem(current)
        setError('')
        if (['QUEUED', 'RUNNING'].includes(current.state)) {
          delay = Math.min(delay * 1.5, 4000)
          timer = setTimeout(() => void poll(), delay)
        }
      } catch (e) {
        if (!alive) return
        if (e instanceof ApiError && [401, 403, 404].includes(e.status)) {
          setItem(undefined)
          refresh()
          return
        }
        // Preserve the accepted request through temporary outages; never resubmit it.
        setError('Tạm chưa cập nhật được hồ sơ. Hệ thống sẽ kiểm tra lại mã hồ sơ hiện tại.')
        delay =
          e instanceof ApiError && e.retryAfterS ? e.retryAfterS * 1000 : Math.min(delay * 2, 30000)
        timer = setTimeout(() => void poll(), delay)
      }
    }
    timer = setTimeout(() => void poll(), delay)
    return () => {
      alive = false
      clearTimeout(timer)
      controller.abort()
    }
  }, [item?.state, item?.request_id, user?.id])

  useEffect(() => {
    if (!user || !deletion || ['VERIFIED', 'BLOCKED'].includes(deletion.status)) return
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout>
    let delay = 1500
    const poll = async () => {
      try {
        const receipt = await call<EraseReceipt>(
          W + '/deletions/' + deletion.event_id,
          'GET',
          undefined,
          user,
          undefined,
          undefined,
          controller.signal,
        )
        if (controller.signal.aborted || selectedDeletion.current !== receipt.event_id) return
        setDeletion(receipt)
        setDeletions((page) => ({
          ...page,
          items: page.items.map((item) => (item.event_id === receipt.event_id ? receipt : item)),
        }))
        if (['VERIFIED', 'BLOCKED'].includes(receipt.status)) return
      } catch (e) {
        if (controller.signal.aborted) return
        if (e instanceof ApiError && [401, 403, 404].includes(e.status)) {
          setDeletion(undefined)
          return
        }
      }
      delay = Math.min(delay * 2, 30000)
      timer = setTimeout(() => void poll(), delay)
    }
    timer = setTimeout(() => void poll(), delay)
    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [user?.id, deletion?.event_id])

  async function authenticate(
    body: { handle: string; password: string; display_name?: string },
    register: boolean,
  ) {
    await run(async (valid, signal) => {
      if (register)
        await call(
          U + '/auth/register',
          'POST',
          body,
          undefined,
          key('register:' + body.handle),
          undefined,
          signal,
        )
      if (!valid()) return
      const current = await call<User>(
        U + '/auth/login',
        'POST',
        { handle: body.handle, password: body.password },
        undefined,
        undefined,
        undefined,
        signal,
      )
      if (!valid()) return
      setItem(undefined)
      setPage({ items: [] })
      setUser(current)
      userRef.current = current
      channel.current?.postMessage('changed')
      if (requestRef.current) {
        const selected = await loadCase(current, requestRef.current, signal)
        if (valid()) setItem(selected)
      }
      if (valid()) location.hash = requestRef.current ? 'ho-so/' + requestRef.current : 'mau'
    })
  }
  const logout = () =>
    run(async (valid, signal) => {
      if (!userRef.current) return
      await call(U + '/auth/logout', 'POST', {}, userRef.current, undefined, undefined, signal)
      if (valid()) {
        channel.current?.postMessage('changed')
        clear()
        location.hash = 'kiem-tra'
      }
    }, 'logout')
  const openSample = (sample: string) =>
    run(async (valid, signal) => {
      const current = userRef.current
      if (!current) {
        location.hash = 'dang-nhap'
        return
      }
      await call(W + '/ready', 'GET', undefined, current, undefined, undefined, signal)
      const notice = await call<RetentionNotice>(
        W + '/retention',
        'GET',
        undefined,
        current,
        undefined,
        undefined,
        signal,
      )
      if (valid()) setAdmission({ sample, notice })
    })
  const confirmSample = () =>
    run(async (valid, signal) => {
      const current = userRef.current
      if (!current || !admission) return
      if (Date.now() < retryUntil) return
      const { sample, notice } = admission
      const latest = await call<RetentionNotice>(
        W + '/retention',
        'GET',
        undefined,
        current,
        undefined,
        undefined,
        signal,
      )
      if (!valid()) return
      if (latest.policy_version !== notice.policy_version) {
        setAdmission({ sample, notice: latest })
        setError('Chính sách lưu vừa thay đổi. Hãy xem lại và xác nhận trước khi gửi.')
        return
      }
      setVeeState('RECEIVE')
      const response = await fetch(mediaPath(sample), { signal })
      if (!response.ok) throw new ApiError(response.status, 'Chưa tải được video mẫu.')
      const form = new FormData()
      form.set('media', await response.blob(), 'sample.mp4')
      if (!valid()) return
      setVeeState('VALIDATING')
      const accepted = await call<{ request_id: string }>(
        W + '/analyze',
        'POST',
        form,
        current,
        key('sample:' + sample),
        {
          'Retention-Policy': notice.policy_version,
          'Retention-Notice': notice.notice_version,
        },
        signal,
      ).catch((error: unknown) => {
        throw submissionError(error)
      })
      if (valid()) {
        setRetryUntil(0)
        intents.current.delete('sample:' + sample)
        setItem(undefined)
        setAdmission(undefined)
        location.hash = 'ho-so/' + accepted.request_id
      }
    }, 'upload')
  const erase = () =>
    run(async (valid, signal) => {
      const current = userRef.current
      if (!current || !item) return
      setVeeState('DELETION_PENDING')
      const receipt = await call<EraseReceipt>(
        W + '/jobs/' + item.request_id,
        'DELETE',
        undefined,
        current,
        key('erase:' + item.request_id),
        undefined,
        signal,
      )
      if (valid()) {
        selectedDeletion.current = receipt.event_id
        setDeletion(receipt)
        setItem(undefined)
        setPage((p) => ({
          ...p,
          items: p.items.filter((row) => row.request_id !== item.request_id),
        }))
        location.hash = 'lich-su'
        refresh()
      }
    })
  const openReceipt = (receipt: DeletionReceipt) =>
    run(async (valid, signal) => {
      const current = userRef.current
      if (!current) return
      try {
        const latest = await call<EraseReceipt>(
          W + '/deletions/' + receipt.event_id,
          'GET',
          undefined,
          current,
          undefined,
          undefined,
          signal,
        )
        if (valid()) {
          selectedDeletion.current = latest.event_id
          setDeletion(latest)
          setDeletions((page) => ({
            ...page,
            items: page.items.map((item) => (item.event_id === latest.event_id ? latest : item)),
          }))
        }
      } catch (e) {
        if (!(e instanceof ApiError && e.status === 404)) throw e
        if (valid()) {
          selectedDeletion.current = null
          setDeletion(undefined)
          setDeletions((page) => ({
            ...page,
            items: page.items.filter((item) => item.event_id !== receipt.event_id),
          }))
          setError('Biên nhận đã hết hạn hoặc không còn khả dụng.')
        }
      }
    })
  const moreReceipts = () =>
    run(async (valid, signal) => {
      const current = userRef.current
      if (!current || !deletions.next_cursor) return
      const next = await call<DeletionPage>(
        W + '/deletions?limit=20&cursor=' + encodeURIComponent(deletions.next_cursor),
        'GET',
        undefined,
        current,
        undefined,
        undefined,
        signal,
      )
      if (valid()) setDeletions((page) => ({ ...next, items: [...page.items, ...next.items] }))
    })
  const toggle = (scope: keyof Grants['scopes']) =>
    run(async (valid, signal) => {
      const current = userRef.current
      if (!current || !item) return
      const intent = scope + item.request_id + item.grants.version
      await call(
        U + '/assessments/' + item.request_id + '/consents/' + scope,
        'PUT',
        {
          enabled: !item.grants.scopes[scope],
          expected_version: item.grants.version,
          notice_version: item.grants.notice_version,
        },
        current,
        key(intent),
        undefined,
        signal,
      )
      if (valid()) {
        intents.current.delete(intent)
        refresh()
      }
    })
  const more = () =>
    run(async (valid, signal) => {
      if (!userRef.current || !page.next_cursor) return
      const next = await call<Page>(
        W + '/assessments?limit=12&cursor=' + encodeURIComponent(page.next_cursor),
        'GET',
        undefined,
        userRef.current,
        undefined,
        undefined,
        signal,
      )
      if (valid()) setPage((p) => ({ ...next, items: [...p.items, ...next.items] }))
    })
  return {
    user,
    page,
    item,
    busy: pending !== undefined,
    logoutDisabled: blocksLogout(pending),
    checking,
    error,
    veeState,
    deletion: deletion && {
      ...deletion,
      status: deletion.status,
      state: knownVeeState(deletion.vee_state) ?? ('DELETION_PENDING' as const),
    },
    dismissDeletion: () => {
      selectedDeletion.current = null
      setDeletion(undefined)
    },
    deletions,
    openReceipt,
    moreReceipts,
    admission,
    retryIn,
    cancelAdmission: () => {
      setAdmission(undefined)
      setError('')
      setRetryUntil(0)
    },
    confirmSample,
    refresh,
    authenticate,
    logout,
    openSample,
    erase,
    toggle,
    more,
  }
}
export type Workspace = ReturnType<typeof useWorkspace>
