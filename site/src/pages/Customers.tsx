import { Bar, BarChart, CartesianGrid, Cell, ErrorBar, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { axis, C, Tip, valueLabel } from '../components/charts'
import { DataTable, Intro, Panel, Tile } from '../components/ui'
import { int, pct, share } from '../format'
import css from './pages.module.css'

export function Customers({ data }: { data: any }) {
  const { stats: s, byArrival, lowReviews } = data
  const m = s.means
  const low = (k: string) => lowReviews.find((r: any) => r.delivery_result === k).low_review_rate
  const means = [
    { name: 'On time', score: m.mean_a, ci: s.on_time_ci, n: s.n_on_time },
    { name: 'Late', score: m.mean_b, ci: s.late_ci, n: s.n_late },
  ].map((r) => ({ ...r, err: [r.score - r.ci[0], r.ci[1] - r.score], label: r.score.toFixed(2) }))
  const arrival = byArrival.map((r: any) => ({ ...r, name: r.arrival.slice(3) }))
  return (
    <>
      <Intro title="Do late deliveries hurt customers?">
        Customers score each order from 1 to 5 stars. Orders that arrived late score {m.difference.toFixed(2)} stars lower
        on average, and the gap is far too large to be chance.
      </Intro>
      <div className={css.stack}>
        <div className={css.wideRight}>
          <Panel title="Average review score" note="Thin lines show the 95% confidence interval. With this many reviews, they are very narrow.">
            <ResponsiveContainer width="100%" height={320}>
              <BarChart data={means} margin={{ top: 24, left: -24 }} accessibilityLayer>
                <CartesianGrid stroke={C.grid} vertical={false} />
                <XAxis dataKey="name" {...axis} />
                <YAxis {...axis} domain={[0, 5]} ticks={[0, 1, 2, 3, 4, 5]} />
                <Tooltip cursor={{ fill: C.grid }} content={<Tip lines={(r) => [['Average', r.label], ['95% interval', `${r.ci[0].toFixed(2)} to ${r.ci[1].toFixed(2)}`], ['Reviews', int(r.n)]]} />} />
                <Bar dataKey="score" radius={[4, 4, 0, 0]} maxBarSize={96} isAnimationActive={false}>
                  <Cell fill={C.gold} /><Cell fill={C.brick} />
                  <ErrorBar dataKey="err" width={14} strokeWidth={2} stroke={C.ivory} />
                  <LabelList dataKey="label" position="top" offset={12} {...valueLabel} fontSize={16} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Panel>
          <Panel title="The drop starts when the promise breaks" note="Average stars, by how early or late the order arrived."
            soWhat="Arriving early barely changes the score. Even 1 to 3 days late goes with a clearly lower score, and it falls further from there.">
            <ResponsiveContainer width="100%" height={264}>
              <BarChart data={arrival} margin={{ top: 20, left: -24 }} accessibilityLayer>
                <CartesianGrid stroke={C.grid} vertical={false} />
                <XAxis dataKey="name" {...axis} interval={0} tick={{ fill: C.sand, fontSize: 11, width: 84 } as any} height={48} />
                <YAxis {...axis} domain={[0, 5]} ticks={[0, 1, 2, 3, 4, 5]} />
                <Tooltip cursor={{ fill: C.grid }} content={<Tip lines={(r) => [['Arrival', r.name], ['Average', r.avg_review_score.toFixed(2)], ['1–2 stars', pct(r.low_review_pct)], ['Reviews', int(r.reviewed_orders)]]} />} />
                <Bar dataKey="avg_review_score" radius={[4, 4, 0, 0]} isAnimationActive={false}>
                  {arrival.map((r: any) => <Cell key={r.name} fill={r.name.startsWith('Late') ? C.brick : C.gold} />)}
                  <LabelList dataKey="avg_review_score" position="top" formatter={(v: any) => Number(v).toFixed(2)} {...valueLabel} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Panel>
        </div>
        <div className={css.wide}>
          <Panel title="Is the gap real?">
            <div className={css.prose}>
              <p><b>The size:</b> late orders average {m.difference.toFixed(2)} fewer stars. The 95% confidence interval is {m.ci_low.toFixed(2)} to {m.ci_high.toFixed(2)}, so the estimate is precise.</p>
              <p><b>Welch's t-test</b> compares the two averages. The p-value is below 0.001. If there were no real gap, a difference this large would almost never appear by chance.</p>
              <p><b>Mann-Whitney U test</b> compares the order of the scores, because star ratings are not bell-shaped. It agrees, also with p below 0.001. A random on-time order beats a random late one {share(s.ranks.chance_a_higher, 0)} of the time, with ties counted as half.</p>
              <p><b>What this does not prove:</b> this is an association. I did not run an experiment, so other problems with the same orders could explain part of the gap.</p>
            </div>
          </Panel>
          <div className={css.stack}>
            <div className={css.tiles}>
              <Tile value={share(low('Late'))} label="1–2 star reviews, late" />
              <Tile value={share(low('On time'))} label="1–2 star reviews, on time" />
            </div>
            <Panel title="Does it hold everywhere?" soWhat="Yes. No single region or season explains it.">
              <DataTable head={['Group', 'Gap in stars']} numeric={[1]} rows={s.subgroups.map((g: any) => [g.group, g.difference.toFixed(2)])} />
            </Panel>
          </div>
        </div>
      </div>
    </>
  )
}
