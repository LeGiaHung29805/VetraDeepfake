import { scenarios } from '../scenarios/Scenarios'
import { assess } from '../verification/flow'
import { finalize, initialAdvice, start, type Session } from '../../shared/context'

export type Person = { id: string; name: string; handle: string; created: Date; demo: boolean }
export type Account = Person & { salt?: string; verifier?: string }
export const demoUsers: Account[] = [
  'Minh Anh',
  'Quang Huy',
  'Hà Linh',
  'Hoàng Nam',
  'Bảo Ngọc',
].map((name, i) => ({
  id: 'U00' + (i + 1),
  name,
  handle: ['minhanh', 'quanghuy', 'halinh', 'hoangnam', 'baongoc'][i],
  created: new Date(Date.now() - (i + 2) * 86400000),
  demo: true,
}))
export const guest: Person = {
  id: 'guest',
  name: 'Khách',
  handle: 'guest',
  created: new Date(),
  demo: true,
}
export async function derive(pass: string, salt: string) {
  const enc = new TextEncoder()
  const key = await crypto.subtle.importKey('raw', enc.encode(pass), 'PBKDF2', false, [
    'deriveBits',
  ])
  const bytes = await crypto.subtle.deriveBits(
    { name: 'PBKDF2', salt: enc.encode(salt), iterations: 600000, hash: 'SHA-256' },
    key,
    256,
  )
  return btoa(String.fromCharCode(...new Uint8Array(bytes)))
}
export function sampleCases(): Session[] {
  return Array.from({ length: 18 }, (_, i) => {
    const item = start(scenarios[i % scenarios.length], initialAdvice, demoUsers[i % 5].id)
    item.time = new Date(
      Date.now() -
        [2, 7, 12, 17, 26, 39, 46, 55, 74, 90, 104, 173, 202, 286, 390, 680, 960, 1460][i] * 60000,
    )
    item.sample = true
    // Synthetic service events for the seeded records only.
    item.telemetry = {
      ms: [
        840, 1150, 3210, 480, 1530, 960, 780, 1040, 800, 510, 1140, 870, 910, 1060, 1200, 650, 920,
        1140,
      ][i],
      image: item.scenario.score !== null,
      audio: item.scenario.score !== null,
      retries: i === 2 ? 1 : 0,
      duplicates: i === 5 ? 1 : 0,
    }
    if (item.scenario.id === '01')
      item.answers = [{ key: 'pressure', value: i === 6 ? 'Không' : 'Có' }]
    if (item.scenario.id === '02') item.answers = [{ key: 'source', value: 'Có' }]
    if (item.scenario.id === '10')
      item.answers = [
        { key: 'dubbed', value: 'Có' },
        { key: 'source', value: 'Chưa rõ' },
      ]
    if (item.scenario.id === '14') item.answers = [{ key: 'fee', value: 'Có' }]
    if (i !== 6 && i !== 10) {
      item.phase = 'done'
      item.recommendation = assess(item).tip
      item.extra = true
      item.traces = finalize(item, { ...initialAdvice, timeout: i === 2 }, true, assess(item).level)
      item.traces[0].at = item.time.toLocaleTimeString('vi-VN')
    }
    return item
  })
}
