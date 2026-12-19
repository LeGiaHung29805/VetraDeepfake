import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'
import { localHttps } from './dev/local-https.mjs'

export default defineConfig(({ command, mode }) => {
  const local =
    command === 'serve' && mode === 'local-backend'
      ? localHttps({ ...process.env, ...loadEnv(mode, '..', 'VETRA_DEV_') }, process.cwd())
      : undefined
  return {
    plugins: [react(), ...(local ? [local.plugin] : [])],
    envDir: '..',
    ...(local ? { cacheDir: `.vite-local/${local.server.port}` } : {}),
    server: local?.server ?? { host: '127.0.0.1', port: 5173, strictPort: true },
  }
})
