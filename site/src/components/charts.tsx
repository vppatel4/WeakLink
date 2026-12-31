import type { ReactNode } from 'react'
import css from './ui.module.css'

export const C = {
  ivory: '#F5EDE3', sand: '#CBB8A0', coral: '#E07A5F', amber: '#F2B134', mocha: '#8C6E5D',
  brick: '#C0473A', gold: '#E8C27A', espresso: '#1E1916', grid: 'rgba(255,244,230,0.10)',
}
export const axis = { tick: { fill: C.sand, fontSize: 12 }, tickLine: false, axisLine: { stroke: C.grid } }
export const valueLabel = { fill: C.ivory, fontSize: 12, fontFamily: 'IBM Plex Mono' }

type Item = { name?: unknown; value?: unknown; payload?: Record<string, unknown> }
/** Dark tooltip. `lines` turns the hovered row into label and value pairs. */
export function Tip({ active, payload, lines }: {
  active?: boolean; payload?: readonly Item[]; lines: (row: any) => [string, ReactNode][]
}) {
  if (!active || !payload?.length) return null
  return (
    <div className={css.tooltip}>
      {lines(payload[0].payload).map(([k, v]) => <div key={k}>{k} <b>{v}</b></div>)}
    </div>
  )
}
