import type { ReactNode } from 'react'
import css from './ui.module.css'

export function Intro({ title, children }: { title: string; children: ReactNode }) {
  return <div className={css.intro}><h1>{title}</h1><p>{children}</p></div>
}

/** Frosted glass panel. Every chart ends with a short "So what?" line. */
export function Panel({ title, note, soWhat, className = '', children }: {
  title?: string; note?: string; soWhat?: ReactNode; className?: string; children: ReactNode
}) {
  return (
    <section className={`${css.panel} ${className}`}>
      {title && <h2>{title}</h2>}
      {note && <p className={css.note}>{note}</p>}
      {children}
      {soWhat && <p className={css.soWhat}><b>So what?</b>{soWhat}</p>}
    </section>
  )
}

/** Raised clay tile for one number. */
export function Tile({ value, label }: { value: string; label: string }) {
  return <div className={css.tile}><strong>{value}</strong><span>{label}</span></div>
}

export function ButtonLink({ href, children }: { href: string; children: ReactNode }) {
  return <a className={css.button} href={href}>{children}</a>
}

type Cell = string | number
export function DataTable({ head, rows, numeric = [] }: { head: string[]; rows: Cell[][]; numeric?: number[] }) {
  const cls = (i: number) => (numeric.includes(i) ? css.num : undefined)
  return (
    <div className={css.scroll} tabIndex={0} role="region" aria-label={`Table: ${head.join(', ')}`}>
      <table className={css.table}>
        <thead><tr>{head.map((h, i) => <th key={h} scope="col" className={cls(i)}>{h}</th>)}</tr></thead>
        <tbody>{rows.map((r, y) => <tr key={y}>{r.map((c, i) => <td key={i} className={cls(i)}>{c}</td>)}</tr>)}</tbody>
      </table>
    </div>
  )
}

/** The numbers behind a chart, for anyone who cannot read the chart itself. */
export function Numbers(props: { head: string[]; rows: Cell[][]; numeric?: number[] }) {
  return <details className={css.details}><summary>See the numbers</summary><DataTable {...props} /></details>
}
