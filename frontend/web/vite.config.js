import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

if (process.env.VERCEL === '1') {
  const api = process.env.VITE_API_URL || ''
  if (!/^https:\/\/[a-z0-9.-]+\/?$/i.test(api)) throw new Error('Set VITE_API_URL to your Render HTTPS origin')
  for (const key of ['VITE_TERMS_URL', 'VITE_PRIVACY_URL']) {
    const value = process.env[key]
    if (value && !/^https:\/\/[^/\s@]+(?:\/[^\s]*)?$/i.test(value)) throw new Error('Expected a public HTTPS document URL')
  }
  const apk = process.env.VITE_ANDROID_APK_URL
  if (apk && !/^https:\/\//i.test(apk)) throw new Error('Expected an HTTPS APK download URL')
}

// Only publish the verified production host. Never infer it from a preview URL.
const site = (process.env.VITE_SITE_URL || '').replace(/\/$/, '')
if (site && !/^https:\/\/[a-z0-9.-]+$/i.test(site)) throw new Error('Expected an HTTPS site origin')
const preview = process.env.VERCEL_ENV === 'preview'
const metadata = {
  name: 'civicsetu-metadata',
  transformIndexHtml() {
    if (preview) return [{ tag: 'meta', attrs: { name: 'robots', content: 'noindex, nofollow' } }]
    if (!site) return []
    return [
      { tag: 'link', attrs: { rel: 'canonical', href: site + '/' } },
      { tag: 'meta', attrs: { property: 'og:url', content: site + '/' } },
      { tag: 'meta', attrs: { property: 'og:image', content: site + '/logo-mark.webp' } },
    ]
  },
  generateBundle() {
    if (site && !preview) {
      this.emitFile({ type: 'asset', fileName: 'sitemap.xml',
        source: '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>' + site + '/</loc></url></urlset>' })
    }
  },
}

export default defineConfig({
  plugins: [react(), metadata],
  resolve: {
    alias: {
      '@': path.resolve(import.meta.dirname, './src'),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/readyz': { target: 'http://127.0.0.1:8000', changeOrigin: true },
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

