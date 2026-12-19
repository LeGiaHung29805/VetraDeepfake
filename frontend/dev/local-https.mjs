import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import { Agent } from 'node:https'
import { X509Certificate } from 'node:crypto'
import { createSecureContext } from 'node:tls'
import { isIP } from 'node:net'

export function loopbackOrigin(value) {
  const url = new URL(value)
  if (
    url.protocol !== 'https:' ||
    !['localhost', '127.0.0.1'].includes(url.hostname) ||
    url.username ||
    url.password ||
    url.pathname !== '/' ||
    url.search ||
    url.hash ||
    url.port === '0'
  )
    throw new Error('Expected an HTTPS loopback origin')
  return url
}

export function localHttps(env, root) {
  const web = loopbackOrigin(env.VETRA_DEV_WEB_ORIGIN || 'https://localhost:5173')
  const api = loopbackOrigin(env.VETRA_DEV_API_ORIGIN || 'https://localhost:8445')
  if ((web.port || '443') === (api.port || '443'))
    throw new Error('Vite and the API must use separate ports')
  const folder = path.join(env.LOCALAPPDATA || os.homedir(), 'VetraDeepfake/postgres')
  // Server-only variables: private key bytes never enter the client bundle or .env VITE_*.
  const cert = fs.readFileSync(env.VETRA_DEV_CERT || path.join(folder, 'localhost.crt'))
  const key = fs.readFileSync(env.VETRA_DEV_KEY || path.join(folder, 'localhost.key'))
  const certificate = new X509Certificate(cert)
  if (
    Date.now() < Date.parse(certificate.validFrom) ||
    Date.now() >= Date.parse(certificate.validTo)
  )
    throw new Error('The existing development certificate is not currently valid')
  for (const url of [web, api]) {
    const host = url.hostname.replace(/^\[|\]$/g, '')
    if (!(isIP(host) ? certificate.checkIP(host) : certificate.checkHost(host)))
      throw new Error('The existing certificate does not cover the configured loopback host')
  }
  createSecureContext({ cert, key, minVersion: 'TLSv1.2' })
  // Explicit trust for this proxy only, with certificate chain AND hostname verification.
  const agent = new Agent({ ca: cert, rejectUnauthorized: true, minVersion: 'TLSv1.2' })
  const proxy = () => ({ target: api.origin, changeOrigin: false, secure: true, agent })
  const dependencies = path.join(root, 'node_modules')
  return {
    plugin: {
      name: 'vetra-local-backend',
      transformIndexHtml: () => [
        { tag: 'meta', attrs: { name: 'vetra-web', content: '1' }, injectTo: 'head' },
      ],
      closeBundle: () => agent.destroy(),
    },
    server: {
      host: '127.0.0.1',
      port: Number(web.port || 443),
      strictPort: true,
      origin: web.origin,
      https: { cert, key, minVersion: 'TLSv1.2' },
      proxy: { '/api': proxy(), '/web/api': proxy() },
      fs: {
        allow: [root, ...(fs.existsSync(dependencies) ? [fs.realpathSync(dependencies)] : [])],
      },
    },
  }
}
