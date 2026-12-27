'use strict'

const byId = (id) => document.getElementById(id)
const result = byId('results')
const ask = byId('question')
const query = byId('query')
const menu = byId('samples')
const trialPane = byId('recorded')
const reasons = {
  GROUNDED: 'Đúng nguồn, kịp hạn',
  ABSTAIN: 'Gemini không chọn hướng dẫn',
  HTTP_503: 'Dịch vụ tạm gián đoạn',
  LATE: 'Quá hạn 3 giây',
  LOCAL_ONLY: 'Dừng trước khi gọi',
  NO_CONFIDENT_MATCH: 'Thiếu căn cứ để chọn'
}
const warnings = {
  INVALID_QUESTION: ['Cần thêm thông tin', 'Hãy mô tả một tình huống trong khoảng 3 đến 320 ký tự.'],
  PRIVATE_OR_LINK: ['Hãy bỏ thông tin riêng', 'Không đính kèm số điện thoại, mã, địa chỉ email hay đường dẫn. Hãy viết lại bằng lời chung.'],
  ABSTAIN: ['Chưa đủ căn cứ để chọn hướng dẫn', 'Hãy nói rõ một việc bạn đang được yêu cầu làm, đã làm hay chưa làm. Bạn cũng có thể chọn một tình huống trong thư viện.'],
  UNAVAILABLE: ['Hướng dẫn tạm ngừng', 'Không thể xác nhận hiệu lực của nguồn. Hãy tải lại trang để cập nhật thư viện.'],
  UNREACHABLE: ['Không kết nối được với Vee', 'Kiểm tra máy chủ tại máy rồi tải lại trang.']
}
let version = 0
let samples = []

function node(tag, text, className) {
  const el = document.createElement(tag)
  if (text !== undefined) el.textContent = text
  if (className) el.className = className
  return el
}

async function request(path, payload) {
  const options = payload === undefined ? {} : {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  }
  const response = await fetch(path, { ...options, cache: 'no-store', credentials: 'omit' })
  if (!response.ok) throw new Error('unavailable')
  return response.json()
}

function clearResult() {
  version += 1
  result.replaceChildren()
  result.removeAttribute('aria-busy')
  for (const item of document.querySelectorAll('[aria-current]')) item.removeAttribute('aria-current')
}

function warn(key) {
  const [heading, text] = warnings[key] || warnings.UNAVAILABLE
  const block = node('section', undefined, 'empty')
  block.append(node('strong', heading), node('p', text))
  result.replaceChildren(block)
}

function showGuide(card, status) {
  const section = node('article', undefined, 'answer')
  section.append(node('span', card.topic, 'tag'), node('h2', card.title))
  const ol = node('ol')
  for (const step of card.steps) ol.append(node('li', step))
  const sources = node('details')
  sources.open = true
  sources.append(node('summary', 'Nguồn đối chiếu (' + card.sources.length + ')'))
  for (const source of card.sources) {
    const a = node('a', source.publisher + ' · ' + source.title + '\u00a0↗')
    a.href = source.url
    a.rel = 'noopener noreferrer'
    a.target = '_blank'
    const kind = source.primary ? 'Nguồn gốc' : 'Đọc thêm'
    const notice = source.accessible ? '' : ' · Có thể khó mở từ mạng này'
    sources.append(a, node('small', kind + ' · ' + source.locator + notice))
  }
  const origin = status === 'RECORDED' ? 'Kết quả đã lưu' : 'Hướng dẫn tại máy'
  section.append(ol, sources, node('small', origin + ' · ' + card.release))
  result.append(section)
}

function showTrial(row) {
  const panel = node('div', undefined, 'trace')
  panel.append(node('strong', reasons[row.reason] || 'Không có câu trả lời'))
  if (row.called) {
    panel.append(node('p', 'Ba hướng dẫn theo thứ tự Gemini đã nhận'))
    const list = node('ol')
    for (const label of row.passages) list.append(node('li', label))
    const latency = (row.elapsed_ms / 1000).toLocaleString('vi-VN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    const units = row.paid_input == null || row.paid_output == null ?
      'Không có số token' : row.paid_input + ' token vào, ' + row.paid_output + ' token ra'
    panel.append(list, node('small', 'Bước chọn hướng dẫn mất ' + latency + ' giây · ' + units))
    if (row.total_ms != null) {
      const ms = value => value.toLocaleString('vi-VN', { maximumFractionDigits: 1 }) + ' ms'
      panel.append(node('p', 'Tổng thời gian ' + ms(row.total_ms) + ', gồm ' + ms(row.embedding_ms) + ' để nhúng câu hỏi.'))
      panel.append(node('p', 'Tra tại máy mất ' + ms(row.first_local_ms) + ' và tìm được “' + row.local_title + '”.'))
    }
    panel.append(node('p', row.reason === 'GROUNDED' ?
      'Gemini chọn mã trùng với kết quả truy hồi. Vee hiển thị hai bước đã soạn từ nguồn.' :
      'Vee không dùng kết quả từ mô hình. Bạn có thể tra cứu tại máy hoặc mở thư viện.'))
  } else {
    panel.append(node('p', 'Không gửi câu này sang bước chọn bằng LLM.'))
  }
  result.append(panel)
}

async function load(path, payload, focus = true) {
  clearResult()
  const seq = version
  result.setAttribute('aria-busy', 'true')
  try {
    const data = await request(path, payload)
    if (seq !== version) return
    if (data.trial) showTrial(data.trial)
    if (data.answer) showGuide(data.answer, data.status)
    if (!data.answer && !data.trial) warn(data.status)
  } catch {
    if (seq === version) warn('UNREACHABLE')
  }
  if (seq !== version) return
  result.removeAttribute('aria-busy')
  if (focus) {
    result.focus({ preventScroll: true })
    result.scrollIntoView({ block: 'nearest' })
    if (result.getBoundingClientRect().top < 0) result.scrollIntoView({ block: 'start' })
  }
}

function recorded(focus = false) {
  const sample = samples[menu.selectedIndex]
  if (!sample) return warn('UNAVAILABLE')
  byId('sampleText').textContent = sample.text
  load('/sample', { id: sample.id }, focus)
}

function setMode(useTrial) {
  clearResult()
  ask.hidden = useTrial
  trialPane.hidden = !useTrial
  byId('modeAsk').setAttribute('aria-pressed', String(!useTrial))
  byId('modeTrial').setAttribute('aria-pressed', String(useTrial))
  if (useTrial) recorded()
}

function buildTopics(cards) {
  const topics = new Map()
  for (const card of cards) {
    if (!topics.has(card.topic)) topics.set(card.topic, [])
    topics.get(card.topic).push(card)
  }
  const fragment = document.createDocumentFragment()
  for (const [title, entries] of topics) {
    const details = node('details')
    details.name = 'library'
    details.append(node('summary', title))
    const links = node('div', undefined, 'links')
    for (const card of entries) {
      const button = node('button', card.title)
      button.type = 'button'
      button.addEventListener('click', () => {
        setMode(false)
        query.value = ''
        load('/guide', { id: card.id })
        button.setAttribute('aria-current', 'true')
      })
      links.append(button)
    }
    details.append(links)
    fragment.append(details)
  }
  byId('topics').replaceChildren(fragment)
}

function dateLabel(iso) {
  return iso.split('-').reverse().join('/')
}

async function setup() {
  try {
    const info = await request('/catalog')
    if (info.status !== 'READY') {
      byId('version').textContent = 'Tạm ngừng cung cấp hướng dẫn'
      warn('UNAVAILABLE')
      return
    }
    byId('version').textContent = info.version + ' · Rà soát ' + dateLabel(info.checked) + ' · Kiểm lại trước ' + dateLabel(info.expires)
    byId('count').textContent = info.cards.length + ' hướng dẫn'
    buildTopics(info.cards)
    samples = info.samples
    menu.replaceChildren()
    samples.forEach((sample, index) => {
      const summary = { GROUNDED: 'Đúng hạn', LATE: 'Quá hạn', HTTP_503: 'Lỗi 503',
        LOCAL_ONLY: 'Dừng tại máy', NO_CONFIDENT_MATCH: 'Thiếu căn cứ', ABSTAIN: 'Không chọn' }
      const option = node('option', 'Ca ' + (index + 1) + ' · Kho ' + (sample.live ? '1.1' : '1.0') + ' · ' + summary[sample.reason])
      option.title = sample.text
      option.value = sample.id
      menu.append(option)
    })
    byId('modeTrial').disabled = !samples.length
  } catch {
    byId('version').textContent = 'Thư viện chưa tải được'
    warn('UNREACHABLE')
  }
}

ask.addEventListener('submit', (event) => {
  event.preventDefault()
  load('/ask', { text: query.value.trim() })
})
query.addEventListener('input', clearResult)
query.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && !event.isComposing && !event.shiftKey) {
    event.preventDefault()
    ask.requestSubmit()
  }
})
byId('clear').addEventListener('click', () => {
  query.value = ''
  clearResult()
  query.focus()
})
for (const chip of document.querySelectorAll('.chips button')) {
  chip.addEventListener('click', () => {
    query.value = chip.textContent
    ask.requestSubmit()
  })
}
byId('modeTrial').addEventListener('click', () => setMode(true))
byId('modeAsk').addEventListener('click', () => setMode(false))
menu.addEventListener('change', () => recorded())
window.addEventListener('pagehide', () => {
  query.value = ''
  clearResult()
})
window.addEventListener('pageshow', (event) => {
  if (event.persisted) location.reload()
})
setup()
