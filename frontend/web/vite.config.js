import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

if (process.env.VERCEL === '1') {
  const api = process.env.VITE_API_URL || ''
  if (!/^https:\/\/[a-z0-9.-]+\/?$/i.test(api)) throw new Error('Set VITE_API_URL to your Render HTTPS origin')
  const apk = process.env.VITE_ANDROID_APK_URL
  if (apk && !/^https:\/\//i.test(apk)) throw new Error('Expected an HTTPS APK download URL')
}

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, './src'),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
      },
      '/media': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
  build: {
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [{ name: 'translations', test: /[\\/]i18n[\\/]locales[\\/]/ }],
        },
      },
    },
    outDir: 'dist',
    assetsDir: 'assets',
    emptyOutDir: true,
  },
})

