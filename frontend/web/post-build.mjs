/**
 * post-build.mjs
 * Copies the React build output into the Django backend's template and static folders
 * (backend/templates and backend/static), so Django serves the website on the same origin.
 * Preserves Vite paths under /static/react/assets/.
 */
import { copyFileSync, mkdirSync, readdirSync, rmSync, existsSync } from 'fs'
import { join, dirname } from 'path'
import { fileURLToPath } from 'url'

const __dirname = dirname(fileURLToPath(import.meta.url))
const DIST = join(__dirname, 'dist-django')
const BACKEND = join(__dirname, '..', '..', 'backend')
const DJANGO_TEMPLATES = join(BACKEND, 'templates')
const DJANGO_STATIC = join(BACKEND, 'static')
const DJANGO_STATIC_REACT = join(DJANGO_STATIC, 'react')

if (!existsSync(join(BACKEND, 'manage.py'))) {
  console.error(`❌ Django backend not found at ${BACKEND}`)
  process.exit(1)
}

// 1. Clear and copy assets → backend/static/react/
if (existsSync(DJANGO_STATIC_REACT)) {
  rmSync(DJANGO_STATIC_REACT, { recursive: true })
}
const deployedAssets = join(DJANGO_STATIC_REACT, 'assets')
mkdirSync(deployedAssets, { recursive: true })

const assetsDir = join(DIST, 'assets')
if (existsSync(assetsDir)) {
  readdirSync(assetsDir).forEach(file => {
    copyFileSync(join(assetsDir, file), join(deployedAssets, file))
    console.log(`✅ Copied assets/${file} → backend/static/react/assets/${file}`)
  })
}

// 1b. Copy public assets directly into backend/static/
const publicDir = join(__dirname, 'public')
if (existsSync(publicDir)) {
  readdirSync(publicDir).forEach(file => {
    const srcFile = join(publicDir, file)
    if (existsSync(srcFile) && !file.startsWith('.')) {
      copyFileSync(srcFile, join(DJANGO_STATIC, file))
      const staticImgDir = join(DJANGO_STATIC, 'images')
      if (existsSync(staticImgDir) && (file.endsWith('.png') || file.endsWith('.jpg') || file.endsWith('.ico') || file.endsWith('.svg') || file.endsWith('.webp'))) {
        copyFileSync(srcFile, join(staticImgDir, file))
      }
    }
  })
  console.log('✅ Copied public assets → backend/static/ & backend/static/images/')
}

// Keep the entry points, lazy chunks and module preloads under the same base.
mkdirSync(DJANGO_TEMPLATES, { recursive: true })
copyFileSync(join(DIST, 'index.html'), join(DJANGO_TEMPLATES, 'index.html'))
console.log('✅ Copied index.html → backend/templates/index.html')

console.log('\n🚀 Django is now serving the React SPA at http://127.0.0.1:8000/')
console.log('   Run (in backend/): python manage.py collectstatic --noinput (for production)\n')
