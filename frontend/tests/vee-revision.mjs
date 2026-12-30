import test from 'node:test'
import assert from 'node:assert/strict'
import { confirmedEdit, commandBody } from '../src/features/verification/veeContext.ts'

const question = { issue: 2, question_id: 'Q11', options: [{ code: 'DONE' }, { code: 'NOT_STARTED' }] }
const session = {
  request_id: 'one',
  version: 3,
  bundle_digest: 'd',
  context: { binding: 'pin' },
  state: 'ACTIVE',
  question: null,
  answers: [{ issue: 2, edit_question: question }],
}
const preview = {
  version: 3,
  binding: 'pin',
  decision: 'SUGGEST',
  intent: 'REPLACE',
  issue: 2,
  selections: ['NOT_STARTED'],
  text: 'must not reach the command',
  spans: [[0, 3]],
  impact: { before: 'A', after: 'B' },
}
test('only an explicit approved delta reaches the command', () => {
  const edit = confirmedEdit(session, 'one', preview)
  assert.deepEqual(edit, { op: 'replace', issue: 2, selections: ['NOT_STARTED'] })
  assert.deepEqual(commandBody(session, edit, 'event'), {
    ...edit,
    client_event_id: 'event',
    expected_version: 3,
    bundle_digest: 'd',
    binding: 'pin',
  })
  const retract = confirmedEdit(session, 'one', { ...preview, intent: 'RETRACT', selections: [] })
  assert.deepEqual(retract, { op: 'retract', issue: 2 })
  assert.equal(confirmedEdit(session, 'one', { ...preview, intent: 'RETRACT' }), undefined)
  assert.equal(confirmedEdit(session, 'one', { ...preview, selections: ['PARTIAL'] }), undefined)
})
test('late replies after a change of tab, rights, target or binding never confirm', () => {
  for (const next of [
    undefined,
    { ...session, context: undefined },
    { ...session, version: 4 },
    { ...session, state: 'FINALIZED' },
    { ...session, context: { binding: 'other' } },
    { ...session, answers: [] },
  ])
    assert.equal(confirmedEdit(next, 'one', preview), undefined)
  assert.equal(confirmedEdit(session, 'two', preview), undefined)
  for (const bad of [
    { decision: 'CHOOSE' },
    { issue: 99 },
    { intent: 'ANSWER' },
    { intent: 'FOLLOW_UP' },
    { impact: null },
  ])
    assert.equal(confirmedEdit(session, 'one', { ...preview, ...bad }), undefined)
})

if (process.env.VETRA_CONTEXT_ORIGIN) {
  test('HTTPS owner path, keyboard, 360px, cancellation, two tabs and lost access', async () => {
    const { chromium } = await import('playwright')
    const origin = process.env.VETRA_CONTEXT_ORIGIN
    assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
    const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
    try {
      const profile = await browser.newContext({
        ignoreHTTPSErrors: true,
        viewport: { width: 360, height: 780 },
        reducedMotion: 'reduce',
      })
      profile.setDefaultTimeout(18000)
      const page = await profile.newPage()
      const errors = []
      const writes = []
      page.on('pageerror', (error) => errors.push(error.name))
      page.on('request', (request) => {
        if (request.method() === 'POST' && request.url().endsWith('/commands'))
          writes.push(request.postDataJSON())
      })
      const button = (name, tab = page) => tab.getByRole('button', { name, exact: true })
      const key = async (name, tab = page) => {
        const control = button(name, tab)
        await control.waitFor()
        await tab.waitForFunction(
          (text) =>
            [...document.querySelectorAll('button')].some(
              (node) =>
                (node.getAttribute('aria-label') || node.textContent.trim()) === text &&
                !node.disabled &&
                node.getClientRects().length,
            ),
          name,
        )
        await control.press('Enter')
      }
      const fit = async () =>
        assert.ok(
          await page.evaluate(
            () =>
              document.documentElement.scrollWidth <= innerWidth &&
              [...document.querySelectorAll('.vee-draft *, .vee-memory *')].every(
                (el) => el.scrollWidth <= el.clientWidth + 1 || !el.clientWidth,
              ),
          ),
        )
      // Scale text independently of the viewport, including labels specified
      // in pixels. A fixed height or nowrap can otherwise hide a confirmation.
      const fitWithLargeType = async () => {
        await page.evaluate(async () => {
          await document.fonts.ready
          const panels = [...document.querySelectorAll('.vee-draft,.vee-memory,.vee-draft *,.vee-memory *')]
          const sizes = panels.map((el) => parseFloat(getComputedStyle(el).fontSize))
          panels.forEach((el, i) => {
            el.style.fontSize = sizes[i] * 2 + 'px'
          })
        })
        try {
          await fit()
          const clipped = await page.evaluate(() =>
            [
              ...document.querySelectorAll(
                '.vee-draft button,.vee-memory button,.vee-draft dd,.vee-draft .vee-support,.vee-memory p',
              ),
            ]
              .filter(
                (el) =>
                  el.scrollHeight > el.clientHeight + 1 || el.getBoundingClientRect().right > innerWidth + 1,
              )
              .map((el) => el.tagName),
          )
          assert.deepEqual(clipped, [])
        } finally {
          await page.evaluate(() =>
            document
              .querySelectorAll('.vee-draft,.vee-memory,.vee-draft *,.vee-memory *')
              .forEach((el) => el.style.removeProperty('font-size')),
          )
        }
      }
      const box = page.locator('#vee-draft-text')
      const propose = async (line) => {
        await key('Diễn đạt bằng lời của bạn')
        await box.fill(line)
        await key('Xem đề xuất')
      }
      const draft = page.locator('.vee-draft')
      const memory = page.locator('.vee-memory')
      const shots = '../artifacts/vee-context-p0/'
      await page.goto(origin + '/#dang-ky')
      await page.getByLabel('Tên hiển thị').fill('Vee Context')
      await page.getByLabel('Tên đăng nhập', { exact: true }).fill('vee-context-ui')
      await page.getByLabel('Mật khẩu', { exact: true }).fill('test-password-only')
      await page.getByLabel('Nhập lại mật khẩu').fill('test-password-only')
      await button('Đăng ký').click()
      await page.locator('#case-01').click()
      await button('Đã xem hạn lưu, gửi mẫu').click()
      await page.getByRole('region', { name: 'Kết quả kỹ thuật' }).getByText('79%', { exact: true }).waitFor()
      await page.getByLabel('Chủ đề cần xác minh').selectOption('SCREEN')
      await key('Bắt đầu cùng Vee')
      await key('Diễn đạt bằng lời của bạn')
      await box.fill('Ho bao minh share man hinh')
      await box.press('Enter')
      assert.equal(writes.length, 0)
      await key('Xem đề xuất')
      await button('Xác nhận thay đổi').waitFor()
      await fit()
      assert.equal(writes.length, 0)
      await key('Hủy nháp')
      await draft.waitFor({ state: 'detached' })
      assert.equal(writes.length, 0)
      const long = 'Họ bảo mình chia sẻ màn hình' + ' để được hỗ trợ'.repeat(28) + '.'
      await propose(long)
      await button('Xác nhận thay đổi').waitFor()
      assert.equal(await draft.locator('mark').textContent(), long)
      await fitWithLargeType()
      await key('Hủy nháp')
      await draft.waitFor({ state: 'detached' })
      assert.equal(writes.length, 0)
      await propose('OTP là 012345')
      await draft.getByText(/thông tin riêng tư/).waitFor()
      assert.ok(!(await draft.textContent()).includes('012345'))
      await key('Trở lại hồ sơ')
      await propose('Họ yêu cầu mình chia sẻ màn hình')
      await key('Xác nhận thay đổi')
      await memory.getByText('Có', { exact: true }).waitFor()
      assert.deepEqual(writes[0].selections, ['YES'])
      assert.ok(writes[0].binding && !('text' in writes[0]))
      await page.getByText('Tự bổ sung ngữ cảnh', { exact: true }).click()
      await key('Cập nhật tiến độ chia sẻ màn hình')
      const progress = page.getByRole('radio', { name: 'Đã thực hiện xong', exact: true })
      await progress.focus()
      await page.keyboard.press('Space')
      await key('Xem trước thay đổi')
      await key('Xác nhận thay đổi')
      const done = memory.getByText('Đã thực hiện xong', { exact: true })
      await done.waitFor()
      await fit()
      await memory.screenshot({ path: shots + 'memory-360.png' })
      await propose('À nhầm, mình mới mở app, chưa bấm chia sẻ.')
      await draft.getByText(/Chưa đủ rõ/).waitFor()
      assert.equal(await button('Xác nhận thay đổi').count(), 0)
      await key('Chọn · Tiến độ chia sẻ màn hình')
      await progress.waitFor()
      assert.equal(await page.locator('.vee-v2-form input:checked').count(), 0)
      assert.ok(await button('Xem trước thay đổi').isDisabled())
      await key('Hủy nháp')
      await propose('Vậy giờ sao?')
      await draft.waitFor({ state: 'detached' })
      await done.waitFor()
      assert.equal(writes.length, 3)

      const remove = 'Rút Tiến độ chia sẻ màn hình'
      const edit = 'Sửa Tiến độ chia sẻ màn hình'
      await key(remove)
      await draft.getByText(/không thể mở lại/).waitFor()
      assert.ok(await draft.getByText('Vẫn giữ').isVisible())
      assert.ok(await button('Chốt hướng dẫn').isDisabled())
      assert.ok(await button('Dừng hỏi').isEnabled())
      assert.equal(await page.locator('#vee-knowledge-heading').count(), 0)
      await fit()
      await draft.screenshot({ path: shots + 'withdraw-360.png' })
      await fitWithLargeType()
      await key('Hủy nháp')
      await done.waitFor()
      assert.equal(writes.length, 3)
      await key('Rút Yêu cầu chia sẻ màn hình')
      await draft.getByText('Sẽ mất căn cứ').waitFor()
      await fit()
      await draft.screenshot({ path: shots + 'dependent-360.png' })
      await key('Hủy nháp')

      // Hold a genuine response until after cancellation. It must not restore a draft.
      const ready = Promise.withResolvers()
      const release = Promise.withResolvers()
      const finished = Promise.withResolvers()
      await page.route(
        '**/context-preview',
        async (route) => {
          try {
            const response = await route.fetch()
            ready.resolve(response.status())
            await release.promise
            await route.fulfill({ response })
          } finally {
            finished.resolve()
          }
        },
        { times: 1 },
      )
      await key(remove)
      assert.equal(await ready.promise, 200)
      await key('Hủy nháp')
      release.resolve()
      await finished.promise
      await done.waitFor()
      assert.equal(await draft.count(), 0)
      const second = await profile.newPage()
      await second.goto(page.url())
      await key(remove, second)
      await button('Xác nhận rút', second).waitFor()
      await key(edit)
      await page.getByRole('radio', { name: 'Tôi chưa bắt đầu chuẩn bị', exact: true }).check()
      await key('Xem trước thay đổi')
      await button('Xác nhận thay đổi').waitFor()
      await page.setViewportSize({ width: 1280, height: 840 })
      await fit()
      await draft.screenshot({ path: shots + 'replace-1280.png' })
      await fitWithLargeType()
      await page.setViewportSize({ width: 640, height: 420 })
      await fit()
      await page.setViewportSize({ width: 1280, height: 840 })
      await key('Xác nhận thay đổi')
      await memory.getByText('Chưa bắt đầu chuẩn bị', { exact: true }).waitFor()
      const stale = second.waitForResponse(
        (r) => r.url().endsWith('/commands') && r.request().method() === 'POST',
      )
      await key('Xác nhận rút', second)
      assert.equal((await stale).status(), 409)
      await second.locator('.vee-memory').getByText('Chưa bắt đầu chuẩn bị', { exact: true }).waitFor()
      assert.equal(await second.locator('.vee-draft').count(), 0)
      await second.close()
      await key(remove)
      await key('Xác nhận rút')
      await memory.getByText(/Chưa có thông tin về tiến độ/).waitFor()
      await key('Chốt hướng dẫn')
      await button('Mở lại để chỉnh sửa').waitFor()
      assert.equal(await button(remove).count(), 0)
      await key('Mở lại để chỉnh sửa')
      await memory.getByText(/Chưa có thông tin về tiến độ/).waitFor()
      await key('Diễn đạt bằng lời của bạn')
      await box.fill('Mình đã thử liên hệ')
      await profile.clearCookies()
      await page.evaluate(() => window.dispatchEvent(new Event('focus')))
      // A lost login (401) clears the entire workspace. A lost case (404) is a different view.
      await page.getByLabel('Tên đăng nhập', { exact: true }).waitFor()
      assert.equal(await page.locator('.vee-v2-decision, #vee-knowledge-heading').count(), 0)
      assert.equal(await page.locator('.vee-draft, .vee-memory').count(), 0)
      assert.deepEqual(errors, [])
    } finally {
      await browser.close()
    }
  })
}
