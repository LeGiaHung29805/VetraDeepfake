import { useState, useEffect } from 'react'
import {
  AlertTriangle,
  CircleHelp,
  Hand,
  LoaderCircle,
  Sparkles,
  ShieldQuestionMark,
  Info,
} from 'lucide-react'
import { veeStates, type VeeState } from './veeStates'
import './vee.css'

const symbols = {
  info: Sparkles,
  neutral: Info,
  caution: CircleHelp,
  progress: LoaderCircle,
  warning: Hand,
  error: AlertTriangle,
}

// Looking at a tab changes the illustration only. It does not start inference.
const illustrations = {
  visual: veeStates.ANALYZING_VIDEO,
  audio: veeStates.ANALYZING_AUDIO,
  content: veeStates.EXPLAIN_EVIDENCE,
  sync: veeStates.ANALYZING_SYNC,
}
export type EvidenceFocus = keyof typeof illustrations
export function useEvidenceFocus(state: VeeState) {
  const [focus, setFocus] = useState<EvidenceFocus>()
  useEffect(() => {
    setFocus(undefined)
  }, [state])
  useEffect(() => {
    if (!focus) return
    const timer = window.setTimeout(() => setFocus(undefined), 2600)
    return () => window.clearTimeout(timer)
  }, [focus])
  return { focus, setFocus }
}

export function Vee({ state, focus }: { state: VeeState; focus?: EvidenceFocus }) {
  const current = veeStates[state] ?? veeStates.INCONCLUSIVE
  const { severity } = current
  const { pose, animation } =
    focus && (state === 'ASK_CONTEXT' || state === 'EXPLAIN_EVIDENCE')
      ? illustrations[focus]
      : current
  const [failed, setFailed] = useState<string>()
  const Badge = symbols[severity]
  return (
    <div
      className={'vee ' + severity}
      data-state={state}
      data-motion={animation}
      aria-hidden="true"
    >
      <div className="portrait">
        {failed === pose ? (
          <ShieldQuestionMark className="vee-fallback" />
        ) : (
          <img
            key={pose}
            className={'vee-art pose-' + pose}
            src={'/vee/vee_' + pose + '.webp'}
            width="512"
            height="512"
            alt=""
            draggable={false}
            onError={() => setFailed(pose)}
          />
        )}
        <span className="vee-light" />
      </div>
      <span className="shield">
        <Badge />
      </span>
    </div>
  )
}
