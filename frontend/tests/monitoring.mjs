import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'

const origin = process.argv[3]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const { login, codes, model, marker } = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
try {
  const context = await browser.newContext({ ignoreHTTPSErrors: true })
  const page = await context.newPage()
  page.setDefaultTimeout(14000)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', async (r) => {
    if (r.url().includes('/monitoring/') && r.ok()) {
      assert.match(r.headers()['content-type'], /application\/vnd\.vetra\.ops-v2\+json/)
      assert.ok(!(await r.text()).includes(marker))
    }
  })
  const button = (name) => page.getByRole('button', { name, exact: true }).click()
  const metric = (key) => page.locator('[data-metric="' + key + '"]')
  await page.goto(origin + '/staff/#van-hanh')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill(login.handle)
  await page.getByLabel('Mật khẩu', { exact: true }).fill(login.password)
  await page.getByLabel('Mã xác thực', { exact: true }).fill(codes[Math.floor(Date.now() / 30000)])
  await button('Đăng nhập')
  await page.getByText('3 kết quả', { exact: true }).waitFor()
  await button('Sức khỏe dịch vụ')
  await metric('cases').waitFor()
  assert.equal(await metric('cases').textContent(), '3')
  assert.equal(await metric('finalizations').textContent(), '4')
  assert.equal(await metric('timeout_events').textContent(), '2')
  assert.equal(await metric('timeout_cases').textContent(), '1')
  assert.equal(await metric('duplicate_deliveries').textContent(), '1')
  await page.getByLabel('Chỉ ca có timeout').check()
  assert.equal(await page.locator('.ops-case').count(), 1)
  await page.locator('.ops-case').click()
  const dialog = page.getByRole('dialog')
  await dialog.getByText('Gói đã ghim · ' + model, { exact: true }).waitFor()
  assert.equal(await dialog.locator('li').filter({ hasText: 'Chốt hướng dẫn' }).count(), 2)
  assert.ok(!(await page.textContent('body')).includes(marker))
  fs.mkdirSync('../artifacts/review-008', { recursive: true })
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    assert.ok(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          [...document.querySelectorAll('dialog[open]')].every(
            (d) => d.scrollWidth <= d.clientWidth + 1,
          ),
      ),
    )
    await page.screenshot({
      path: '../artifacts/review-008/trace-' + width + '.png',
      fullPage: true,
    })
  }
  await button('Đóng trace')
  await page.getByLabel('Nguồn dữ liệu', { exact: true }).selectOption('false')
  const real = page.waitForResponse(
    (r) => r.url().includes('/monitoring/overview?synthetic=false') && r.ok(),
  )
  await button('Áp dụng bộ lọc')
  assert.equal((await (await real).json()).counts.cases, 0)
  await page.getByText(/Báo cáo chưa đầy đủ/).waitFor()
  await page.getByLabel('Nguồn dữ liệu', { exact: true }).selectOption('true')
  await page.getByLabel('Thiết bị', { exact: true }).selectOption('cpu')
  await page.getByLabel('Số worker', { exact: true }).fill('1')
  await page.getByLabel('Gói mô hình', { exact: true }).fill(model)
  const scoped = page.waitForResponse(
    (r) =>
      r.url().includes('/monitoring/overview?synthetic=true') &&
      r.url().includes('workers=1') &&
      r.ok(),
  )
  await button('Áp dụng bộ lọc')
  assert.equal((await (await scoped).json()).counts.cases, 3)
  await metric('cases').waitFor()
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    await page.screenshot({
      path: '../artifacts/review-008/overview-' + width + '.png',
      fullPage: true,
    })
  }
  // Real cookie realm change, without relying on a broadcast, must close the old trace.
  await page.locator('.ops-case').click()
  await dialog.getByText('Gói đã ghim · ' + model, { exact: true }).waitFor()
  const changed = await context.request.post(origin + '/api/v1/deepfake/auth/login', {
    data: { handle: 'alice', password: 'only-a-test-password' },
    headers: { Origin: origin, 'Idempotency-Key': 'monitoring-session-change' },
  })
  assert.equal(changed.status(), 200)
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  await page.getByText('Đăng nhập vận hành', { exact: true }).waitFor()
  assert.equal(await page.locator('.ops-case').count(), 0)
  assert.equal(await dialog.count(), 0)
  await page.reload()
  await page.getByText('Đăng nhập vận hành', { exact: true }).waitFor()
  assert.deepEqual(errors, [])
  console.log(
    '008 HTTPS: MFA, counters, filters, source separation, scoped trace, 360/768/1440, lost session passed.',
  )
} finally {
  await browser.close()
}
