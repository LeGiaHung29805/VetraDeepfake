import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import { EventEmitter, once } from 'node:events'
import fs from 'node:fs'
import path from 'node:path'

const [origin, revocation, mode] = process.argv.slice(2)
const authorized = mode === 'authorized'
const cardLabel = (id) => `${id} · Bản 1${authorized ? '' : ' · TEST_R8'}`
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
const shots = path.resolve('../artifacts/frontend-007')
fs.mkdirSync(shots, { recursive: true })
try {
  const context = await browser.newContext({
    ignoreHTTPSErrors: true,
    reducedMotion: 'reduce',
    viewport: { width: 360, height: 780 },
  })
  const page = await context.newPage()
  const stepTimeout = 18000
  page.setDefaultTimeout(stepTimeout)
  const errors = []
  page.on('pageerror', (error) => errors.push(error.message))
  const button = (name, tab = page) => tab.getByRole('button', { name, exact: true })
  const keyButton = async (name, tab = page) => {
    const control = button(name, tab)
    await tab.waitForFunction(
      (text) =>
        [...document.querySelectorAll('button')].some(
          (node) =>
            node.textContent.trim() === text && !node.disabled && node.getClientRects().length > 0,
        ),
      name,
    )
    await control.press('Enter')
  }
  const panel = 'Hướng dẫn xác minh'
  const advice = (tab = page) => tab.getByRole('region', { name: panel })
  const technical = page.getByRole('region', { name: 'Kết quả kỹ thuật' })
  const fit = async () => {
    assert.equal(
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      true,
    )
  }
  const keyFocus = async (text) => {
    assert.equal(await page.evaluate(() => document.activeElement.textContent), text)
  }
  const writes = []
  page.on('request', (request) => {
    if (request.method() === 'POST' && /\/(vee\/v2\/sessions|verify\/start)/.test(request.url()))
      writes.push(request)
  })
  const retryKeyboard = async (name, afterCommit) => {
    await page.route(
      '**/vee/v2/sessions/*/commands',
      async (route) => {
        if (afterCommit) assert.equal((await route.fetch()).status(), 200)
        await route.abort('internetdisconnected')
      },
      { times: 1 },
    )
    const previous = writes.length
    await keyButton(name)
    const retry = button('Thử lại thao tác')
    await retry.waitFor()
    // React moves focus in an effect after the retry control is mounted.
    await page.waitForFunction(
      () => document.activeElement?.getAttribute('aria-describedby') === 'vee-v2-error',
    )
    assert.equal(await retry.evaluate((node) => node === document.activeElement), true)
    assert.equal(await retry.getAttribute('aria-describedby'), 'vee-v2-error')
    assert.equal(writes.length, previous + 1)
    const target = writes[previous].url()
    const [reply] = await Promise.all([
      page.waitForResponse((r) => r.request().method() === 'POST' && r.url() === target),
      page.keyboard.press('Enter'),
    ])
    assert.equal(reply.status(), 200)
    assert.equal(writes.length, previous + 2)
    const [sent, repeated] = writes.slice(previous)
    assert.ok(reply.request() === repeated)
    assert.equal(sent.headers()['idempotency-key'], repeated.headers()['idempotency-key'])
    assert.deepEqual(sent.postDataJSON(), repeated.postDataJSON())
  }
  await page.goto(origin + '/#dang-ky')
  await page.getByLabel('Tên hiển thị').fill('Frontend 007')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill('frontend-007')
  await page.getByLabel('Mật khẩu', { exact: true }).fill('test-password-only')
  await page.getByLabel('Nhập lại mật khẩu').fill('test-password-only')
  await button('Đăng ký').click()
  await page.locator('#case-01').click()
  await button('Đã xem hạn lưu, gửi mẫu').click()
  await technical.getByText('79%', { exact: true }).waitFor()
  await button('Bắt đầu cùng Vee').waitFor()
  const jobUrl = page.url()
  const rid = jobUrl.split('/').at(-1)
  const sessionPath = '/web/api/v1/deepfake/vee/v2/sessions/' + rid
  assert.equal(writes.length, 0)
  await fit()
  await page.getByLabel('Chủ đề cần xác minh').focus()
  await page.keyboard.press('End')
  await page.keyboard.press('Tab')
  await keyFocus('Bắt đầu cùng Vee')
  await page.keyboard.press('Enter')
  const question = page.getByRole('group', { name: 'Họ có yêu cầu bạn chia sẻ màn hình không?' })
  await question.waitFor()
  await keyFocus(panel)
  assert.match(await question.ariaSnapshot(), /radio "Có"/)
  await fit()
  await page.screenshot({ path: path.join(shots, '360px-question.png'), fullPage: true })

  // Disconnect before the write, then return to the tab without losing the pending choice.
  const commandPattern = '**' + sessionPath + '/commands'
  await page.route(commandPattern, (route) => route.abort('internetdisconnected'), { times: 1 })
  await question.getByRole('radio', { name: 'Có', exact: true }).focus()
  await page.keyboard.press('Space')
  await button('Gửi câu trả lời').focus()
  await page.keyboard.press('Enter')
  await button('Thử lại thao tác').waitFor()
  const recheck = page.waitForResponse(
    (response) => response.request().method() === 'GET' && response.url().endsWith(sessionPath),
  )
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  assert.equal((await recheck).status(), 200)
  await page.getByText('Vee chưa xác nhận thao tác trước đó.', { exact: false }).waitFor()
  await button('Thử lại thao tác').waitFor()
  await technical.getByText('79%', { exact: true }).waitFor()

  // Let the retry commit once, then drop only the browser response.
  await page.route(
    commandPattern,
    async (route) => {
      const response = await route.fetch()
      assert.equal(response.status(), 200)
      await route.abort('failed')
    },
    { times: 1 },
  )
  await button('Thử lại thao tác').click()
  await page.getByText('Chưa nhận được phản hồi từ Vee.', { exact: true }).waitFor()
  await button('Thử lại thao tác').click()
  await advice().getByText('Cần xác minh', { exact: true }).waitFor()
  const commands = writes.filter((r) => r.url().endsWith('/commands'))
  assert.equal(commands.length, 3)
  for (const request of commands.slice(1)) {
    assert.equal(request.headers()['idempotency-key'], commands[0].headers()['idempotency-key'])
    assert.deepEqual(request.postDataJSON(), commands[0].postDataJSON())
  }

  await page.reload()
  await advice().getByText('Q15 · Đã ghi lựa chọn', { exact: true }).waitFor()
  assert.equal(await advice().getByText('Q15 · Đã ghi lựa chọn', { exact: true }).count(), 1)
  await technical.getByText('79%', { exact: true }).waitFor()
  const sampleKnowledge = page.getByRole('region', { name: 'Tri thức mô phỏng' })
  if (revocation && !authorized) {
    await sampleKnowledge.getByText(cardLabel('K35'), { exact: true }).waitFor()
    const links = sampleKnowledge.getByRole('list', { name: 'Nguồn để đối chiếu' })
    assert.equal(await links.getByRole('link').count(), 3)
    assert.equal(
      await links.getByRole('link', { name: /Financial Conduct Authority/ }).getAttribute('href'),
      'https://www.fca.org.uk/consumers/screen-sharing-scams',
    )
    await sampleKnowledge.screenshot({ path: path.join(shots, 'local-q15-k35.png') })
  }
  if (revocation) {
    await advice().getByText('Tự bổ sung ngữ cảnh', { exact: true }).click()
    await button('Cập nhật tiến độ chia sẻ màn hình').click()
    const progress = page.getByRole('group', {
      name: 'Bạn đã chia sẻ màn hình theo yêu cầu này chưa?',
    })
    await progress.getByRole('radio', { name: 'Đã thực hiện xong', exact: true }).check()
    assert.equal(await progress.getByText('Đã thực hiện một phần', { exact: true }).count(), 0)
    await keyButton('Gửi câu trả lời')
    await advice().getByText(cardLabel('K39'), { exact: true }).waitFor()
    if (!authorized) {
      const links = sampleKnowledge.getByRole('list', { name: 'Nguồn để đối chiếu' })
      assert.equal(await links.getByRole('link').count(), 3)
      assert.equal(
        await links.getByRole('link', { name: /What To Do if You Were Scammed/ }).getAttribute('href'),
        'https://consumer.ftc.gov/articles/what-do-if-you-were-scammed',
      )
      await sampleKnowledge.screenshot({ path: path.join(shots, 'local-q11-k39.png') })
    }
    await advice().getByText('Đã hỏi 1/3 câu', { exact: true }).waitFor()
    const edit = button('Sửa câu trả lời Q11')
    await edit.focus()
    let resumeRead
    const slowRead = new Promise((resolve) => { resumeRead = resolve })
    // A request event alone does not establish that the route actually held this GET.
    const barrier = new EventEmitter()
    const heldRead = once(barrier, 'held', { signal: AbortSignal.timeout(stepTimeout) })
    await page.route('**' + sessionPath, async (route) => {
      barrier.emit('held', route.request())
      await slowRead
      await route.abort().catch(() => {})
    }, { times: 1 })
    try {
      const [read] = await heldRead
      assert.equal(read.method(), 'GET')
      assert.ok(read.url().endsWith(sessionPath))
      assert.equal(await edit.isEnabled(), true)
      await keyFocus('Sửa câu trả lời Q11')
      await page.keyboard.press('Enter')
      await progress.waitFor()
      assert.equal(await progress.evaluate((node) => node === document.activeElement), true)
      await keyButton('Hủy sửa')
      await keyFocus('Sửa câu trả lời Q11')
      await page.keyboard.press('Enter')
      await progress.getByRole('radio', { name: 'Tôi chưa bắt đầu chuẩn bị', exact: true }).check()
      // The write must proceed even while the background read is still blocked.
      await retryKeyboard('Lưu câu trả lời đã sửa', true)
    } finally {
      resumeRead()
    }
    await advice().getByText(cardLabel('K35'), { exact: true }).waitFor()
    await technical.getByText('79%', { exact: true }).waitFor()
  }
  const second = await context.newPage()
  second.on('pageerror', (error) => errors.push(error.message))
  await second.goto(jobUrl)
  await button('Chốt hướng dẫn', second).waitFor()
  // Keep the stale version visible in the first page while the other page finalizes.
  await keyButton('Chốt hướng dẫn', second)
  await advice(second).getByText('Đã chốt hướng dẫn.', { exact: true }).waitFor()
  const stale = button('Chốt hướng dẫn')
  const finalized = advice().getByText('Đã chốt hướng dẫn.', { exact: true })
  await stale.or(finalized).first().waitFor()
  if (await stale.isVisible())
    await stale.click().catch(async (error) => {
      if (!(await finalized.isVisible())) throw error
    })
  await finalized.waitFor()
  if (revocation) {
    const knowledge = page.getByRole('region', {
      name: authorized ? 'Tri thức đã duyệt' : 'Tri thức mô phỏng',
    })
    await knowledge.getByText(cardLabel('K35'), { exact: true }).waitFor()
    if (authorized) {
      const citations = knowledge.getByRole('list', { name: 'Nguồn tham khảo' })
      assert.equal(await citations.getByRole('listitem').count(), 3)
      assert.equal(await knowledge.getByText('TEST-ONLY', { exact: false }).count(), 0)
    }
    await knowledge.getByText('Hãy hoãn chia sẻ màn hình', { exact: false }).waitFor()
    await page.screenshot({ path: path.join(shots, 'desktop-knowledge-k35.png'), fullPage: true })
    fs.writeFileSync(revocation, '')
    await knowledge.waitFor({ state: 'hidden' })
    if (!authorized) {
      assert.equal(await advice().getByRole('list', { name: 'Nguồn để đối chiếu' }).count(), 0)
      await advice().screenshot({ path: path.join(shots, 'local-after-revocation.png') })
    }
    await finalized.waitFor()
    await technical.getByText('79%', { exact: true }).waitFor()
  }
  await button('Mở lại để chỉnh sửa').click()
  await advice().getByText('Đã dừng hỏi thêm.', { exact: true }).waitFor()
  await advice().getByText('Tự bổ sung ngữ cảnh', { exact: true }).click()
  await button('Kiểm tra nguồn video').click()
  await page.getByRole('radio', { name: 'Chỉ còn file video', exact: true }).check()
  await keyButton('Gửi câu trả lời')
  await advice().getByText('Q07 · Đã ghi lựa chọn', { exact: true }).waitFor()
  await retryKeyboard('Rút câu trả lời Q15', false)
  await advice().getByText('Q07 · Đã ghi lựa chọn', { exact: true }).waitFor()
  await advice().getByText('Chưa đủ dữ kiện', { exact: true }).waitFor()
  await technical.getByText('79%', { exact: true }).waitFor()
  assert.equal(await question.count(), 0)
  await page.setViewportSize({ width: 1440, height: 900 })
  await fit()
  await page.screenshot({ path: path.join(shots, 'desktop-reopened.png'), fullPage: true })

  // D09 UI projection. These intercepted responses test only the UI, and do
  // not create a second attempt or contribute to the OR-A23 backend count.
  const sessionResponse = await context.request.get(origin + sessionPath)
  assert.equal(sessionResponse.status(), 200)
  const view = await sessionResponse.json()
  const pending = {
    ...view,
    state: 'ACTIVE',
    question: null,
    answers: [],
    decision: { ...view.decision, action: 'VERIFY', text: 'Hãy kiểm tra qua kênh quen thuộc.' },
    knowledge: null,
    knowledge_deferred: false,
    explanation: { status: 'PENDING' },
  }
  const committed = { ...pending, state: 'FINALIZED', version: pending.version + 1 }
  const longSentence = 'Trong video, người nói tự nhận là bên hỗ trợ.'.padEnd(199, 'â') + '.'
  const ready = {
    ...committed,
    explanation: { status: 'READY', sentences: [longSentence, 'Bạn cho biết họ đề nghị chia sẻ màn hình.'] },
  }
  const withdrawn = { ...committed, explanation: { status: 'FALLBACK', reason: 'SOURCE_REVOKED' } }
  const explanation = page.getByRole('region', { name: 'Vì sao Vee đề nghị xác minh?' })
  const waitText = advice().getByText('Đang chuẩn bị giải thích thêm.', { exact: true })
  const refresh = button('Cập nhật lời giải thích')
  const withdrawPattern = '**' + sessionPath + '/explanation/withdraw'
  let simulated = pending
  let offline = false
  await page.route('**' + sessionPath, (route) =>
    offline ? route.abort('internetdisconnected') : route.fulfill({ json: simulated }),
  )
  await page.route(commandPattern, (route) => {
    assert.equal(route.request().postDataJSON().op, 'finalize')
    assert.equal(route.request().postDataJSON().explain, undefined)
    simulated = committed
    return route.fulfill({ json: committed })
  })
  await page.route(withdrawPattern, (route) => {
    simulated = withdrawn
    return route.fulfill({ json: withdrawn })
  })
  await page.reload()
  await waitText.waitFor()
  assert.equal(await page.getByLabel('Giải thích thêm khi chốt').count(), 0)
  await keyButton('Chốt hướng dẫn')
  await finalized.waitFor()
  // A slow / disconnected optional read leaves the V2 action and the
  // technical result available. A manual refresh is a GET, never a resend.
  offline = true
  await refresh.waitFor()
  await advice().getByText(pending.decision.text, { exact: true }).waitFor()
  await technical.getByText('79%', { exact: true }).waitFor()
  const beforeRefresh = writes.length
  offline = false
  simulated = ready
  await keyButton('Cập nhật lời giải thích')
  await explanation.getByText(longSentence, { exact: true }).waitFor()
  assert.equal(writes.length, beforeRefresh)
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    await fit()
    assert.ok(await explanation.evaluate((node) => node.scrollWidth <= node.clientWidth))
  }
  // An older command version and then a same-version PENDING must not
  // overwrite READY. Keep focus while a background read is in flight.
  await button('Rút căn cứ giải thích').focus()
  for (const stale of [pending, committed]) {
    simulated = stale
    await page.waitForResponse(
      (response) => response.request().method() === 'GET' && response.url().endsWith(sessionPath),
    )
    await keyFocus('Rút căn cứ giải thích')
    await explanation.waitFor()
  }
  await keyButton('Rút căn cứ giải thích')
  await advice().getByText('Căn cứ giải thích đã được thu hồi.', { exact: false }).waitFor()
  assert.equal(await explanation.count(), 0)
  // Returning to the tab hides private data first. Even a forged stale
  // same-version success may not restore the withdrawn text.
  simulated = ready
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  await finalized.waitFor()
  assert.equal(await explanation.count(), 0)
  // A scheduled read may complete before chốt. It must not steal focus,
  // post a second command, or announce the decision as a new warning.
  simulated = pending
  await page.reload()
  await waitText.waitFor()
  const beforePoll = writes.length
  await button('Chốt hướng dẫn').focus()
  simulated = { ...pending, explanation: ready.explanation }
  await explanation.waitFor()
  await keyFocus('Chốt hướng dẫn')
  assert.equal(writes.length, beforePoll)
  assert.equal(await advice().getByRole('status').filter({ hasText: 'Giải thích mô phỏng' }).count(), 1)
  // The owner may withdraw even before the first accepted result.
  simulated = pending
  await page.reload()
  await waitText.waitFor()
  await keyButton('Rút căn cứ giải thích')
  await advice().getByText('Căn cứ giải thích đã được thu hồi.', { exact: false }).waitFor()
  assert.equal(await explanation.count(), 0)
  await page.unroute(withdrawPattern)
  await page.unroute(commandPattern)
  await page.unroute('**' + sessionPath)

  // Read-only technical area survives a Vee error and the rollout being disabled.
  await page.route('**' + sessionPath, (route) =>
    route.fulfill({
      status: 503,
      json: { code: 'STORAGE', message_vi: 'Phiên Vee đang tạm gián đoạn.' },
    }),
  )
  await page.reload()
  await page.getByText('Phiên Vee đang tạm gián đoạn.', { exact: true }).waitFor()
  await technical.getByText('79%', { exact: true }).waitFor()
  await page.unroute('**' + sessionPath)
  const jobPattern = '**/jobs/' + rid
  const jobFixture = await page.evaluate(async (id) => {
    const response = await fetch('/web/api/v1/deepfake/jobs/' + id, { cache: 'no-store' })
    if (!response.ok) throw Error('Could not read technical fixture')
    return response.json()
  }, rid)
  await page.route(jobPattern, (route) =>
    route.fulfill({ json: { ...jobFixture, vee_protocol: 'V2_DISABLED' } }),
  )
  await page.reload()
  await page.getByText('Phiên Vee v2 đang tạm tắt.', { exact: false }).waitFor()
  await technical.getByText('79%', { exact: true }).waitFor()
  assert.equal(await button('Bắt đầu cùng Vee').count(), 0)
  await page.unroute(jobPattern)

  // Backend fixture tests validate P1 persistence. Exercise each UI projection
  // deterministically using the same case and controlled technical responses.
  for (const [state, override, text] of [
    ['RUNNING', undefined, 'Đang chờ kết quả phân tích video.'],
    [
      'COMPLETED',
      { mode: 'B2', status: 'DEGRADED', p1: null, model_version: 'demo-1' },
      'Chỉ có kết quả từ kênh âm thanh.',
    ],
    [
      'COMPLETED',
      { mode: 'NONE', status: 'ABSTAIN', p1: null, model_version: 'demo-1' },
      'Hệ thống dừng chấm điểm do thiếu tín hiệu phù hợp.',
    ],
  ]) {
    await page.route(jobPattern, (route) =>
      route.fulfill({ json: { ...jobFixture, state, technical: override } }),
    )
    await page.reload()
    await technical.getByText(text, { exact: true }).waitFor()
    assert.equal(await technical.getByText('79%', { exact: true }).count(), 0)
    await page.unroute(jobPattern)
  }

  await page.route('**' + sessionPath, (route) =>
    route.fulfill({ status: 404, json: { code: 'NOT_FOUND' } }),
  )
  await page.reload()
  await page.getByRole('heading', { name: 'Hồ sơ không còn khả dụng' }).waitFor()
  assert.equal(await technical.count(), 0)
  assert.equal(await advice().count(), 0)
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  assert.equal(await technical.count(), 0)
  await page.unroute('**' + sessionPath)

  // On the canonical urgent fixture, PAUSE is above the results and no question opens.
  await page.goto(origin + '/#mau')
  await page.locator('#case-03').click()
  await button('Đã xem hạn lưu, gửi mẫu').click()
  const warning = page.locator('.vee-v2-pause')
  await warning.waitFor()
  const urgentId = page.url().split('/').at(-1)
  const urgentPath = '/web/api/v1/deepfake/vee/v2/sessions/' + urgentId
  const extraPattern = '**' + urgentPath + '?include_pause_knowledge=true'
  // Hold the optional call. Check the actual Vee decision, not the interim
  // banner based on job events. Losing the optional response keeps PAUSE.
  let release
  const held = new Promise((resolve) => { release = resolve })
  await page.route(extraPattern, async (route) => {
    await held
    await route.fulfill({ status: 503, json: { code: 'STORAGE' } })
  })
  const extra = page.waitForRequest(extraPattern)
  const started = page.waitForResponse(
    (response) => response.request().method() === 'POST' && response.url().endsWith(urgentPath),
  )
  await button('Bắt đầu cùng Vee').click()
  const urgent = await (await started).json()
  assert.equal(urgent.decision.action, 'PAUSE')
  assert.equal(urgent.knowledge_deferred, true)
  assert.equal(urgent.explanation, null)
  const firstRead = await extra
  await advice().getByText('Đã hỏi 0/3 câu', { exact: true }).waitFor()
  assert.equal(await warning.locator('p').textContent(), urgent.decision.text)
  assert.equal(await button('Gửi câu trả lời').count(), 0)
  release()
  await firstRead.response()
  await page.unroute(extraPattern)
  await warning.waitFor()
  assert.equal(await warning.locator('p').textContent(), urgent.decision.text)

  // PAUSE was checked above, before waiting for the optional technical result.
  // The COMPLETED projection below needs a finished fixture, even on a slow worker.
  await technical.getByText(/Phiên bản mô hình ·/).waitFor()
  const urgentJob = await page.evaluate(async (id) =>
    (await fetch('/web/api/v1/deepfake/jobs/' + id)).json(), urgentId)
  assert.equal(urgentJob.state, 'COMPLETED')
  assert.ok(urgentJob.technical)
  for (const pending of [true, false]) {
    const job = '**/jobs/' + urgentId
    await page.route(job, (route) => route.fulfill({ json: {
      ...urgentJob, events: [], state: pending ? 'RUNNING' : 'COMPLETED',
      technical: pending ? null : urgentJob.technical,
    } }))
    let resume
    const gate = new Promise((resolve) => { resume = resolve })
    await page.route(extraPattern, async (route) => {
      await gate
      await route.continue()
    })
    const reading = page.waitForRequest(extraPattern)
    await page.reload()
    const request = await reading
    await warning.waitFor()
    await advice().getByText('Đã hỏi 0/3 câu', { exact: true }).waitFor()
    assert.equal(await warning.locator('p').textContent(), urgent.decision.text)
    if (pending) await technical.getByText('Đang chờ kết quả phân tích video.').waitFor()
    else await technical.getByText(/Phiên bản mô hình ·/).waitFor()
    const before = await technical.innerText()
    resume()
    const result = await (await request.response()).json()
    assert.equal(result.knowledge_deferred, false)
    assert.deepEqual(result.decision, urgent.decision)
    assert.equal(await technical.innerText(), before)
    await page.unroute(extraPattern)
    await page.unroute(job)
  }

  await page.setViewportSize({ width: 360, height: 780 })
  await page.goto(origin + '/#mau')
  await page.locator('#case-02').click()
  await button('Đã xem hạn lưu, gửi mẫu').click()
  await page.getByLabel('Chủ đề cần xác minh').selectOption('INSTALL')
  await keyButton('Bắt đầu cùng Vee')
  await retryKeyboard('Bỏ qua', false)
  await button('Gửi câu trả lời').waitFor({ state: 'hidden' })
  await advice().getByText('Đã hỏi 1/3 câu', { exact: true }).waitFor()
  await retryKeyboard('Dừng hỏi', true)
  await advice().getByText('Đã dừng hỏi thêm.', { exact: true }).waitFor()
  await retryKeyboard('Chốt hướng dẫn', true)
  await advice().getByText('Đã chốt hướng dẫn.', { exact: true }).waitFor()
  await fit()
  await page.goto(jobUrl)

  await page.reload()
  await advice().getByText('Đã dừng hỏi thêm.', { exact: true }).waitFor()
  // Account navigation starts a refresh. A user can click logout while this
  // read is pending. Keep the authorized branch blocked until logout completes.
  const accountReads = new EventEmitter()
  const readPattern = '**/web/api/v1/deepfake/deletions?limit=20'
  let releaseAccount
  const resumeAccount = new Promise((resolve) => {
    releaseAccount = resolve
  })
  if (authorized) {
    await second.route(readPattern, async (route) => {
      accountReads.emit('pending', route.request())
      await resumeAccount
      await route.abort('aborted')
    })
  }
  const logoutRequests = []
  const logoutPath = origin + '/api/v1/deepfake/auth/logout'
  second.on('request', (r) => {
    if (r.url() === logoutPath && r.method() === 'POST') logoutRequests.push(r)
  })
  try {
    const [pending] = await Promise.all([
      authorized ? once(accountReads, 'pending', { signal: AbortSignal.timeout(stepTimeout) }) : null,
      second.goto(origin + '/#tai-khoan'),
    ])
    const signOut = button('Đăng xuất', second)
    await signOut.waitFor()
    if (pending) {
      assert.equal(pending[0].method(), 'GET')
      assert.equal(await signOut.isEnabled(), true)
    }
    const [signedOut] = await Promise.all([
      second.waitForResponse((r) => r.url() === logoutPath && r.request().method() === 'POST'),
      signOut.click(),
    ])
    assert.equal(signedOut.status(), 204)
    assert.equal(logoutRequests.length, 1)
  } finally {
    releaseAccount()
    if (authorized) await second.unrouteAll({ behavior: 'wait' })
  }
  await page.getByRole('heading', { name: 'Đăng nhập', exact: true }).waitFor()
  assert.equal((await context.request.get(origin + '/api/v1/deepfake/auth/me')).status(), 401)
  await button('Đăng xuất', second).waitFor({ state: 'hidden' })
  assert.equal(await advice().count(), 0)
  assert.equal(await technical.count(), 0)
  assert.equal(writes.filter((r) => r.url().includes('/verify/start')).length, 0)
  assert.deepEqual(errors, [])
  console.log(
    'Frontend 007: bàn phím và 360px, lưu phiên, retry, hai tab, P1, rollback và đăng xuất đạt',
  )
} finally {
  await browser.close()
}
