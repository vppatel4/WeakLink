import type { ReactNode } from 'react'
import css from './Layout.module.css'

export const REPO = 'https://github.com/vppatel4/WeakLink'

export type PageLink = { id: string; label: string }

export function Layout({ pages, current, children }: { pages: PageLink[]; current: string; children: ReactNode }) {
  return (
    <>
      <div className={css.blobs} aria-hidden="true"><span /><span /><span /></div>
      <a className={css.skip} href="#main" onClick={(e) => { e.preventDefault(); document.getElementById('main')?.focus() }}>
        Skip to content
      </a>
      <header className={css.header}>
        <a className={css.wordmark} href="#/overview" aria-label="WeakLink home">Weak<i>Link</i></a>
        <nav className={css.nav} aria-label="Pages">
          {pages.map((p) => (
            <a key={p.id} href={`#/${p.id}`} aria-current={p.id === current ? 'page' : undefined}>{p.label}</a>
          ))}
        </nav>
      </header>
      <main id="main" tabIndex={-1} className={css.main}>{children}</main>
      <footer className={css.footer}>
        <p>
          Built by Vidhi Patel. Data: <a href="https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce">Brazilian
          E-Commerce Public Dataset by Olist</a>, CC BY-NC-SA 4.0. <a href={REPO}>Code on GitHub</a>.
        </p>
      </footer>
    </>
  )
}
