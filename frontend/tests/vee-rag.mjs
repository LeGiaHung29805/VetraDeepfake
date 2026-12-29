import assert from 'node:assert/strict'
import fs from 'node:fs'
import { chromium } from 'playwright'
import { fillOtp } from './otp.mjs'

const { rid, login, codes, output } = JSON.parse(fs.readFileSync(0, 'utf8'))
const origin = process.argv[2]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
const errors = []
const writes = []
const widths = [360, 768, 1440]
async function desktop() {
  const context = await browser.newContext({ ignoreHTTPSErrors: true })
  const page = await context.newPage()
  page.setDefaultTimeout(20000)
  page.on('pageerror', e => errors.push(e.message))
  page.on('request', r => {
    if (r.url().endsWith('/rag-lookup')) writes.push(r)
    if (new URL(r.url()).protocol === 'https:') assert.ok(r.url().startsWith(origin + '/'))
  })
  return page
}
async function capture(page, target, name) {
  for (const width of widths) {
    await page.setViewportSize({ width, height: 900 })
    await page.evaluate(() => document.fonts.ready)
    assert.equal(await target.evaluate(el => el.scrollWidth <= el.clientWidth + 1), true, name + width)
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1))
    if (output) await target.screenshot({ path: output + '/' + name + '-' + width + '.png' })
  }
}
try {
  const page = await desktop()
  const response = await page.request.post(origin + '/api/v1/deepfake/auth/login', {
    headers: { Origin: origin, 'Idempotency-Key': crypto.randomUUID() },
    data: { handle: 'rag-case', password: 'only-a-test-password' },
  })
  assert.equal(response.status(), 200)
  await page.goto(origin + '/#ho-so/' + rid)
  const form = page.locator('.vee-lookup')
  await form.getByText('Tìm tên người mời thực hành tại đâu?').waitFor()
  await capture(page, form, 'owner')
  assert.equal(writes.length, 0)
  await form.getByRole('radio').check()
  const button = form.getByRole('button', { name: 'Tra cứu thử' })
  await button.focus()
  await page.keyboard.press('Enter')
  await form.getByText('Tên ở cột Gốm.').waitFor()
  assert.equal(writes.length, 1)
  assert.deepEqual(Object.keys(writes[0].postDataJSON()).sort(),
    ['binding', 'bundle_digest', 'code', 'expected_version', 'release'])
  await capture(page, form, 'citations')
  await page.getByRole('button', { name: 'Chốt hướng dẫn', exact: true }).click()
  await page.getByText('Đã chốt hướng dẫn.', { exact: true }).waitFor()
  assert.equal(await form.count(), 0)
  await page.reload()
  await page.getByText('Đã chốt hướng dẫn.', { exact: true }).waitFor()
  assert.ok(!(await page.locator('body').innerText()).includes('cột Gốm'))
  const staff = await desktop()
  await staff.goto(origin + '/staff/#van-hanh')
  await staff.getByLabel('Tên đăng nhập', { exact: true }).fill(login.handle)
  await staff.getByLabel('Mật khẩu', { exact: true }).fill(login.password)
  await fillOtp(staff, codes)
  await staff.getByRole('button', { name: 'Đăng nhập', exact: true }).click()
  await staff.getByRole('button', { name: 'Sức khỏe dịch vụ', exact: true }).click()
  const panel = staff.locator('.rag-panel')
  await panel.getByText('Hiệu lực · Kiểm thử').waitFor()
  await panel.locator('summary').click()
  await panel.getByText('Trả lời kèm trích dẫn').waitFor()
  const summary = await panel.innerText()
  assert.ok(summary.includes('0 lượt gửi Gemini') && summary.includes('2 lượt gọi kiểm thử'))
  await capture(staff, panel, 'dashboard')
  const link = staff.locator('.ops-case')
  await link.click()
  const modal = staff.getByRole('dialog')
  const rows = modal.locator('.vee-event').filter({ hasText: 'RAG ·' })
  await rows.last().waitFor()
  assert.equal(await rows.count(), 9)
  await rows.last().locator('summary').click()
  assert.ok((await rows.last().innerText()).includes('RAG_RETURNED'))
  assert.ok(!(await modal.innerText()).includes('cột Gốm'))
  await capture(staff, rows.last(), 'trace')
  assert.equal(writes.length, 1)
  assert.deepEqual(errors, [])
} finally {
  await browser.close()
}
