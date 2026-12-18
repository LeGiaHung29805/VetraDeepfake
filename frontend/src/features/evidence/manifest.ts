import fixtures from '../../../../backend/app/analysis/fixtures.json'
import { call, W, type User } from '../history/server'

export type Span = { source: string; start_ms: number; end_ms: number }
export type Evidence = Span & {
  id: string
  label: string
  illustrative: boolean
  extractor_version: string
  seekable: boolean
}
export type Manifest = {
  assessment_id: string
  source_sha256: string
  version: string
  duration_ms: number
  synthetic: boolean
  expires_at: string
  channels: { video: string; audio: string; sync: string }
  missing_reasons: Record<string, string>
  evidence: Evidence[]
}

export function fixture(id: string) {
  return Object.values(fixtures.clips).find((clip) => clip.file.slice(0, 2) === id)
}
export function mediaPath(id: string) {
  return '/samples/' + fixture(id)!.file
}
export const clock = (ms: number) => '00:' + String(ms / 1000).padStart(2, '0')
export function interval(span: Span) {
  return clock(span.start_ms) + ' – ' + clock(span.end_ms)
}

export async function readManifest(user: User, rid: string) {
  const m = await call<Manifest>(W + '/assessments/' + rid + '/evidence', 'GET', undefined, user)
  const clip = fixtures.clips[m.source_sha256 as keyof typeof fixtures.clips]
  if (
    !clip ||
    !m.synthetic ||
    m.assessment_id !== rid ||
    m.version !== fixtures.version ||
    !(Date.parse(m.expires_at) > Date.now()) ||
    m.duration_ms !== clip.duration_ms ||
    m.channels.video !== clip.channels.video ||
    m.channels.audio !== clip.channels.audio ||
    m.channels.sync !== clip.channels.sync
  )
    throw new Error('MANIFEST_MISMATCH')
  const span = clip.segment
  if (
    m.evidence.length > 1 ||
    m.evidence.some(
      (s) =>
        !span ||
        !s.id ||
        !s.illustrative ||
        !s.seekable ||
        s.extractor_version !== m.version ||
        s.start_ms !== span.start_ms ||
        s.end_ms !== span.end_ms ||
        s.source !== span.source ||
        s.end_ms > m.duration_ms,
    )
  )
    throw new Error('INVALID_SEGMENT')
  return { ...m, sample: clip.file.slice(0, 2) }
}
export type OwnerManifest = Awaited<ReturnType<typeof readManifest>>
