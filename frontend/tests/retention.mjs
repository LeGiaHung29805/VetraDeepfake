import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { randomUUID } from 'node:crypto'

const origin = process.argv[2]
const url = new URL(origin)
assert.equal(url.protocol, 'https:')
assert.ok(['localhost', '127.0.0.1'].includes(url.hostname))
const shots = path.resolve('../artifacts/retention-review')
fs.mkdirSync(shots, { recursive: true })
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
  headless: true,
})
const observations = {}
const seeded = process.argv.includes('--seeded') ? JSON.parse(fs.readFileSync(0, 'utf8')) : null
let page
const requests = []
let stage = 'register'
try {
  const context = await browser.newContext({
    viewport: { width: 1440, height: 1000 },
    reducedMotion: 'reduce',
  })
  page = await context.newPage()
  page.setDefaultTimeout(15000)
  page.on('request', (request) => {
    if (request.url().includes('/api/v1/'))
      requests.push([
        request.method(),
        new URL(request.url()).pathname.replace(/[a-f0-9-]{36}/g, '{id}'),
      ])
  })
  page.on('response', (response) => {
    if (response.url().includes('/api/v1/'))
      requests.push([
        response.status(),
        new URL(response.url()).pathname.replace(/[a-f0-9-]{36}/g, '{id}'),
      ])
  })
  page.on('requestfailed', (request) => {
    if (request.url().includes('/api/v1/'))
      requests.push(['ABORT', new URL(request.url()).pathname.replace(/[a-f0-9-]{36}/g, '{id}')])
  })
  const errors = []
  page.on('pageerror', (error) => {
    errors.push(error.message)
    console.error('Browser runtime:', error.message)
  })
  let uploads = 0
  page.on('request', (request) => {
    if (request.method() === 'POST' && request.url().endsWith('/analyze')) uploads++
  })
  const button = (name) => page.getByRole('button', { name, exact: true })
  const get = (endpoint) =>
    page.evaluate(async (endpoint) => {
      const response = await fetch(endpoint)
      return { status: response.status, data: await response.json() }
    }, endpoint)
  const snap = async (name) => {
    await page.evaluate(() => document.fonts.ready)
    await page.screenshot({ path: path.join(shots, name + '.png'), fullPage: true })
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  }
  const handle = 'retention-' + randomUUID().slice(0, 8)
  const password = randomUUID() + '-review'
  await page.goto(origin + (seeded ? '/#dang-nhap' : '/#dang-ky'))
  if (!seeded) await page.getByLabel('Tên hiển thị').fill('Review hạn lưu')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill(seeded?.login.handle ?? handle)
  await page.getByLabel('Mật khẩu', { exact: true }).fill(seeded?.login.password ?? password)
  if (!seeded) await page.getByLabel('Nhập lại mật khẩu').fill(password)
  await button(seeded ? 'Đăng nhập' : 'Đăng ký').click()
  await page.locator('#case-01').waitFor()
  const notice = page.getByRole('dialog', { name: 'Thời hạn lưu trước khi gửi' })
  stage = 'notice cancellation'
  await page.locator('#case-01').click()
  await notice.waitFor()
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    await snap('notice-' + width)
  }
  assert.equal(uploads, 0)
  await button('Hủy gửi').click()
  await notice.waitFor({ state: 'hidden' })
  assert.equal(uploads, 0)
  await page.locator('#case-01').click()
  await notice.waitFor()
  await page.keyboard.press('Escape')
  await notice.waitFor({ state: 'hidden' })
  assert.equal(uploads, 0)
  observations.cancelDoesNotUpload = true

  const create = async () => {
    await page.goto(origin + '/#mau')
    await page.locator('#case-02').click()
    await notice.waitFor()
    const accepted = page.waitForResponse(
      (response) => response.url().endsWith('/analyze') && response.status() === 202,
    )
    await button('Đã xem hạn lưu, gửi mẫu').click()
    const rid = (await (await accepted).json()).request_id
    await button('Xóa hồ sơ').waitFor()
    return rid
  }
  const erase = async (rid) => {
    await button('Xóa hồ sơ').click()
    const confirmation = page.getByRole('alertdialog', { name: 'Xóa hồ sơ' })
    await confirmation.waitFor()
    const accepted = page.waitForResponse(
      (response) =>
        response.request().method() === 'DELETE' && response.url().endsWith('/jobs/' + rid),
    )
    await confirmation.getByRole('button', { name: 'Xác nhận xóa', exact: true }).click()
    const response = await accepted
    assert.equal(response.status(), 202)
    const event = (await response.json()).event_id
    await page.getByRole('status', { name: 'Tiến độ xóa' }).waitFor()
    assert.equal((await get('/web/api/v1/deepfake/jobs/' + rid)).status, 404)
    return event
  }
  stage = 'first case and deletion'
  const first = await create()
  stage = 'open case options'
  await button('Tùy chọn hồ sơ').click()
  const options = page.getByRole('dialog', { name: 'Tùy chọn hồ sơ' })
  stage = 'open retention details'
  await options.getByText('Thời hạn lưu của hồ sơ', { exact: true }).click()
  stage = 'read retention deadline'
  await options.getByText('Hạn hồ sơ và tóm tắt:', { exact: false }).waitFor()
  await snap('case-deadlines')
  await options.getByRole('button', { name: 'Đóng', exact: true }).click()
  stage = 'delete first case'
  const firstReceipt = await erase(first)
  await page.reload()
  await page.getByRole('status', { name: 'Tiến độ xóa' }).waitFor()
  await page.getByText('Mã biên nhận: ' + firstReceipt, { exact: true }).waitFor()
  observations.receiptSurvivesReload = true
  stage = 'second case and deletion'
  const second = await create()
  const secondReceipt = await erase(second)
  await page.reload()
  await page.getByText('Mã biên nhận: ' + secondReceipt, { exact: true }).waitFor()
  const stored = (await get('/web/api/v1/deepfake/deletions')).data
  assert.equal(stored.items.length, Math.min(20, 2 + (seeded?.seeded_receipts ?? 0)))
  observations.storedReceipts = stored.items.length
  await snap('two-receipts-before-open')
  stage = 'receipt archive'
  await page.getByText('Biên nhận xóa hồ sơ', { exact: false }).first().click()
  await button('Xem biên nhận ' + firstReceipt).click()
  await page.getByText('Mã biên nhận: ' + firstReceipt, { exact: true }).waitFor()
  observations.olderReceiptReachable = true
  await button('Làm mới').click()
  await page.getByText('Mã biên nhận: ' + firstReceipt, { exact: true }).waitFor()
  await page
    .locator('.vee-service-status')
    .getByRole('button', { name: 'Đóng', exact: true })
    .click()
  await page.getByRole('status', { name: 'Tiến độ xóa' }).waitFor({ state: 'hidden' })
  await button('Làm mới').click()
  await page.getByRole('status', { name: 'Tiến độ xóa' }).waitFor({ state: 'hidden' })
  await button('Xem biên nhận ' + secondReceipt).click()
  await page.getByText('Mã biên nhận: ' + secondReceipt, { exact: true }).waitFor()
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    await snap('receipts-' + width)
  }
  observations.reopenAnyReceipt = true
  if (seeded) {
    stage = 'receipt pagination'
    assert.equal(await button('Xem biên nhận ' + seeded.oldest_receipt).count(), 0)
    await button('Xem thêm biên nhận').click()
    await button('Xem biên nhận ' + seeded.oldest_receipt).click()
    await page.getByText('Mã biên nhận: ' + seeded.oldest_receipt, { exact: true }).waitFor()
    await button('Kiểm tra tiến độ xóa').click()
    await page.getByText('Mã biên nhận: ' + seeded.oldest_receipt, { exact: true }).waitFor()
    observations.pagination = true
  }
  stage = 'online purge completion'
  await page
    .getByText('Đã kiểm chứng dọn dữ liệu trực tuyến.', { exact: true })
    .waitFor({ timeout: 105000 })
  await page.getByText('Hạn bản sao lưu cuối:', { exact: false }).waitFor()
  observations.onlinePurgeVerified = true
  await snap('receipt-verified')
  assert.deepEqual(errors, [])
  fs.writeFileSync(path.join(shots, 'result.json'), JSON.stringify(observations, null, 2))
  console.log(JSON.stringify(observations))
} catch (error) {
  console.error('Retention review failed at', stage, ':', error.name)
  console.error(JSON.stringify(requests.slice(-25)))
  if (page && stage !== 'register')
    await page.screenshot({ path: path.join(shots, 'failure.png'), fullPage: true }).catch(() => {})
  process.exitCode = 1
} finally {
  if (page && !page.isClosed()) {
    try {
      await page.evaluate(async () => {
        const me = await fetch('/api/v1/deepfake/auth/me')
        if (!me.ok) return
        const profile = await me.json()
        const logout = await fetch('/api/v1/deepfake/auth/logout', {
          method: 'POST',
          headers: { 'X-CSRF-Token': profile.csrf_token, 'Idempotency-Key': crypto.randomUUID() },
        })
        if (logout.status !== 204) throw new Error('Review logout failed')
        const after = await fetch('/api/v1/deepfake/auth/me')
        if (after.status !== 401) throw new Error('Review session was not revoked')
      })
    } catch {
      console.error('Review session cleanup needs inspection')
      process.exitCode = 1
    }
  }
  await browser.close()
}
