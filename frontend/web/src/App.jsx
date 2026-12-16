import React, { useEffect } from 'react'
import { BrowserRouter, useLocation } from 'react-router-dom'
import useAuthStore from './store/authStore'
import AppRoutes from './routes/AppRoutes'
import { ToastContainer } from './components/ui/Toast'
import CivicWatermarkBackground from './components/ui/CivicWatermarkBackground'
import './styles/global.css'

const homeTitle = document.title
const canonical = document.querySelector('link[rel="canonical"]')
const preview = Boolean(document.querySelector('meta[name="robots"]'))

function PageMetadata() {
  const { pathname } = useLocation()
  useEffect(() => {
    const home = pathname === '/'
    const label = pathname.split('/').filter(Boolean).map(part => part.replaceAll('-', ' ')).join(' / ')
    document.title = home ? homeTitle : label + ' | CivicSetu'
    if (canonical) {
      if (home) document.head.append(canonical)
      else canonical.remove()
    }
    if (!home && !preview) {
      const tag = document.createElement('meta')
      tag.name = 'robots'
      tag.content = 'noindex, nofollow'
      document.head.append(tag)
      return () => tag.remove()
    }
  }, [pathname])
  return null
}

class RouteBoundary extends React.Component {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  render() {
    if (!this.state.failed) return this.props.children
    return <main role="alert"><h1>Could not open this page</h1>
      <button onClick={() => window.location.reload()}>Try again</button> <a href="/">Return home</a>
    </main>
  }
}

export default function App() {
  const { checkAuth } = useAuthStore()

  useEffect(() => {
    checkAuth()
  }, [checkAuth])

  return (
    <BrowserRouter>
      <CivicWatermarkBackground />
      <PageMetadata />
      <RouteBoundary><AppRoutes /></RouteBoundary>
      <ToastContainer />
    </BrowserRouter>
  )
}
