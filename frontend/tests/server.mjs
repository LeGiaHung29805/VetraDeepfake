import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
const origin = process.argv[3]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
try {
  const context = await browser.newContext({
    ignoreHTTPSErrors: true,
    reducedMotion: 'reduce',
    viewport: { width: 1440, height: 1000 },
  })
  const page = await context.newPage()
  page.setDefaultTimeout(15000)
  const shots = path.resolve('../artifacts/vee-integration')
  fs.mkdirSync(shots, { recursive: true })
  const snap = async (name) => {
    await page.evaluate(() => document.fonts.ready)
    await page.screenshot({ path: path.join(shots, name + '.png'), fullPage: true })
  }
  const errors = []
  page.on('pageerror', (e) => {
    errors.push(e.message)
    console.error(e)
  })
  const button = (name) => page.getByRole('button', { name, exact: true }).click()
  const link = (name) => page.getByRole('link', { name, exact: true }).click()
  const text = (s) => page.getByText(s, { exact: false }).first().waitFor()
  const result = () => page.getByRole('region', { name: 'Giải thích và khuyến cáo' })
  const options = page.getByRole('dialog', { name: 'Tùy chọn hồ sơ' })
  const writes = []
  page.on('request', (req) => {
    if (req.method() === 'POST' && req.url().includes('/web/api/')) writes.push(req)
  })
  async function create(name) {
    await page.goto(origin + '/#dang-ky')
    await page.getByLabel('Tên hiển thị').fill(name)
    await page.getByLabel('Tên đăng nhập', { exact: true }).fill(name)
    await page.getByLabel('Mật khẩu', { exact: true }).fill('test-password-only')
    await page.getByLabel('Nhập lại mật khẩu').fill('test-password-only')
    await button('Đăng ký')
    await page.locator('#case-01').waitFor()
  }
  async function open(id) {
    await page.goto(origin + '/#mau')
    const accepted = page.waitForResponse((r) => r.url().endsWith('/analyze') && r.status() === 202)
    await page.locator('#case-' + id).click()
    const notice = page.getByRole('dialog', { name: 'Thời hạn lưu trước khi gửi' })
    await notice.waitFor()
    assert.equal(await page.locator('.service-case').count(), 0)
    await notice.getByText('Chỉ áp dụng cho video mẫu.', { exact: false }).waitFor()
    await button('Đã xem hạn lưu, gửi mẫu')
    const rid = (await (await accepted).json()).request_id
    await page.locator('.service-case h1').waitFor()
    await page
      .locator('.service-chat .bubble.check, .service-chat .bubble.ask, .service-confirmation')
      .first()
      .waitFor()
    assert.ok(page.url().endsWith('/' + rid))
    return rid
  }
  async function openOptions() {
    await button('Tùy chọn hồ sơ')
    await options.waitFor()
  }
  const viewports = [
    [320, 640],
    [360, 667],
    [768, 850],
    [1280, 720],
    [1440, 900],
  ]
  const fits = async () =>
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  await page.goto(origin)
  await page.getByRole('heading', { name: 'Kiểm chứng trước khi tin.' }).waitFor()
  const staffLinks =
    'a[href*="van-hanh"], a[href*="chuyen-vien"], a[href*="tri-thuc"], a[href^="/staff"]'
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    assert.equal(await page.locator(staffLinks).count(), 0)
    await button('Trợ giúp')
    const help = page.getByRole('dialog', { name: 'Trợ giúp và tùy chọn' })
    await help.waitFor()
    await page.keyboard.press('Escape')
    await help.waitFor({ state: 'hidden' })
    assert.equal(
      await page
        .getByRole('button', { name: 'Trợ giúp', exact: true })
        .evaluate((el) => el === document.activeElement),
      true,
    )
    await fits()
  }
  await link('Xem video riêng')
  await page.waitForFunction(
    () => document.querySelector('#video-rieng').getBoundingClientRect().top < innerHeight,
  )
  await create('alice')
  assert.equal(await page.locator(staffLinks).count(), 0)
  const rid = await open('01')
  await page.getByRole('heading', { name: 'Người gửi có thúc giục bạn làm ngay không?' }).waitFor()
  await page.locator('video:not([hidden])').waitFor()
  await page.locator('.vee[data-state="ASK_CONTEXT"]').waitFor()
  const portrait = page.locator('.vee-art')
  assert.equal(await portrait.evaluate((el) => getComputedStyle(el).animationName), 'none')
  await page.emulateMedia({ reducedMotion: 'no-preference' })
  const askingMotion = await portrait.evaluate((el) => getComputedStyle(el).animationName)
  assert.notEqual(askingMotion, 'none')
  await button('Tạm dừng hoạt họa Vee')
  assert.equal(await portrait.evaluate((el) => getComputedStyle(el).animationPlayState), 'paused')
  await button('Phát hoạt họa Vee')
  await page.emulateMedia({ reducedMotion: 'reduce' })
  for (const [width, height] of viewports) {
    await page.setViewportSize({ width, height })
    await fits()
    const question = await page.locator('.bubble.ask h2').boundingBox()
    const feed = await page.locator('.service-chat .conversation').boundingBox()
    const choice = await page.getByRole('button', { name: 'Có', exact: true }).boundingBox()
    await snap('01-vee-question-' + width)
    assert(
      question &&
        feed &&
        choice &&
        question.y >= feed.y - 1 &&
        question.y + question.height <= feed.y + feed.height + 1 &&
        choice.y + choice.height <= height,
      JSON.stringify({
        width,
        height,
        question,
        feed,
        choice,
        scroll: await page.evaluate(() => scrollY),
      }),
    )
  }
  await button('Vì sao Vee hỏi?')
  await page.getByRole('dialog', { name: 'Vì sao Vee hỏi?' }).waitFor()
  await page.keyboard.press('Escape')
  await snap('01-vee-question')
  const writesBeforeFile = writes.length
  await page.getByText('Chọn video trên thiết bị', { exact: true }).click()
  await page
    .getByLabel('Video trên thiết bị', { exact: true })
    .setInputFiles('public/samples/02-voice.mp4')
  await text('Tệp không khớp với video của hồ sơ này.')
  assert.equal(await page.locator('video').getAttribute('src'), null)
  assert.equal(writes.length, writesBeforeFile)
  await button('Mở video mẫu')
  await page.locator('video:not([hidden])').waitFor()
  assert.equal(await page.getByText('Điểm kỹ thuật mẫu', { exact: false }).isVisible(), false)
  assert.equal(await page.locator('.rating').count(), 0)
  await page.locator('video[aria-label="Video của hồ sơ"]:not([hidden])').waitFor()
  await page.getByRole('button', { name: 'Xem đoạn · 00:06 – 00:12', exact: false }).click()
  const at = await page.locator('video').evaluate((v) => {
    v.pause()
    return v.currentTime
  })
  assert.ok(at >= 6 && at < 7)
  const answering = page.waitForResponse((r) => r.url().endsWith('/verify/answer'))
  await button('Có')
  const answer = await (await answering).json()
  assert.equal(writes.at(-1).postDataJSON().question_id, 'q-press')
  await page
    .getByRole('heading', { name: 'Thông tin người nhận có khác với thông tin bạn biết không?' })
    .waitFor()
  assert.equal(await page.locator('.rating').count(), 0)
  await button('Dừng hỏi')
  await page.getByRole('heading', { name: 'Kiểm tra lại ngữ cảnh' }).waitFor()
  assert.equal(await page.getByLabel('Trả lời Vee').isVisible(), false)
  assert.equal(await page.getByLabel('Cho phép góp mã chủ đề khi chốt lần này').isVisible(), false)
  for (const [width, height] of viewports) {
    await page.setViewportSize({ width, height })
    await fits()
    const finish = await page
      .getByRole('button', { name: 'Xem kết quả', exact: true })
      .boundingBox()
    await snap('02-vee-confirm-' + width)
    assert(
      finish && finish.y + finish.height <= height,
      JSON.stringify({ width, height, finish, scroll: await page.evaluate(() => scrollY) }),
    )
  }
  await snap('02-vee-confirm')
  await openOptions()
  await options.getByText('Tùy chọn kết quả', { exact: true }).click()
  await page.getByLabel('Kèm giải thích khi xem kết quả').uncheck()
  await button('Đóng')
  const finishing = page.waitForResponse((r) => r.url().endsWith('/verify/finalize'))
  let resumeFinalize
  const resumed = new Promise((resolve) => {
    resumeFinalize = resolve
  })
  await page.route(
    '**/web/api/v1/deepfake/verify/finalize',
    async (route) => {
      await resumed
      await route.continue()
    },
    { times: 1 },
  )
  await button('Xem kết quả')
  try {
    const refreshed = page.waitForResponse((response) => response.url().endsWith('/auth/me'))
    await page.evaluate(() => window.dispatchEvent(new Event('focus')))
    assert.equal((await refreshed).status(), 200)
    await page.evaluate(
      () => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))),
    )
  } finally {
    resumeFinalize()
  }
  const completed = await finishing
  assert.equal(completed.request().postDataJSON().include_explanation, false)
  assert.equal(completed.status(), 200)
  assert.equal((await completed.json()).vee_result_state, 'PAUSE')
  await page.locator('.vee[data-state="PAUSE"]').waitFor()
  await page.getByRole('heading', { name: 'Tạm dừng', exact: true }).waitFor()
  await page.reload()
  await page.getByRole('heading', { name: 'Tạm dừng', exact: true }).waitFor()
  await page.emulateMedia({ reducedMotion: 'no-preference' })
  const resultMotion = await portrait.evaluate((el) => getComputedStyle(el).animationName)
  assert.notEqual(resultMotion, 'none')
  assert.notEqual(resultMotion, askingMotion)
  await page.emulateMedia({ reducedMotion: 'reduce' })
  for (const [width, height] of viewports) {
    await page.setViewportSize({ width, height })
    await fits()
    const back = await page.getByRole('link', { name: 'Về lịch sử', exact: true }).boundingBox()
    const advice = await page.locator('.service-advice').boundingBox()
    const details = await result().boundingBox()
    const video = await page.locator('video:not([hidden])').boundingBox()
    assert(
      back &&
        advice &&
        details &&
        video &&
        back.y + back.height <= height &&
        advice.y >= details.y &&
        advice.y + advice.height <= details.y + details.height &&
        video.y >= 0 &&
        video.y + video.height <= height,
      JSON.stringify({ width, height, back, advice, details, video }),
    )
    await snap('03-result-' + width)
    await openOptions()
    if (!(await options.getByText('Điểm kỹ thuật mẫu 0,79').isVisible()))
      await options.getByText('Chi tiết kỹ thuật').click()
    await options.getByText('Điểm kỹ thuật mẫu 0,79').waitFor()
    await fits()
    await page.keyboard.press('Escape')
  }
  await openOptions()
  const media = page.getByLabel('Cho chuyên viên xem video và nghe âm thanh', { exact: true })
  await media.click()
  await options.getByText('Lịch sử quyền · 1').waitFor()
  await media.click()
  await options.getByText('Lịch sử quyền · 2').waitFor()
  await options.getByText(/Phản hồi về bản/).click()
  await page.getByLabel('Mục phản hồi').selectOption('SEGMENT')
  const sent = page.waitForResponse((r) => r.url().endsWith('/feedback'))
  await button('Gửi phản hồi')
  assert.equal((await sent).request().postDataJSON().target, 'SEGMENT')
  await text('Đã ghi nhận phản hồi')
  await options.getByText('Xem trước bản rút gọn', { exact: true }).click()
  const exported = page.waitForEvent('download')
  await button('Tải bản rút gọn')
  const blob = JSON.parse(fs.readFileSync(await (await exported).path(), 'utf8'))
  assert.equal(blob.request_id, rid)
  assert.equal(blob.p1, 0.79)
  assert.equal(blob.action, 'PAUSE')
  assert.deepEqual(
    Object.keys(blob).sort(),
    ['request_id', 'simulated', 'model_version', 'p1', 'revision', 'action', 'reason_codes'].sort(),
  )
  await button('Đóng')
  await button('Sửa ngữ cảnh')
  await page.getByRole('heading', { name: 'Kiểm tra lại ngữ cảnh' }).waitFor()
  await button('Rút Bị thúc giục')
  await button('Xem kết quả')
  await page.getByRole('heading', { name: 'Xác minh thêm', exact: true }).waitFor()
  await link('Về lịch sử')
  await page.getByRole('heading', { name: 'Hồ sơ của alice' }).waitFor()
  assert.equal(await page.locator('.hosted-history-row').count(), 1)
  await page.locator('.hosted-history-row').click()
  await page.getByRole('heading', { name: 'Xác minh thêm', exact: true }).waitFor()
  assert.ok(page.url().endsWith('/' + rid))
  const other = await context.newPage()
  await other.goto(origin + '/#lich-su')
  await other.getByRole('heading', { name: 'Hồ sơ của alice' }).waitFor()
  await link('Tài khoản của alice')
  await button('Đăng xuất')
  await page.getByRole('link', { name: 'Đăng nhập', exact: true }).waitFor()
  console.log('Shared account, finalize, reload, consent, segment feedback and reopen OK')
  await other.getByRole('heading', { name: 'Đăng nhập', exact: true }).waitFor()
  assert.equal(await other.locator('.hosted-history-row').count(), 0)
  await other.close()
  await create('bobby')
  await page.goto(origin + '/#ho-so/' + rid)
  await text('Không tìm thấy hồ sơ')
  assert.equal(await page.locator('.service-case').count(), 0)
  await page.goto(origin + '/#tai-khoan')
  await button('Đăng xuất')
  await page.getByRole('link', { name: 'Đăng nhập', exact: true }).waitFor()
  await page.goto(origin + '/#dang-nhap')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill('alice')
  await page.getByLabel('Mật khẩu', { exact: true }).fill('test-password-only')
  await button('Đăng nhập')
  await page.locator('#case-03').waitFor()
  const startsBefore = writes.filter((r) => r.url().endsWith('/verify/start')).length
  await open('03')
  await text('Không chia sẻ mã OTP.')
  assert.equal(await page.getByRole('button', { name: 'Có', exact: true }).count(), 0)
  assert.equal(await page.locator('.rating').count(), 0)
  await button('Bổ sung thông tin')
  const response = page.getByLabel('Trả lời Vee')
  await response.fill('AUTH=NO')
  await response.press('Enter')
  await text('Mình hiểu như thế này')
  assert.match(await page.locator('[aria-current="step"]').innerText(), /Xác nhận/)
  await button('Sửa câu trả lời')
  await button('Bổ sung thông tin')
  assert.equal(await response.inputValue(), 'AUTH=NO')
  await button('Gửi câu trả lời')
  await text('Mình hiểu như thế này')
  await button('Xác nhận dữ kiện')
  await button('Xem kết quả')
  await page.getByRole('heading', { name: 'Tạm dừng', exact: true }).waitFor()
  await page.reload()
  await page.getByRole('heading', { name: 'Tạm dừng', exact: true }).waitFor()
  assert.ok(writes.filter((r) => r.url().endsWith('/verify/start')).length > startsBefore)
  for (const id of ['02', '08', '10', '14']) {
    await open(id)
    await page.locator('video:not([hidden])').waitFor()
    if (id === '08') {
      await text('Không có âm thanh')
      assert.equal(await page.locator('.case-evidence .seek').count(), 0)
    }
    if (await page.getByRole('button', { name: 'Dừng hỏi', exact: true }).count())
      await button('Dừng hỏi')
    await button('Xem kết quả')
    await result().waitFor()
  }
  await button('Xóa hồ sơ')
  await button('Xác nhận xóa')
  await page.getByRole('heading', { name: 'Hồ sơ của alice' }).waitFor()
  await page.getByRole('status', { name: 'Tiến độ xóa' }).waitFor()
  await page.reload()
  await page.getByRole('status', { name: 'Tiến độ xóa' }).waitFor()
  await page.locator('.vee-service-status .vee').waitFor()
  await page.waitForFunction(() => document.querySelectorAll('.hosted-history-row').length === 5)
  assert.equal(await page.locator('.hosted-history-row').count(), 5)
  const identity = await (await context.request.get(origin + '/api/v1/deepfake/auth/me')).json()
  const data = fs.readFileSync('public/samples/01-voice.mp4')
  const notice = await (await context.request.get(origin + '/web/api/v1/deepfake/retention')).json()
  for (let i = 0; i < 8; i++) {
    const accepted = await context.request.post(origin + '/web/api/v1/deepfake/analyze', {
      multipart: { media: { name: 'sample.mp4', mimeType: 'video/mp4', buffer: data } },
      headers: {
        Origin: origin,
        'X-CSRF-Token': identity.csrf_token,
        'Idempotency-Key': 'pagination-' + i,
        'Retention-Policy': notice.policy_version,
        'Retention-Notice': notice.notice_version,
      },
    })
    assert.equal(accepted.status(), 202)
  }
  await button('Làm mới')
  await page.waitForFunction(() => document.querySelectorAll('.hosted-history-row').length === 12)
  await button('Xem thêm')
  await page.waitForFunction(() => document.querySelectorAll('.hosted-history-row').length === 13)
  await page
    .locator('.hosted-history-row')
    .filter({ hasText: rid.slice(0, 8) })
    .click()
  await page.getByRole('heading', { name: 'Xác minh thêm', exact: true }).waitFor()
  await page.reload()
  await page.getByRole('heading', { name: 'Xác minh thêm', exact: true }).waitFor()
  await button('Trợ giúp')
  await page.getByLabel('Vee hỏi thêm trong hồ sơ mới').uncheck()
  await page.getByLabel('Hiện hoạt họa Vee').uncheck()
  await page.getByLabel('Ghi nhớ tùy chọn trên trình duyệt này').check()
  await button('Đóng')
  await open('01')
  assert.equal(
    writes.findLast((req) => req.url().endsWith('/verify/start')).headers()['verification-mode'],
    'MANUAL_ONLY',
  )
  await page.getByRole('heading', { name: 'Kiểm tra lại ngữ cảnh' }).waitFor()
  assert.equal(await page.locator('.current-question').count(), 0)
  assert.equal(await page.locator('.vee-toggle').first().isVisible(), false)
  await page.goto(origin + '/staff/#van-hanh')
  await page.getByText('Đăng nhập vận hành', { exact: true }).waitFor()
  assert.equal(await page.locator('.hosted-user').count(), 0)
  assert.deepEqual(errors, [])
  console.log(
    'Vee HTTPS · shared auth, DB history, server question IDs, proposals, finalize, reopen, consent, feedback, all six samples OK',
  )
} catch (error) {
  // Report the live frame if a navigation or update does not settle.
  const current = browser
    .contexts()
    .flatMap((context) => context.pages())
    .at(-1)
  if (current && !current.isClosed()) {
    const heading = await current.getByRole('heading').allTextContents()
    const alert = await current.getByRole('alert').allTextContents()
    console.error('Current view', heading, alert)
  }
  throw error
} finally {
  await browser.close()
}
