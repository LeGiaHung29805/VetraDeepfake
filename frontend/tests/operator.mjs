import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'

const origin = process.argv[3]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const [login, codes] = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
try {
  const context = await browser.newContext({ ignoreHTTPSErrors: true })
  const page = await context.newPage()
  page.setDefaultTimeout(12000)
  const errors = []
  page.on('pageerror', (err) => errors.push(err.message))
  const button = (name) => page.getByRole('button', { name, exact: true }).click()
  const dialog = page.getByRole('dialog')
  const fits = async () =>
    assert.ok(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          [...document.querySelectorAll('dialog[open]')].every(
            (d) => d.scrollWidth <= d.clientWidth + 1,
          ),
      ),
    )
  await page.goto(origin)
  await page.getByText('Khu vực vận hành').click()
  await page.getByLabel('Tên đăng nhập').fill(login.handle)
  await page.getByLabel('Mật khẩu').fill(login.password)
  await page.getByLabel('Mã xác thực').fill(codes[Math.floor(Date.now() / 30000)])
  await button('Đăng nhập')
  await page.getByText('2 kết quả').waitFor()
  await button('Người dùng')
  await page.getByText('1 hồ sơ · 1 lượt chốt').click()
  await page.getByText('1 kết quả').waitFor()
  await button('Xóa lọc')
  await page.getByText('2 kết quả').waitFor()
  await page.getByLabel('Tình huống').selectOption('01')
  await button('Lọc')
  await page.getByText('1 kết quả').waitFor()
  const open = async () => {
    await page.locator('.op-row').click()
    await dialog.waitFor()
  }
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 820 })
    await fits()
    await open()
    await dialog.getByText('0,79', { exact: true }).waitFor()
    await fits()
    for (const tab of ['Video', 'Âm thanh', 'Hội thoại']) {
      await button(tab)
      await dialog.getByText('Vai trò vận hành chỉ xem tóm tắt.', { exact: false }).waitFor()
      assert.equal(await page.locator('video,audio,textarea').count(), 0)
    }
    await button('AI Trace')
    await dialog.getByText(/Đã chốt/).waitFor()
    await fits()
    await page.keyboard.press('Escape')
    await dialog.waitFor({ state: 'hidden' })
    assert.equal(await page.getByLabel('Tình huống').inputValue(), '01')
  }
  await open()
  const pending = page.waitForEvent('download')
  await button('Tải tóm tắt JSON')
  const download = await pending
  const data = JSON.parse(fs.readFileSync(await download.path(), 'utf8'))
  assert.deepEqual(
    Object.keys(data).sort(),
    [
      'case_ref',
      'synthetic',
      'scenario_code',
      'model_id',
      'release_id',
      'p1',
      'revision',
      'decision',
      'review_state',
    ].sort(),
  )
  assert.equal(data.revision, 2)
  await button('Đóng')
  await page.getByLabel('Tình huống').selectOption('08')
  await button('Lọc')
  await page.locator('.op-row').filter({ hasText: 'Mẫu 08' }).waitFor()
  await open()
  await dialog.getByText('Chưa có điểm kỹ thuật').waitFor()
  // Login in the user realm revokes the staff cookie, even without a broadcast.
  const res = await context.request.post(origin + '/api/v1/deepfake/auth/login', {
    data: { handle: 'alice', password: 'only-a-test-password' },
    headers: { Origin: origin, 'Idempotency-Key': 'operator-change' },
  })
  assert.equal(res.status(), 200)
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  await dialog.waitFor({ state: 'hidden' })
  await page.getByText('Đăng nhập vận hành').waitFor()
  assert.equal(await page.locator('.op-row').count(), 0)
  await page.reload()
  await page.getByText('Đăng nhập vận hành').waitFor()
  assert.equal(await dialog.count(), 0)
  assert.deepEqual(errors, [])
  console.log('006 · operator, filters, scope change, trace, download, 360/768/1440 OK')
} finally {
  await browser.close()
}
