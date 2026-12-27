import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { fillOtp } from './otp.mjs'

const origin = process.argv[3]
assert.match(origin, /^https:\/\/(?:127\.0\.0\.1|localhost):\d+$/)
const { accounts } = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
})
const errors = []
const pages = {}
try {
  for (const role of ['editor', 'reviewer', 'publisher']) {
    const ctx = await browser.newContext({
      ignoreHTTPSErrors: process.env.VETRA_STRICT_TLS !== '1',
      timezoneId: 'UTC',
      viewport: { width: 1440, height: 1000 },
    })
    const p = await ctx.newPage()
    p.setDefaultTimeout(22000)
    p.on('pageerror', (e) => errors.push(e.message))
    await p.goto(origin + '/staff/#tri-thuc')
    await p.getByLabel('Tên đăng nhập', { exact: true }).fill(accounts[role].login.handle)
    await p.getByLabel('Mật khẩu', { exact: true }).fill(accounts[role].login.password)
    await fillOtp(p, accounts[role].codes)
    await p.getByRole('button', { name: 'Đăng nhập', exact: true }).click()
    await p.getByRole('heading', { name: 'Quản trị tri thức', exact: true }).waitFor()
    pages[role] = p
  }
  const { editor, reviewer, publisher } = pages
  const button = (p, name) => p.getByRole('button', { name, exact: true }).click()
  const ready = async (p) => {
    await p.locator('[aria-busy="false"]').waitFor()
  }
  const refresh = async (p) => {
    const [response] = await Promise.all([
      p.waitForResponse(
        (r) => r.request().method() === 'GET' && r.url().endsWith('/knowledge/workspace'),
      ),
      button(p, 'Tải lại dữ liệu'),
    ])
    assert.equal(response.status(), 200)
    await ready(p)
  }
  await editor.getByLabel('Mã nguồn', { exact: true }).fill('S03')
  await editor.getByLabel('Tham chiếu quyền sử dụng', { exact: true }).fill('synthetic-fixture-v1')
  await editor
    .getByLabel('Hạn sử dụng', { exact: true })
    .fill(new Date(Date.now() + 2 * 86400000).toISOString().slice(0, 16))
  await button(editor, 'Đăng ký nguồn')
  await editor.getByRole('heading', { name: 'Nguồn S03', exact: true }).waitFor()
  await button(editor, 'Quét nguồn S03')
  await editor.getByText(/Đã quét · Nhận 1/).waitFor()
  await button(editor, 'Quét nguồn S03')
  await editor.getByText(/Đã quét · Nhận 1 · Trùng 1/).waitFor()
  await button(editor, 'Đề xuất')
  await editor.locator('.knowledge-card').first().click()
  assert.equal(await editor.locator('.knowledge-card').count(), 1)
  async function approve() {
    await refresh(reviewer)
    await button(reviewer, 'Đề xuất')
    await reviewer.locator('.knowledge-card').first().click()
    await button(reviewer, 'Xác nhận đã kiểm riêng tư')
    await reviewer.locator('.knowledge-card').filter({ hasText: 'Bản nháp' }).waitFor()
    await reviewer.getByRole('button', { name: 'Chạy kiểm thử', exact: true }).waitFor()
    await ready(reviewer)
    await button(reviewer, 'Chạy kiểm thử')
    await reviewer.getByText(/Kiểm thử đạt/).waitFor()
    await button(reviewer, 'Duyệt đề xuất')
    await reviewer.locator('.knowledge-card').filter({ hasText: 'Đã duyệt' }).waitFor()
  }
  await approve()
  async function release() {
    await refresh(publisher)
    await button(publisher, 'Phát hành')
    await publisher.getByRole('checkbox', { name: /K05/ }).check()
    await button(publisher, 'Dựng bản để kiểm tra')
    await publisher.getByRole('heading', { name: 'Bản dựng chờ phát hành', exact: true }).waitFor()
    await publisher
      .getByRole('checkbox', {
        name: 'Tôi đã kiểm tra danh sách thẻ và bản dựng',
        exact: true,
      })
      .check()
    const [result] = await Promise.all([
      publisher.waitForResponse(
        (r) => r.request().method() === 'POST' && r.url().endsWith('/knowledge/publish'),
      ),
      button(publisher, 'Phát hành bản dựng'),
    ])
    assert.equal(result.status(), 200)
    const id = (await result.json()).release_id
    // Publishing commits first; the refreshed workspace renders later, for both releases.
    await publisher
      .getByRole('heading', { name: 'Bản ' + id.slice(0, 8) + ' · Hiện hành', exact: true })
      .waitFor()
    await ready(publisher)
    return id
  }
  const r1 = await release()
  await refresh(editor)
  await button(editor, 'Đề xuất')
  await editor.locator('.knowledge-card').first().click()
  const details = editor
    .locator('details')
    .filter({
      has: editor.locator('summary').filter({ hasText: 'Chỉnh sửa nội dung' }),
    })
    .first()
  await details.locator('summary').click()
  await details
    .locator('textarea[name="redacted_text"]')
    .fill('Bản cập nhật: hãy gọi lại qua kênh độc lập trước khi giao dịch.')
  await button(editor, 'Lưu bản sửa')
  await editor.locator('.knowledge-card').filter({ hasText: 'Chờ kiểm riêng tư' }).waitFor()
  await approve()
  const r2 = await release()
  assert.notEqual(r1, r2)
  fs.mkdirSync('../artifacts/review-knowledge-workflow', { recursive: true })
  for (const width of [360, 768, 1440]) {
    for (const [role, p] of Object.entries(pages)) {
      await p.setViewportSize({ width, height: 1000 })
      await p.evaluate(() => document.fonts.ready)
      assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      await p.screenshot({
        path: '../artifacts/review-knowledge-workflow/' + role + '-' + width + '.png',
        fullPage: true,
      })
    }
  }
  await publisher.getByRole('button', { name: /^Thu hồi thẻ / }).click()
  await publisher.getByRole('button', { name: /^Thu hồi thẻ / }).waitFor({ state: 'hidden' })
  await ready(publisher)
  const old = publisher.locator('.knowledge-release').filter({ hasText: r1.slice(0, 8) })
  await old.getByRole('button', { name: 'Chọn quay lui về bản này', exact: true }).click()
  await button(publisher, 'Xác nhận quay lui')
  await publisher
    .getByRole('heading', {
      name: 'Bản ' + r1.slice(0, 8) + ' · Hiện hành',
      exact: true,
    })
    .waitFor()
  await refresh(editor)
  await button(editor, 'Đề xuất')
  await editor.locator('.knowledge-card').first().click()
  await editor.getByText('Nội dung đã bị ngừng phục vụ hoặc thu hồi.', { exact: true }).waitFor()
  await button(editor, 'Đăng xuất')
  await editor.getByRole('heading', { name: 'Đăng nhập quản trị tri thức', exact: true }).waitFor()
  assert.deepEqual(errors, [])
  console.log(
    'Workflow HTTPS: register, scan dedup, privacy, test, approve, edit, publish R1/R2, revoke, rollback, role isolation and layouts OK',
  )
} catch (e) {
  fs.mkdirSync('../artifacts/review-knowledge-workflow', { recursive: true })
  for (const [role, p] of Object.entries(pages)) {
    await p.screenshot({
      path: '../artifacts/review-knowledge-workflow/failure-' + role + '.png',
      fullPage: true,
    })
    console.error(
      role,
      await p.locator('details').evaluateAll((items) =>
        items.map((item) => ({
          open: item.open,
          summary: item.querySelector('summary')?.textContent,
        })),
      ),
    )
  }
  console.error(errors)
  throw e
} finally {
  await browser.close()
}
