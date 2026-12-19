import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'

const origin = process.argv[3]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const { rid, login, codes } = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
})
const errors = []
try {
  const ownerContext = await browser.newContext({ ignoreHTTPSErrors: true })
  const staffContext = await browser.newContext({ ignoreHTTPSErrors: true })
  const owner = await ownerContext.newPage()
  const staff = await staffContext.newPage()
  for (const page of [owner, staff]) {
    page.setDefaultTimeout(14000)
    page.on('pageerror', (error) => errors.push(error.message))
  }
  const click = (page, name) => page.getByRole('button', { name, exact: true }).click()
  const review = owner.getByRole('region', {
    name: 'Yêu cầu chuyên viên',
    exact: true,
  })
  const dialog = owner.getByRole('dialog')
  const chat = staff.getByRole('region', {
    name: 'Chat được cấp quyền',
    exact: true,
  })
  const rights = owner.getByLabel('Cho chuyên viên đọc câu hỏi và câu trả lời đã xác nhận', {
    exact: true,
  })
  async function create() {
    const response = owner.waitForResponse(
      (r) => r.request().method() === 'POST' && r.url().endsWith('/reviews'),
    )
    await click(owner, 'Gửi yêu cầu chuyên viên')
    const res = await response
    assert.equal(res.status(), 201)
    const item = await res.json()
    await review
      .getByText('Bản ' + item.revision + ' · Đang chờ chuyên viên', {
        exact: true,
      })
      .waitFor()
    return item
  }
  async function claim(id) {
    await click(staff, 'Tải lại hàng chờ')
    const item = staff.locator('article').filter({ hasText: id })
    await item.getByRole('button', { name: 'Nhận yêu cầu', exact: true }).click()
    await chat.getByText('Người gửi có thúc giục bạn làm ngay không?', { exact: true }).waitFor()
  }
  async function reopen() {
    const response = owner.waitForResponse(
      (r) => r.request().method() === 'POST' && r.url().endsWith('/reopen'),
    )
    await click(owner, 'Sửa ngữ cảnh')
    assert.equal((await response).status(), 200)
  }
  await owner.goto(origin + '/#ho-so/' + rid)
  await owner.getByLabel('Tên đăng nhập', { exact: true }).fill('alice')
  await owner.getByLabel('Mật khẩu', { exact: true }).fill('only-a-test-password')
  await click(owner, 'Đăng nhập')
  await click(owner, 'Tùy chọn hồ sơ')
  const first = await create()
  await staff.goto(origin + '/staff/#chuyen-vien')
  await staff.getByLabel('Tên đăng nhập', { exact: true }).fill(login.handle)
  await staff.getByLabel('Mật khẩu', { exact: true }).fill(login.password)
  await staff.getByLabel('Mã xác thực', { exact: true }).fill(codes[Math.floor(Date.now() / 30000)])
  await click(staff, 'Đăng nhập chuyên viên')
  await claim(first.review_id)
  fs.mkdirSync('../artifacts/review-007', { recursive: true })
  for (const width of [360, 768, 1440]) {
    await staff.setViewportSize({ width, height: 900 })
    assert.ok(await staff.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    await staff.screenshot({
      path: '../artifacts/review-007/reviewer-' + width + '.png',
      fullPage: true,
    })
  }
  await rights.click()
  await review.getByText('Bản 2 · Đã hủy yêu cầu', { exact: true }).waitFor()
  await click(staff, 'Tải lại hàng chờ')
  await staff.getByText('Không có yêu cầu trong hàng chờ.', { exact: true }).waitFor()
  assert.equal(await chat.count(), 0)
  assert.equal(
    (
      await staffContext.request.get(
        origin + '/api/v1/admin/reviews/' + first.review_id + '/conversation',
      )
    ).status(),
    404,
  )
  await rights.click()
  const second = await create()
  assert.notEqual(second.review_id, first.review_id)
  await claim(second.review_id)
  await staff.getByLabel('Nhận định', { exact: true }).selectOption('FLAG_ERROR')
  await staff.getByLabel('Lý do', { exact: true }).selectOption('WRONG_CONTEXT')
  await click(staff, 'Tải lại hàng chờ')
  await chat.waitFor()
  assert.equal(await staff.getByLabel('Nhận định', { exact: true }).inputValue(), 'FLAG_ERROR')
  assert.equal(await staff.getByLabel('Lý do', { exact: true }).inputValue(), 'WRONG_CONTEXT')
  await click(staff, 'Gửi ý kiến chuyên viên')
  await staff
    .getByText('Đã gửi ý kiến tới đúng bản chốt. Quyền đọc ca đã đóng.', {
      exact: true,
    })
    .waitFor()
  assert.equal(await chat.count(), 0)
  await click(owner, 'Cập nhật yêu cầu')
  await review.getByText('Cần kiểm tra sai lệch · Ngữ cảnh chưa phù hợp', { exact: true }).waitFor()
  await owner.reload()
  await click(owner, 'Tùy chọn hồ sơ')
  await review.getByText('Bản 2 · Đã có ý kiến', { exact: true }).waitFor()
  for (const width of [360, 768, 1440]) {
    await owner.setViewportSize({ width, height: 900 })
    await review.scrollIntoViewIfNeeded()
    assert.ok(
      await owner.evaluate(() => {
        const d = document.querySelector('dialog[open]')
        return (
          document.documentElement.scrollWidth <= innerWidth && d.scrollWidth <= d.clientWidth + 1
        )
      }),
    )
    await owner.screenshot({
      path: '../artifacts/review-007/owner-' + width + '.png',
      fullPage: true,
    })
  }
  await dialog.getByRole('button', { name: 'Đóng', exact: true }).click()
  await reopen()
  const finish = owner.getByRole('button', { name: 'Xem kết quả', exact: true })
  const stop = owner.getByRole('button', { name: 'Dừng hỏi', exact: true })
  await finish.or(stop).first().waitFor()
  if (await stop.isVisible()) await stop.click()
  await click(owner, 'Xem kết quả')
  await click(owner, 'Tùy chọn hồ sơ')
  const third = await create()
  assert.notEqual(third.revision, second.revision)
  assert.equal(third.outcome, null)
  await claim(third.review_id)
  await dialog.getByRole('button', { name: 'Đóng', exact: true }).click()
  await reopen()
  await staff.getByLabel('Nhận định', { exact: true }).selectOption('AGREE')
  await staff.getByLabel('Lý do', { exact: true }).selectOption('VERIFY_SOURCE')
  await click(staff, 'Gửi ý kiến chuyên viên')
  await staff.getByRole('alert').waitFor()
  assert.equal(await chat.count(), 0)
  await staff.reload()
  await staff.getByText('Không có yêu cầu trong hàng chờ.', { exact: true }).waitFor()
  assert.deepEqual(errors, [])
  console.log(
    '007 HTTPS: owner request, MFA claim, revoke, structured resolve, reload, new revision, stale resolve, 360/768/1440 passed.',
  )
} finally {
  await browser.close()
}
