import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'

const origin = process.argv[3]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const { rid, login, codes, signal } = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
try {
  const owner = await browser.newContext({ ignoreHTTPSErrors: true })
  const page = await owner.newPage()
  page.setDefaultTimeout(18000)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  await page.goto(origin + '/#dang-nhap')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill('alice')
  await page.getByLabel('Mật khẩu', { exact: true }).fill('only-a-test-password')
  await page.getByRole('button', { name: 'Đăng nhập', exact: true }).click()
  await page.locator('#case-01').waitFor()
  await page.goto(origin + '/#ho-so/' + rid)
  const source = page.getByTestId('knowledge-source')
  await source.getByText('Nguồn hướng dẫn · R1', { exact: true }).waitFor()
  await source.locator('summary').click()
  await source.getByText('Thẻ K05 · Bản 1 · Nguồn S01', { exact: true }).waitFor()
  assert.ok((await page.locator('body').innerText()).includes('R1 · Gọi lại'))
  fs.mkdirSync('../artifacts/review-003', { recursive: true })
  for (const width of [360, 768, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    await page.screenshot({
      path: '../artifacts/review-003/owner-' + width + '.png',
      fullPage: true,
    })
  }
  const operators = await browser.newContext({ ignoreHTTPSErrors: true })
  const desk = await operators.newPage()
  desk.setDefaultTimeout(18000)
  await desk.goto(origin + '/staff/#van-hanh')
  await desk.getByLabel('Tên đăng nhập', { exact: true }).fill(login.handle)
  await desk.getByLabel('Mật khẩu', { exact: true }).fill(login.password)
  await desk.getByLabel('Mã xác thực', { exact: true }).fill(codes[Math.floor(Date.now() / 30000)])
  await desk.getByRole('button', { name: 'Đăng nhập', exact: true }).click()
  await desk.getByRole('button', { name: 'Bộ hướng dẫn', exact: true }).click()
  await desk.getByRole('heading', { name: 'R2 · Hiện hành', exact: true }).waitFor()
  for (const width of [360, 768, 1440]) {
    await desk.setViewportSize({ width, height: 900 })
    assert.ok(await desk.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    await desk.screenshot({
      path: '../artifacts/review-003/releases-' + width + '.png',
      fullPage: true,
    })
  }
  fs.writeFileSync(signal, 'revoke K05')
  await source
    .getByText('Một phần nguồn chưa dùng được. Hướng dẫn cơ bản vẫn được áp dụng.', { exact: true })
    .waitFor({ timeout: 35000 })
  assert.ok(!(await page.locator('body').innerText()).includes('R1 · Gọi lại'))
  assert.ok(!(await source.innerText()).includes('Thẻ K05'))
  const out = await page.request.get(
    origin + '/web/api/v1/deepfake/assessments/' + rid + '/knowledge',
  )
  const data = await out.json()
  assert.equal(data.matched_card, null)
  assert.ok(!data.aliases.includes('FIRST'))
  assert.deepEqual(errors, [])
  console.log('003 HTTPS: pinned R1/R2, operator library, revocation polling, mobile layouts OK')
} finally {
  await browser.close()
}
