import { useEffect, useState, type ComponentType } from 'react'
import { Layout } from './components/Layout'
import { Breaks } from './pages/Breaks'
import { Customers } from './pages/Customers'
import { Method } from './pages/Method'
import { Overview } from './pages/Overview'
import { Recommendation } from './pages/Recommendation'

const PAGES: { id: string; label: string; data: string; Page: ComponentType<{ data: any }> }[] = [
  { id: 'overview', label: 'Overview', data: 'overview', Page: Overview },
  { id: 'where-it-breaks', label: 'Where it breaks', data: 'breaks', Page: Breaks },
  { id: 'customers', label: 'Does it hurt customers?', data: 'customers', Page: Customers },
  { id: 'recommendation', label: 'Recommendation', data: 'recommendation', Page: Recommendation },
  { id: 'method', label: 'Method & data', data: 'method', Page: Method },
]

const pageFromUrl = () => PAGES.find((p) => `#/${p.id}` === window.location.hash) ?? PAGES[0]

export function App() {
  const [page, setPage] = useState(pageFromUrl)
  const [data, setData] = useState<Record<string, unknown>>({})
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    const onChange = () => { setPage(pageFromUrl()); window.scrollTo(0, 0) }
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])

  useEffect(() => {
    document.title = `${page.label} | WeakLink: Root-Cause Analytics for E-Commerce Deliveries`
    setFailed(false)
    fetch(`./data/${page.data}.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((json) => setData((old) => ({ ...old, [page.data]: json })))
      .catch(() => setFailed(true))
  }, [page])

  const current = data[page.data]
  return (
    <Layout pages={PAGES} current={page.id}>
      {current ? <page.Page data={current} />
        : failed ? <p>The data for this page did not load. Reload the page to try again.</p>
          : <p>Loading…</p>}
    </Layout>
  )
}
