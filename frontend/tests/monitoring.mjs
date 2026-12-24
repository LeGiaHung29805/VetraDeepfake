import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import { fillOtp } from './otp.mjs'

const origin = process.argv[3]
assert.match(origin, /^https:\/\/127\.0\.0\.1:\d+$/)
const { login, codes, model, marker, m01 } = JSON.parse(fs.readFileSync(0, 'utf8'))
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
try {
  const context = await browser.newContext({ ignoreHTTPSErrors: true })
  const page = await context.newPage()
  page.setDefaultTimeout(14000)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', async (r) => {
    if (r.url().includes('/monitoring/') && r.ok()) {
      assert.match(r.headers()['content-type'], /application\/vnd\.vetra\.ops-v[23]\+json/)
      assert.ok(!(await r.text()).includes(marker))
    }
  })
  const button = (name) => page.getByRole('button', { name, exact: true }).click()
  const metric = (key) => page.locator('[data-metric="' + key + '"]')
  await page.goto(origin + '/staff/#van-hanh')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill(login.handle)
  await page.getByLabel('Mật khẩu', { exact: true }).fill(login.password)
  await fillOtp(page, codes)
  await button('Đăng nhập')
  if (m01) {
    await button('Sức khỏe dịch vụ')
    await page.locator('[data-vee="Phiên"]').waitFor()
    assert.equal(await page.locator('[data-vee="Lượt chốt"]').innerText(), '1')
    assert.equal(await metric('finalizations').innerText(), '0')
    const link = page.locator('.ops-case')
    const modal = page.getByRole('dialog')
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: 960 })
      await page.evaluate(() => document.fonts.ready)
      const panel = page.locator('.vee-panel')
      await panel.screenshot({ path: '../artifacts/review-008/m01-overview-' + width + '.png' })
      await panel.locator('summary').click()
      await page.evaluate(() => document.fonts.ready)
      assert.ok(
        await panel.evaluate(
          (el) =>
            el.scrollWidth <= el.clientWidth + 1 &&
            [...el.querySelectorAll('article, dl > div')].every(
              (row) => row.scrollWidth <= row.clientWidth + 1,
            ),
        ),
        'Expanded metrics overflow at ' + width,
      )
      for (const label of ['Chế độ đã quan sát', 'Độ phủ nguồn theo nhóm', 'Độ trễ PAUSE đầu', 'Chi phí EXPLAIN · Chưa đo']) {
        assert.ok((await panel.innerText()).includes(label), label)
      }
      await panel.screenshot({ path: '../artifacts/review-008/m01-expanded-' + width + '.png' })
      await panel.locator('summary').click()
      assert.ok(
        await page.locator('.ops-filters').evaluate((form) => {
          const fields = [...form.querySelectorAll('input, select, button')]
          return (
            fields.every(
              (el) =>
                getComputedStyle(el).fontFamily.includes('Be Vietnam Pro') &&
                el.getBoundingClientRect().height >= 44,
            ) && form.scrollWidth <= form.clientWidth + 1
          )
        }),
        'Filter typography at ' + width,
      )
      await link.focus()
      await page.keyboard.press('Enter')
      await modal.locator('.vee-summary').waitFor()
      const facts = modal.locator('.vee-summary dl > div')
      assert.equal(await facts.count(), 7)
      assert.ok(
        await facts.evaluateAll(
          (rows, mobile) =>
            rows.every((row, i) => {
              const key = row.querySelector('dt').getBoundingClientRect()
              const value = row.querySelector('dd').getBoundingClientRect()
              return (
                (i === 0 ||
                  row.getBoundingClientRect().top >=
                    rows[i - 1].getBoundingClientRect().bottom - 1) &&
                (mobile ? value.top >= key.bottom : value.left >= key.right) &&
                row.scrollWidth <= row.clientWidth + 1
              )
            }),
          width <= 620,
        ),
        'Trace label/value overlap at ' + width,
      )
      const text = await modal.innerText()
      for (const item of [
        'PAUSE',
        'Q01',
        'K06',
        'R01',
        'R13',
        'Gần nhất · v2',
        'Trả cảnh báo PAUSE',
        'RANGE',
        'NA',
        'Đã lưu lệnh chốt',
        'Ngoài phiên',
        'Gửi lại không tạo phiên bản mới',
        'Hoãn đọc thẻ lúc cảnh báo',
      ])
        assert.ok(text.includes(item), item)
      assert.ok(!text.includes('ACT_CONTEXT'))
      assert.ok(
        await page.evaluate(
          () =>
            document.documentElement.scrollWidth <= innerWidth &&
            document.querySelector('dialog[open]').scrollWidth <=
              document.querySelector('dialog[open]').clientWidth + 1,
        ),
      )
      await modal.locator('summary').first().click()
      await modal.locator('summary').first().click()
      await modal.evaluate((el) => (el.scrollTop = 0))
      await modal.screenshot({ path: '../artifacts/review-008/m01-trace-' + width + '.png' })
      // Increase capture height only after checking the real mobile viewport.
      if (width === 360) {
        await page.setViewportSize({ width, height: 1250 })
        await modal.evaluate((el) => (el.scrollTop = 0))
      }
      await modal
        .locator('.vee-summary')
        .screenshot({ path: '../artifacts/review-008/m01-summary-' + width + '.png' })
      if (width === 360) await page.setViewportSize({ width, height: 960 })
      if (width === 1440) {
        // Give the full timeline enough vertical space for the review capture.
        const height = await modal.evaluate((d) => d.scrollHeight)
        await page.setViewportSize({ width, height: Math.ceil(height * 1.4) })
        await modal.screenshot({ path: '../artifacts/review-008/m01-full.png' })
        await page.setViewportSize({ width, height: 960 })
      }
      await page.keyboard.press('Escape')
      await modal.waitFor({ state: 'hidden' })
      assert.ok(await link.evaluate((el) => document.activeElement === el))
    }
    // Exercise summary rendering even if the latest decision isn't in the page of events.
    await page.route('**/monitoring/traces/*', async (route) => {
      const res = await route.fetch()
      const json = await res.json()
      json.truncated = true
      json.events = []
      json.vee.explain = 'OVERDUE'
      await route.fulfill({ response: res, json })
    }, { times: 1 })
    await link.click()
    await modal.getByText('Quá hạn, chưa có kết quả', { exact: true }).waitFor()
    const cut = await modal.locator('.vee-summary').innerText()
    for (const code of ['R13', 'R01', 'Q01', 'K06', 'r0 NA', 'r1 RANGE', 'Gần nhất · v2']) assert.ok(cut.includes(code))
    await page.keyboard.press('Escape')
    await modal.waitFor({ state: 'hidden' })
    // Only the links change when a Vee state is selected.
    const select = page.locator('select[name="vee_state"]')
    for (const state of ['ACTIVE', 'FINALIZED']) {
      await select.selectOption(state)
      const response = page.waitForResponse((r) => r.url().includes('vee_state=' + state) && r.ok())
      await button('Áp dụng bộ lọc')
      await response
      await page.locator('[data-vee="Phiên"]').waitFor()
      assert.equal(await page.locator('[data-vee="Phiên"]').innerText(), '1')
      assert.equal(await link.count(), state === 'ACTIVE' ? 0 : 1)
    }
    // Closing an in-flight trace must keep the late response out of the DOM.
    let pending
    const delayed = new Promise((resolve) => {
      pending = resolve
    })
    await page.route(
      '**/monitoring/traces/*',
      (route) => {
        pending(route)
      },
      { times: 1 },
    )
    await link.click()
    const route = await delayed
    await page.keyboard.press('Escape')
    await modal.waitFor({ state: 'hidden' })
    const completed = page.waitForResponse((r) => r.url().includes('/monitoring/traces/') && r.ok())
    await route.continue()
    await completed
    await page.locator('[aria-busy=false].ops-monitor').waitFor()
    assert.equal(await page.locator('.vee-summary').count(), 0)
    await page.route('**/monitoring/overview?*',
      (route) => route.fulfill({ status: 503, json: { code: 'STORAGE' } }), { times: 1 })
    await button('Cập nhật số đo')
    await page.getByText(/Mất kết nối. Các tổng/).waitFor()
    assert.equal(await link.count(), 0)
    assert.equal(await page.locator('.vee-summary').count(), 0)
    await button('Cập nhật số đo')
    await link.waitFor()
    await page.route('**/monitoring/overview?*', async (route) => {
      if (route.request().headers().accept.includes('ops-v3'))
        return route.fulfill({ status: 406, json: { code: 'NOT_ACCEPTABLE' } })
      return route.continue()
    })
    await button('Cập nhật số đo')
    await page.getByText(/Máy chủ chưa hỗ trợ Vee/).waitFor()
    assert.equal(await page.locator('.vee-panel').count(), 0)
    assert.deepEqual(errors, [])
    console.log('M01 HTTPS operator and fallback passed')
  } else {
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
  }
} finally {
  await browser.close()
}
