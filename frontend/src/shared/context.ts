import type { Answer, Phase } from '../features/verification/flow'
import type { Scenario } from '../features/scenarios/Scenarios'
export type View = 'Vì sao?' | 'Thay đổi'
export const defaults = { assistant: true, explain: true, remember: false, view: 'Vì sao?' as View }
export type Settings = typeof defaults
export type Card = {
  id: string
  title: string
  source: string
  body: string
  positive: string
  negative: string
  keywords: string[]
  status: 'Chờ riêng tư' | 'Bản nháp' | 'Đã duyệt' | 'Thiếu quyền' | 'Đã rút' | 'Từ chối'
  tested?: boolean
}
export type Source = { id: string; name: string; allowed: boolean; scans: number }
export type Advice = {
  version: number
  releases: string[][]
  cards: Card[]
  sources: Source[]
  model: string
  timeout: boolean
  log: string[]
  scheduled: boolean
  reviews: Record<string, string>
}
export const initialAdvice: Advice = {
  version: 1,
  releases: [['K01']],
  model: 'M4',
  timeout: false,
  scheduled: false,
  log: [],
  reviews: {},
  sources: [
    'Kho phim mẫu',
    'Phỏng vấn mẫu',
    'Ví dụ người thân',
    'Kho ngoài chưa cấp quyền',
    'Tình huống tự dựng',
  ].map((name, i) => ({ id: 'S0' + (i + 1), name, allowed: i !== 3, scans: 0 })),
  cards: [
    {
      id: 'K01',
      title: 'Phim AI có công bố',
      source: 'S01',
      body: 'Đối chiếu thông báo hư cấu của tác giả.',
      keywords: ['tạo bằng AI'],
      positive: 'Đây là phim tạo bằng AI',
      negative: 'Phim không tạo bằng AI',
      status: 'Đã duyệt',
    },
    {
      id: 'K02',
      title: 'Đối chiếu bản lồng tiếng',
      source: 'S02',
      body: 'Tìm bản ngôn ngữ gốc và đối chiếu cùng đoạn. Lồng tiếng có thể khiến âm đến sau hình.',
      keywords: ['lồng tiếng'],
      positive: 'Bản này được lồng tiếng',
      negative: 'Bản này không lồng tiếng',
      status: 'Bản nháp',
    },
    {
      id: 'K04',
      title: 'Kiểm tra bản đăng lại',
      source: 'S04',
      body: 'Tìm bản đăng sớm nhất để kiểm tra vùng mờ.',
      keywords: ['đăng lại'],
      positive: 'Đây là video đăng lại',
      negative: 'Không đăng lại',
      status: 'Thiếu quyền',
    },
    {
      id: 'K05',
      title: 'Phí khôi phục tài khoản',
      source: 'S05',
      body: 'Tự mở kênh hỗ trợ chính thức của nền tảng để kiểm tra yêu cầu trả trước.',
      keywords: ['đặt phí giữ lượt', 'đóng khoản bảo chứng'],
      positive: 'Tôi giúp bạn lấy lại tài khoản. Hãy đặt phí giữ lượt.',
      negative: 'Đừng đặt phí giữ lượt để lấy lại tài khoản.',
      status: 'Bản nháp',
    },
  ],
}
export const urgentCard: Card = {
  id: 'K03',
  title: 'Yêu cầu chuyển tiền gấp',
  source: 'S03',
  body: 'Nếu chưa liên lạc được, hãy nhờ một người quen khác kiểm tra giúp trước khi chuyển tiền.',
  keywords: ['chuyển tiền'],
  positive: 'Xin chuyển tiền giúp tôi',
  negative: 'Không chuyển tiền khi chưa rõ',
  status: 'Chờ riêng tư',
}
export type Feedback = { target: string; reason: string }
export type Trace = {
  at: string
  decision: string
  method: string
  calls: number
  card?: string
  questions: number
}
export type Permission = 'media' | 'chat' | 'training'
export type CheckRequest = {
  revision: number
  state: 'pending' | 'assigned' | 'closed' | 'cancelled'
  outcome?: string
  reason?: string
  at: string
}
export type Session = {
  grants?: Partial<Record<Permission, boolean>>
  events?: string[]
  checks?: CheckRequest[]
  owner: string
  sample?: boolean
  telemetry?: { ms: number; image: boolean; audio: boolean; retries: number; duplicates: number }
  id: string
  time: Date
  scenario: Scenario
  version: number
  model: string
  extra?: boolean
  includeCode?: boolean
  shareTopic?: boolean
  recommendation?: string
  stopped: boolean
  answers: Answer[]
  phase: Phase
  changes: string[]
  feedback: Feedback[]
  traces: Trace[]
}
export function start(scenario: Scenario, advice: Advice, owner: string): Session {
  return {
    owner,
    id: crypto.randomUUID(),
    time: new Date(),
    scenario,
    version: advice.version,
    model: advice.model,
    stopped: false,
    answers: [],
    phase: 'ask',
    changes: [],
    feedback: [],
    traces: [],
  }
}
export function matches(c: Card, text: string) {
  const t = text.toLowerCase()
  if (/cảnh báo|đừng|tránh/.test(t)) return false
  return (
    c.keywords.some((k) => {
      const pos = t.indexOf(k.toLowerCase())
      return pos >= 0 && !/không|chưa/.test(t.slice(0, pos))
    }) &&
    (c.id !== 'K05' || /khôi phục|lấy lại tài khoản/.test(t))
  )
}
export function activeCard(a: Advice, item: Session, id: string) {
  return a.cards.find(
    (c) => c.id === id && c.status === 'Đã duyệt' && a.releases[item.version - 1]?.includes(id),
  )
}
export function suggestion(a: Advice, item: Session) {
  const yes = (key: string) => item.answers.some((x) => x.key === key && x.value === 'Có')
  const s = item.scenario
  const id = (
    {
      '01': yes('pressure') ? 'K03' : '',
      '02': 'K01',
      '10': yes('dubbed') ? 'K02' : '',
      '14': 'K05',
    } as Record<string, string>
  )[s.id]
  const c = activeCard(a, item, id)
  if (c && matches(c, s.title + ' ' + s.quote)) return c
  return a.cards.find(
    (k) => Number(k.id.slice(1)) > 5 && activeCard(a, item, k.id) && matches(k, s.quote),
  )
}
export function feeEvidence(a: Advice, item: Session) {
  const c = activeCard(a, item, 'K05')
  return (
    !!c && item.scenario.id === '14' && matches(c, item.scenario.title + ' ' + item.scenario.quote)
  )
}
export function finalize(item: Session, a: Advice, explain: boolean, decision: string) {
  const card = suggestion(a, item)
  const calls =
    !card && explain && item.scenario.score !== null && !item.traces.some((t) => t.calls) ? 1 : 0
  const method = card ? 'MATCH' : calls ? (a.timeout ? 'TIMEOUT → RULE' : 'EXPLAIN') : 'RULE'
  return [
    ...item.traces,
    {
      at: new Date().toLocaleTimeString('vi-VN'),
      decision,
      method,
      calls,
      card: card?.id,
      questions: item.answers.length,
    },
  ]
}

export function scanSource(a: Advice, id = 'S03'): Advice {
  const source = a.sources.find((x) => x.id === id)
  if (!source?.allowed) return a
  if (id !== 'S03')
    return {
      ...a,
      sources: a.sources.map((s) => (s.id === id ? { ...s, scans: s.scans + 1 } : s)),
      log: [
        new Date().toLocaleTimeString('vi-VN') + ' · Quét ' + id + ' · Không có nội dung mẫu mới',
        ...a.log,
      ],
    }
  const duplicate = a.cards.some((c) => c.id === 'K03')
  return {
    ...a,
    cards: duplicate ? a.cards : [urgentCard, ...a.cards],
    sources: a.sources.map((s) => (s.id === 'S03' ? { ...s, scans: s.scans + 1 } : s)),
    log: [
      new Date().toLocaleTimeString('vi-VN') +
        ' · Quét S03 · ' +
        (duplicate ? 'Bản trùng' : 'Tạo K03'),
      ...a.log,
    ],
  }
}
