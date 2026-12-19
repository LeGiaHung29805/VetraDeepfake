import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { fillOtp } from './otp.mjs'

const origin = process.argv[2]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const { login, codes, original } = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
})
try {
  const context = await browser.newContext({
    ignoreHTTPSErrors: true,
    reducedMotion: 'reduce',
  })
  const page = await context.newPage()
  page.setDefaultTimeout(12000)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  const rows = page.locator('[data-case-ref]')
  const ids = () => rows.evaluateAll((nodes) => nodes.map((n) => n.dataset.caseRef))
  const click = async (name) => {
    const response = page.waitForResponse((r) => r.url().includes('/api/v1/admin/cases?'))
    await page.getByRole('button', { name, exact: true }).click()
    assert.equal((await response).status(), 200)
    await page.getByRole('button', { name: 'Lọc', exact: true }).waitFor({ state: 'visible' })
    await page.waitForFunction(
      () => !document.querySelector('.op-section')?.getAttribute('aria-busy')?.includes('true'),
    )
  }
  const control = async (name) =>
    assert.equal(
      (
        await context.request.post(origin + '/_test/' + name, {
          headers: { Origin: origin, 'Idempotency-Key': crypto.randomUUID() },
        })
      ).status(),
      200,
    )
  await page.goto(origin + '/staff/#van-hanh')
  await page.getByLabel('Tên đăng nhập').fill(login.handle)
  await page.getByLabel('Mật khẩu').fill(login.password)
  await fillOtp(page, codes)
  await click('Đăng nhập')
  assert.deepEqual(await ids(), original.slice(0, 20))
  await control('advance')
  await click('Trang sau')
  const second = original
    .slice(20)
    .filter((_, i) => ![5, 6].includes(i))
    .slice(0, 20)
  assert.deepEqual(await ids(), second)
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 820 })
    await rows.first().click()
    const dialog = page.getByRole('dialog')
    await dialog.waitFor()
    await dialog.getByText('Chưa có điểm kỹ thuật').waitFor()
    assert.equal(await page.locator('video,audio,textarea').count(), 0)
    assert.ok(
      await page.evaluate(
        () =>
          document.documentElement.scrollWidth <= innerWidth &&
          [...document.querySelectorAll('dialog[open]')].every(
            (d) => d.scrollWidth <= d.clientWidth + 1,
          ),
      ),
    )
    await page.keyboard.press('Escape')
    await dialog.waitFor({ state: 'hidden' })
    fs.mkdirSync('../artifacts/backend-006', { recursive: true })
    await page.screenshot({
      path: '../artifacts/backend-006/operator-' + width + '.png',
      fullPage: true,
    })
    await page.getByText('Trang 2', { exact: true }).waitFor()
    assert.deepEqual(await ids(), second)
  }
  await click('Trang sau')
  assert.deepEqual(await ids(), original.slice(-1))
  assert.equal(
    await page.getByRole('button', { name: 'Trang sau', exact: true }).isDisabled(),
    true,
  )
  await click('Trang trước')
  assert.deepEqual(await ids(), second)
  await click('Trang trước')
  assert.deepEqual(await ids(), original.slice(0, 20))
  await click('Trang sau')
  await rows.first().click()
  await page.getByRole('dialog').waitFor()
  await control('expire')
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  await page.getByRole('alert').filter({ hasText: 'Danh sách đã hết hạn' }).waitFor()
  assert.equal(await rows.count(), 0)
  assert.equal(await page.getByRole('dialog').count(), 0)
  await click('Làm mới')
  assert.equal((await ids()).length, 20)
  assert.notDeepEqual(await ids(), original.slice(0, 20))
  await page.getByLabel('Tình huống').selectOption('01')
  await click('Lọc')
  assert.equal(await rows.count(), 0)
  assert.equal(
    await page.getByRole('button', { name: 'Trang trước', exact: true }).isDisabled(),
    true,
  )
  await click('Xóa lọc')
  await control('revoke')
  await page.evaluate(() => window.dispatchEvent(new Event('focus')))
  await page.getByRole('heading', { name: 'Đăng nhập vận hành' }).waitFor()
  assert.equal(await rows.count(), 0)
  await page.reload()
  await page.getByRole('heading', { name: 'Đăng nhập vận hành' }).waitFor()
  assert.deepEqual(errors, [])
  console.log(
    '006 US2 · stable pages, insert/delete/owner, Escape, expiry, filters, role loss · 360/768/1440 OK',
  )
} finally {
  await browser.close()
}
