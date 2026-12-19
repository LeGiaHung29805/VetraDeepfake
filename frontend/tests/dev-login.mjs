// Explicit live-profile smoke test. Credentials arrive on stdin and are never logged.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { randomUUID } from 'node:crypto'
import https from 'node:https'
import os from 'node:os'
import { chromium } from 'playwright'
import { loopbackOrigin } from '../dev/local-https.mjs'

const origin = loopbackOrigin(process.argv[2]).origin
const { accounts } = JSON.parse(fs.readFileSync(0, 'utf8'))
const screenshots = process.env.VETRA_DEV_SCREENSHOTS
if (screenshots) fs.mkdirSync(screenshots, { recursive: true })
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
const results = []
let stage = 'startup'
try {
  for (const role of ['editor', 'reviewer', 'publisher']) {
    stage = role + ':login'
    const context = await browser.newContext({
      ignoreHTTPSErrors: false,
      viewport: { width: 1440, height: 1000 },
    })
    const page = await context.newPage()
    const call = (url, method = 'GET', headers = {}) =>
      page.evaluate(
        async ({ url, method, headers }) => {
          const response = await fetch(url, {
            method,
            credentials: 'same-origin',
            headers,
            ...(method === 'GET' ? {} : { body: '{}' }),
          })
          const text = await response.text()
          return { status: response.status, body: text ? JSON.parse(text) : null }
        },
        { url, method, headers },
      )
    page.setDefaultTimeout(25000)
    page.setDefaultNavigationTimeout(60000)
    const errors = []
    const assets = []
    const sockets = []
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('response', (r) => {
      if (r.status() >= 400 && !new URL(r.url()).pathname.includes('/api/')) assets.push(r.status())
    })
    page.on('websocket', (ws) => sockets.push(ws.url()))
    try {
      await page.goto(origin + '/staff/#tri-thuc')
      assert.equal(await page.locator('meta[name="vetra-web"]').count(), 1)
      await page
        .getByRole('heading', { name: 'Đăng nhập quản trị tri thức', exact: true })
        .waitFor()
      const account = accounts[role]
      await page.getByLabel('Tên đăng nhập', { exact: true }).fill(account.login.handle)
      await page.getByLabel('Mật khẩu', { exact: true }).fill(account.login.password)
      await page
        .getByLabel('Mã xác thực', { exact: true })
        .fill(account.codes[Math.floor(Date.now() / 30000)])
      await page.getByRole('button', { name: 'Đăng nhập', exact: true }).click()
      await page.getByRole('heading', { name: 'Quản trị tri thức', exact: true }).waitFor()
      await page.locator('[aria-busy="false"]').waitFor()
      stage = role + ':permissions'
      const me = await call('/api/v1/admin/auth/me')
      assert.equal(me.status, 200)
      const profile = me.body
      assert.deepEqual(profile.capabilities, [role])
      const cookie = (await context.cookies()).find((c) => c.name === '__Host-vetra-staff')
      assert(cookie?.secure && cookie.httpOnly && cookie.sameSite === 'Strict')
      assert.equal(cookie.path, '/')
      assert.equal(cookie.domain, 'localhost')
      const workspace = await call('/web/api/v1/admin/knowledge/workspace')
      assert.equal(workspace.status, 200)
      assert.equal(
        (await call('/web/api/v1/admin/knowledge/proposals')).status,
        role === 'reviewer' ? 200 : 403,
      )
      assert.equal(
        (await call('/web/api/v1/admin/knowledge/releases')).status,
        role === 'publisher' ? 200 : 403,
      )
      const logout = (headers) =>
        call('/api/v1/admin/auth/logout', 'POST', {
          'Content-Type': 'application/json',
          'Idempotency-Key': randomUUID(),
          ...headers,
        })
      assert.equal((await logout({})).status, 403)
      const wrongOrigin = await new Promise((resolve, reject) => {
        const certPath =
          process.env.VETRA_DEV_CERT ||
          path.join(
            process.env.LOCALAPPDATA || os.homedir(),
            'VetraDeepfake/postgres/localhost.crt',
          )
        const request = https.request(
          origin + '/api/v1/admin/auth/logout',
          {
            method: 'POST',
            ca: fs.readFileSync(certPath),
            rejectUnauthorized: true,
            headers: {
              'Content-Type': 'application/json',
              'Idempotency-Key': randomUUID(),
              Origin: 'https://invalid.example',
              'X-CSRF-Token': profile.csrf_token,
              Cookie: cookie.name + '=' + cookie.value,
            },
            timeout: 10000,
          },
          (response) => {
            response.resume()
            resolve(response.statusCode)
          },
        )
        request.on('timeout', () => request.destroy(new Error('timeout')))
        request.on('error', (error) =>
          reject(new Error('Strict TLS origin check failed: ' + error.code)),
        )
        request.end('{}')
      })
      assert.equal(wrongOrigin, 403)
      stage = role + ':logout'
      if (screenshots)
        await page.screenshot({ path: path.join(screenshots, role + '-1440.png'), fullPage: true })
      await page.getByRole('button', { name: 'Đăng xuất', exact: true }).click()
      await page
        .getByRole('heading', { name: 'Đăng nhập quản trị tri thức', exact: true })
        .waitFor()
      await context.addCookies([cookie])
      assert.equal((await call('/api/v1/admin/auth/me')).status, 401)
      await context.clearCookies()
      stage = role + ':layout'
      for (const width of [360, 768, 1440]) {
        await page.setViewportSize({ width, height: 1000 })
        assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
        if (screenshots && role === 'editor')
          await page.screenshot({
            path: path.join(screenshots, 'login-' + width + '.png'),
            fullPage: true,
          })
      }
      assert.deepEqual(errors, [])
      assert.deepEqual(assets, [])
      assert(sockets.some((url) => url.startsWith(origin.replace('https:', 'wss:'))))
      results.push({
        role,
        login: 200,
        workspace: 200,
        permissions: 'PASS',
        secure_cookie: 'PASS',
        csrf_origin: 'PASS',
        logout_revoked: 401,
        tls: 'verified',
        hmr: 'wss',
      })
    } finally {
      // Revoke a session even if a later assertion fails; never log cookie/token values.
      try {
        const current = await call('/api/v1/admin/auth/me')
        if (current.status === 200)
          await call('/api/v1/admin/auth/logout', 'POST', {
            'Content-Type': 'application/json',
            'Idempotency-Key': randomUUID(),
            'X-CSRF-Token': current.body.csrf_token,
          })
      } catch {
        /* A closed page has no usable browser session. */
      }
      await context.close()
    }
  }
  console.log(JSON.stringify({ origin, accounts: results }, null, 2))
} catch (error) {
  // Automation exceptions may contain input values/headers; print only a safe stage/name.
  console.error('Local HTTPS sign-in smoke failed at ' + stage + ' (' + error.name + ')')
  process.exitCode = 1
} finally {
  await browser.close()
}
