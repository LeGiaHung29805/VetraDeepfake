import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { chromium } from 'playwright'

const origin = process.argv[2] ?? 'https://localhost:8446'
const output = path.resolve('../artifacts/vee-explain')
fs.mkdirSync(output, { recursive: true })
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })

try {
  const context = await browser.newContext({
    ignoreHTTPSErrors: true,
    reducedMotion: 'reduce',
    viewport: { width: 1280, height: 900 },
  })
  const page = await context.newPage()
  const errors = []
  page.on('pageerror', (error) => errors.push(error.message))
  page.setDefaultTimeout(20000)
  const button = (name) => page.getByRole('button', { name, exact: true })
  const advice = page.getByRole('region', { name: 'Hướng dẫn xác minh' })
  const technical = page.getByRole('region', { name: 'Kết quả kỹ thuật' })
  const explanation = page.getByRole('region', { name: 'Vì sao Vee đề nghị xác minh?' })
  const metrics = []

  await page.goto(origin + '/#dang-ky')
  const password = randomUUID() + '!'
  await page.getByLabel('Tên hiển thị').fill('Vee EXPLAIN mẫu')
  await page.getByLabel('Tên đăng nhập', { exact: true }).fill('explain-' + randomUUID().slice(0, 10))
  await page.getByLabel('Mật khẩu', { exact: true }).fill(password)
  await page.getByLabel('Nhập lại mật khẩu').fill(password)
  await button('Đăng ký').click()

  const cases = [
    ['SUCCESS', null, '01-thanh-cong.png'],
    ['BAD_GROUNDING', 'Lời giải thích không khớp căn cứ. Vee giữ hướng dẫn hiện tại.', '02-sai-can-cu.png'],
    ['TIMEOUT', 'Đã hết thời gian chờ giải thích thêm. Vee giữ hướng dẫn hiện tại.', '03-timeout.png'],
  ]
  for (const [scenario, message, image] of cases) {
    await page.goto(origin + '/#mau')
    await page.locator('#case-01').click()
    await button('Đã xem hạn lưu, gửi mẫu').click()
    await technical.getByText('79%', { exact: true }).waitFor()
    await page.getByLabel('Chủ đề cần xác minh').selectOption('PAYMENT')
    await button('Bắt đầu cùng Vee').click()
    const question = page.getByRole('group', { name: 'Bạn đã kiểm tra yêu cầu này qua kênh khác đến đâu?' })
    await question.getByRole('radio', { name: 'Đã liên hệ qua kênh quen thuộc và họ xác nhận', exact: true }).check()
    await button('Gửi câu trả lời').click()
    await page.getByLabel('Giải thích thêm khi chốt', { exact: true }).check()
    await page.getByRole('combobox', { name: /Ca thử EXPLAIN/ }).selectOption(scenario)
    const began = performance.now()
    await button('Chốt hướng dẫn').click()
    await advice.getByText('Cần xác minh', { exact: true }).waitFor()
    await advice.getByText('Đã chốt hướng dẫn.', { exact: true }).waitFor()
    if (message) {
      await advice.getByText(message, { exact: true }).waitFor()
      assert.equal(await explanation.count(), 0)
    } else {
      await explanation.getByText('Trong video có lời nhờ thanh toán.', { exact: true }).waitFor()
      await explanation.getByText('Bạn cho biết đã liên hệ qua kênh quen thuộc và nhận được xác nhận.', { exact: true }).waitFor()
    }
    const elapsedMs = Math.round(performance.now() - began)
    const inspect = async () => {
      const request = page.url().split('/').at(-1)
      const response = await context.request.get(origin + '/web/api/v1/deepfake/vee/v2/sessions/' + request)
      assert.equal(response.status(), 200)
      const view = await response.json()
      assert.equal(view.decision.rule, 'R06')
      assert.equal(view.technical.result.p1, 0.79)
      assert.equal(view.state, 'FINALIZED')
      return view
    }
    const initial = await inspect()
    await advice.screenshot({ path: path.join(output, image) })
    metrics.push({ scenario, status: initial.explanation.status, reason: initial.explanation.reason, elapsedMs })
    if (scenario === 'SUCCESS') {
      await page.reload()
      await explanation.waitFor()
      await button('Rút căn cứ giải thích').click()
      await advice.getByText('Căn cứ giải thích đã được thu hồi. Vee giữ hướng dẫn hiện tại.', { exact: true }).waitFor()
      assert.equal(await explanation.count(), 0)
      await page.reload()
      await advice.getByText('Căn cứ giải thích đã được thu hồi. Vee giữ hướng dẫn hiện tại.', { exact: true }).waitFor()
      const withdrawn = await inspect()
      assert.equal(withdrawn.explanation.reason, 'SOURCE_REVOKED')
      assert.deepEqual(withdrawn.decision, initial.decision)
      assert.deepEqual(withdrawn.technical, initial.technical)
      await advice.screenshot({ path: path.join(output, '04-thu-hoi.png') })
      metrics.push({ scenario: 'WITHDRAW', status: withdrawn.explanation.status, reason: withdrawn.explanation.reason })
    }
  }
  assert.deepEqual(errors, [])
  fs.writeFileSync(path.join(output, 'ket-qua.json'), JSON.stringify(metrics, null, 2) + '\n')
  console.log(JSON.stringify(metrics))
} finally {
  await browser.close()
}
