/** Isolated browser checks for the standalone guide. Does not trigger model calls. */
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'
import { mkdir } from 'node:fs/promises'
import { strict as assert } from 'node:assert'

const { chromium } = createRequire(new URL('../../frontend/package.json', import.meta.url))('playwright')
const output = fileURLToPath(new URL('../../artifacts/vee-v1/ui/', import.meta.url))
await mkdir(output, { recursive: true })
const origin = 'http://127.0.0.1:8791'
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
try {
  for (const width of [360, 768, 1440]) {
    const page = await browser.newPage({ viewport: { width, height: width > 1000 ? 960 : 850 } })
    page.setDefaultTimeout(3500)
    const errors = []
    const network = []
    page.on('pageerror', (e) => errors.push(String(e)))
    await page.route('**/*', async (route) => {
      const req = route.request()
      const url = new URL(req.url())
      network.push(url)
      if (url.origin !== origin || url.search !== '') {
        errors.push('external request or query string')
        await route.abort()
      } else {
        await route.continue()
      }
    })
    const checkLayout = async () => {
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false)
      const clipped = await page.locator('button, p, summary, h1, h2, li, a').evaluateAll((els) =>
        els.filter(el => el.clientWidth && el.scrollWidth > el.clientWidth + 2).length)
      assert.equal(clipped, 0)
    }
    await page.goto(origin)
    await page.locator('#count').getByText('70 hướng dẫn').waitFor()
    assert.equal(await page.locator('#topics details').count(), 12)
    assert.equal(await page.locator('#topics button').count(), 70)
    await checkLayout()
    await page.screenshot({ path: output + 'start-' + width + '.png', fullPage: true })
    for (const [pos, expected] of [[0, 'Điểm thấp'], [1, 'Đã lộ OTP'], [2, 'Được đề nghị']]) {
      await page.locator('.chips button').nth(pos).click()
      await page.locator('.answer h2').filter({ hasText: expected }).waitFor()
      assert.equal(await page.locator('.answer li').count(), 2)
      const refs = await page.locator('.answer a').evaluateAll(els => els.map(el => [el.href, el.rel]))
      assert.ok(refs.length)
      assert.ok(refs.every(([href, rel]) => href.startsWith('https://') && rel.includes('noreferrer')))
      await checkLayout()
    }
    await page.locator('#clear').click()
    assert.equal(await page.locator('#query').inputValue(), '')
    await page.keyboard.type('OTP 33 99 33')
    await page.keyboard.press('Enter')
    await page.getByText('Hãy bỏ thông tin riêng').waitFor()
    await page.locator('#query').fill('<script>alert(1)</script>')
    await page.locator('.primary').click()
    await page.getByText('Hãy bỏ thông tin riêng').waitFor()
    await page.locator('#query').fill('Thời tiết ngày mai có mưa hay nắng?')
    await page.locator('#query').press('Enter')
    await page.locator('#results strong').filter({hasText:'Chưa đủ căn cứ'}).waitFor()
    await page.locator('#modeTrial').click()
    await page.locator('.trace strong').getByText('Đúng nguồn, kịp hạn').waitFor()
    assert.equal(await page.locator('#samples option').count(), 29)
    await checkLayout()
    await page.locator('#samples').selectOption({ index: 2 })
    await page.locator('.trace strong').getByText('Quá hạn 3 giây').waitFor()
    assert.equal(await page.locator('.answer').count(), 0)
    await page.locator('#samples').selectOption({ index: 6 })
    await page.locator('.trace strong').getByText('Dịch vụ tạm gián đoạn').waitFor()
    assert.equal(await page.locator('.answer').count(), 0)
    await page.locator('#samples').selectOption({ index: 17 })
    await page.locator('.trace strong').getByText('Dừng trước khi gọi').waitFor()
    assert.equal(await page.locator('.answer').count(), 0)
    await page.getByText('Gửi video và quyền riêng tư', { exact: true }).click()
    await page.getByRole('button', { name: 'Cấp và rút quyền xem hồ sơ Vetra' }).click()
    await page.locator('.answer h2').filter({ hasText: 'Cấp và rút quyền' }).waitFor()
    await checkLayout()
    await page.screenshot({ path: output + 'answer-' + width + '.png', fullPage: true })
    assert.deepEqual(errors, [])
    console.log(width, 'px', network.length, 'local requests, 0 external, 0 errors')
    await page.close()
  }
} finally {
  await browser.close()
}
