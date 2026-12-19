import assert from 'node:assert/strict'
import { test, before, after } from 'node:test'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import https from 'node:https'
import { execFileSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { loadConfigFromFile } from 'vite'
import { localHttps, loopbackOrigin } from '../dev/local-https.mjs'

const root = fileURLToPath(new URL('..', import.meta.url))
const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'vetra-https-test-'))
const env = {
  VETRA_DEV_CERT: path.join(temporary, 'localhost.crt'),
  VETRA_DEV_KEY: path.join(temporary, 'localhost.key'),
}
before(() => {
  // Disposable test fixture only. Runtime development mode never creates certificates.
  execFileSync(
    process.env.VETRA_TEST_PYTHON || 'python',
    [
      '-c',
      'from pathlib import Path; import sys; from backend.serve import certificate; certificate(Path(sys.argv[1]))',
      temporary,
    ],
    { cwd: path.dirname(root), stdio: 'pipe' },
  )
})
after(() => fs.rmSync(temporary, { recursive: true, force: true }))

test('requires HTTPS loopback origins and separate ports', () => {
  for (const value of [
    'http://localhost:5173',
    'https://0.0.0.0:5173',
    'https://example.com',
    'https://localhost.evil.test',
    'https://user:pass@localhost:5173',
    'https://localhost:5173/path',
    'https://localhost:5173/?x=1',
    'https://localhost:5173/#x',
    'https://localhost:0',
  ])
    assert.throws(() => loopbackOrigin(value), undefined, value)
  assert.throws(() => localHttps({ ...env, VETRA_DEV_API_ORIGIN: 'https://localhost:5173' }, root))
})

test('missing files fail without creating replacements', () => {
  const missing = path.join(temporary, 'missing.crt')
  assert.throws(() => localHttps({ ...env, VETRA_DEV_CERT: missing }, root))
  assert.equal(fs.existsSync(missing), false)
})

test('production build and default offline Vite do not enable the profile', async () => {
  for (const [command, mode] of [
    ['build', 'production'],
    ['serve', 'development'],
  ]) {
    const loaded = await loadConfigFromFile(
      { command, mode },
      path.join(root, 'vite.config.ts'),
      root,
    )
    assert.equal(loaded.config.server.https, undefined)
    assert.equal(loaded.config.server.proxy, undefined)
    assert(!loaded.config.plugins.some((p) => p.name === 'vetra-local-backend'))
  }
})

test('profile injects hosted UI and preserves Origin, Secure cookies and TLS verification', async () => {
  const config = localHttps(env, root)
  assert.equal(config.server.host, '127.0.0.1')
  assert.equal(config.server.port, 5173)
  assert.equal(config.server.strictPort, true)
  assert.equal(config.plugin.transformIndexHtml()[0].attrs.name, 'vetra-web')
  for (const proxy of Object.values(config.server.proxy)) {
    assert.equal(proxy.secure, true)
    assert.equal(proxy.changeOrigin, false)
    assert.equal(proxy.agent.options.rejectUnauthorized, true)
    assert.equal(proxy.cookieDomainRewrite, undefined)
    assert.equal(proxy.cookiePathRewrite, undefined)
    assert.equal(proxy.headers, undefined)
  }
  const agent = config.server.proxy['/api'].agent
  const server = https.createServer(
    { cert: fs.readFileSync(env.VETRA_DEV_CERT), key: fs.readFileSync(env.VETRA_DEV_KEY) },
    (_, res) => res.end('verified'),
  )
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve))
  const request = (servername, trust = agent) =>
    new Promise((resolve, reject) => {
      https
        .get(
          { hostname: '127.0.0.1', port: server.address().port, servername, agent: trust },
          (res) => {
            let data = ''
            res.on('data', (part) => {
              data += part
            })
            res.on('end', () => resolve(data))
          },
        )
        .on('error', reject)
    })
  try {
    assert.equal(await request('localhost'), 'verified')
    await assert.rejects(request('localhost', false), /self-signed certificate/)
    await assert.rejects(request('untrusted.example'), /Hostname\/IP does not match certificate/)
  } finally {
    agent.destroy()
    await new Promise((resolve) => server.close(resolve))
  }
})
