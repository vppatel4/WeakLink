import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { axis, C, Tip, valueLabel } from '../components/charts'
import { ButtonLink, Intro, Numbers, Panel, Tile } from '../components/ui'
import { int, month, pct, share } from '../format'
import css from './pages.module.css'

export function Overview({ data }: { data: any }) {
  const { summary: s, monthly, peak } = data
  const rows = monthly.map((m: any) => ({ ...m, name: month(m.month), peak: m.late_pct > 10 ? pct(m.late_pct) : '' }))
  const bad = peak.find((p: any) => p.month_type === 'Peak months')
  return (
    <>
      <Intro title="Where late deliveries really come from">
        An online marketplace promises every customer a delivery date. I used {int(s.orders)} real orders from Brazil to
        find where that promise breaks, whether customers notice, and what operations should change.
      </Intro>
      <div className={css.stack}>
        <div className={css.tiles}>
          <Tile value={share(s.on_time_rate)} label="Delivered on time" />
          <Tile value={s.avg_delivery_days.toFixed(1)} label="Average delivery days" />
          <Tile value={s.avg_review_score.toFixed(2)} label="Average review, 1 to 5" />
          <Tile value={`R$ ${(s.gmv / 1e6).toFixed(1)}M`} label="Value of items sold" />
          <Tile value={int(s.orders)} label="Orders placed" />
        </div>
        <div className={css.wide}>
          <Panel title="Lateness comes in bursts" note="Late deliveries as a share of all deliveries, by purchase month. Red bars are above 10%."
            soWhat={`${bad.months} months had ${pct(bad.pct_of_deliveries)} of deliveries but ${pct(bad.pct_of_late_orders)} of late orders. There is no steady trend up or down.`}>
            <ResponsiveContainer width="100%" height={340}>
              <BarChart data={rows} margin={{ top: 20, right: 4, left: -16 }} accessibilityLayer>
                <CartesianGrid stroke={C.grid} vertical={false} />
                <XAxis dataKey="name" {...axis} minTickGap={12} />
                <YAxis {...axis} unit="%" />
                <Tooltip cursor={{ fill: C.grid }} content={<Tip lines={(r) => [['Month', r.name], ['Late', pct(r.late_pct)], ['Late orders', int(r.late_orders)], ['Deliveries', int(r.delivered_orders)]]} />} />
                <Bar dataKey="late_pct" radius={[4, 4, 0, 0]} isAnimationActive={false}>
                  {rows.map((r: any) => <Cell key={r.name} fill={r.peak ? C.brick : C.mocha} />)}
                  <LabelList dataKey="peak" position="top" {...valueLabel} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <Numbers head={['Month', 'Deliveries', 'Late', 'Late rate']} numeric={[1, 2, 3]}
              rows={rows.map((r: any) => [r.name, int(r.delivered_orders), int(r.late_orders), pct(r.late_pct)])} />
          </Panel>
          <Panel title="The short version">
            <ul className={css.findings}>
              <li><b>1 in 15 deliveries is late</b><span>{int(s.late_orders)} of {int(s.delivered_orders)} orders missed the promised date, by {s.avg_days_late.toFixed(1)} days on average.</span></li>
              <li><b>Transit is the weak link</b><span>Most late orders left the seller on time and then got stuck on the way.</span></li>
              <li><b>Late orders score 2 stars lower</b><span>The gap holds in every region.</span></li>
            </ul>
            <ButtonLink href="#/recommendation">See what I recommend</ButtonLink>
          </Panel>
        </div>
      </div>
    </>
  )
}
