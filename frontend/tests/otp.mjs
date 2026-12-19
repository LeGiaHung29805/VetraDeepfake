// Preserve strict server TOTP verification; avoid entering a code at its expiry boundary.
export async function fillOtp(page, codes) {
  const remaining = 30000 - (Date.now() % 30000)
  if (remaining < 4000) await new Promise((resolve) => setTimeout(resolve, remaining + 100))
  const code = codes[Math.floor(Date.now() / 30000)]
  if (!code) throw new Error('No test TOTP available for the current window')
  await page.getByLabel('Mã xác thực', { exact: true }).fill(code)
}
