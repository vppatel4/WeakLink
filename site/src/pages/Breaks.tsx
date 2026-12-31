import { Bar, BarChart, CartesianGrid, Cell, LabelList, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { axis, C, Tip, valueLabel } from '../components/charts'
import { DataTable, Intro, Numbers, Panel } from '../components/ui'
import { int, pct, words } from '../format'
import css from './pages.module.css'

/** One color that gets stronger as the late rate rises. */
const heat = (late: number) => `rgba(192, 71, 58, ${Math.min(0.08 + late / 19, 0.85)})`

export function Breaks({ data }: { data: any }) {
  const late = data.stages.find((s: any) => s.delivery_result === 'Late')
  const onTime = data.stages.find((s: any) => s.delivery_result === 'On time')
  const met = data.deadline.find((d: any) => d.seller_result === 'Seller met deadline')
  const missed = data.deadline.find((d: any) => d.seller_result === 'Seller missed deadline')
  const rio = data.states.find((s: any) => s.customer_state === 'RJ')
  const states = data.states.filter((s: any) => s.delivered_orders >= 500)
  const groups = data.sellerGroups
  const cats = data.categories
  const route = (from: string, to: string) => data.routes.find((r: any) => r.seller_state === from && r.customer_state === to)
  return (
    <>
      <Intro title="Follow the package and see where it stops">
        A delivery has two stages. The seller packs the order and hands it to a carrier, then the carrier takes it to the
        customer. I measured both, and then looked at routes, products and sellers.
      </Intro>
      <div className={css.stack}>
        <div className={css.wide}>
          <Panel title="The delay happens in transit" note="Average days in each stage."
            soWhat={`Late orders spent about ${(late.avg_transit_days - onTime.avg_transit_days).toFixed(0)} more days with the carrier and about ${(late.avg_seller_days - onTime.avg_seller_days).toFixed(0)} more with the seller.`}>
            <div className={css.legend}><span><i style={{ background: C.amber }} />Seller: purchase to handoff</span><span><i style={{ background: C.coral }} />Carrier: handoff to customer</span></div>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={[late, onTime]} layout="vertical" margin={{ right: 16, left: 0 }} accessibilityLayer>
                <CartesianGrid stroke={C.grid} horizontal={false} />
                <XAxis type="number" {...axis} />
                <YAxis type="category" dataKey="delivery_result" {...axis} width={64} />
                <Tooltip cursor={{ fill: C.grid }} content={<Tip lines={(r) => [['Seller days', r.avg_seller_days], ['Transit days', r.avg_transit_days], ['Promised days', r.avg_promised_days]]} />} />
                <Bar dataKey="avg_seller_days" stackId="d" fill={C.amber} stroke={C.espresso} isAnimationActive={false}>
                  <LabelList dataKey="avg_seller_days" formatter={(v: any) => Number(v).toFixed(1)} {...valueLabel} fill={C.espresso} />
                </Bar>
                <Bar dataKey="avg_transit_days" stackId="d" fill={C.coral} stroke={C.espresso} radius={[0, 4, 4, 0]} isAnimationActive={false}>
                  <LabelList dataKey="avg_transit_days" formatter={(v: any) => Number(v).toFixed(1)} {...valueLabel} fill={C.espresso} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Panel>
          <Panel title="Did the seller ship on time?" soWhat="Slow sellers are a real but smaller part of the problem.">
            <DataTable head={['Seller', 'Late rate', 'Share of all late']} numeric={[1, 2]}
              rows={[['Met the deadline', pct(met.late_pct), pct(met.pct_of_late_orders)], ['Missed the deadline', pct(missed.late_pct), pct(missed.pct_of_late_orders)]]} />
          </Panel>
        </div>

        <div className={css.wide}>
          <Panel title="Routes: seller state to customer state" note="Late rate for the 5 busiest seller states and 8 busiest customer states. Stronger red means more late orders."
            soWhat={`Orders from São Paulo (SP) to Rio de Janeiro (RJ) were late ${pct(route('SP', 'RJ').late_pct)} of the time and made up ${pct(route('SP', 'RJ').pct_of_late_orders)} of all late orders.`}>
            <div style={{ overflowX: 'auto' }} tabIndex={0} role="region" aria-label="Route late rates">
              <table className={css.heat}>
                <thead><tr><th scope="col">From ↓ To →</th>{data.customerStates.map((c: string) => <th key={c} scope="col">{c}</th>)}</tr></thead>
                <tbody>
                  {data.sellerStates.map((s: string) => (
                    <tr key={s}><th scope="row">{s}</th>
                      {data.customerStates.map((c: string) => {
                        const r = route(s, c)
                        return r ? <td key={c} style={{ background: heat(r.late_pct) }} title={`${s} to ${c}: ${int(r.late_orders)} late of ${int(r.delivered_orders)}`}>{pct(r.late_pct)}</td>
                          : <td key={c} title="Under 100 deliveries">–</td>
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>
          <Panel title="Rio breaks under pressure" note="Average days in transit and days promised. Peak months are November 2017, February 2018 and March 2018."
            soWhat="Rio is close to normal most of the year. In peak months, transit slowed down while the promise got shorter.">
            <DataTable head={['Going to', 'Late', 'Transit', 'Promise']} numeric={[1, 2, 3]}
              rows={data.rio.map((r: any) => [`${r.destination === 'Rio de Janeiro' ? 'Rio' : 'Elsewhere'}, ${r.month_type === 'Peak months' ? 'peak' : 'other'}`, pct(r.late_pct), r.avg_transit_days.toFixed(1), r.avg_promised_days.toFixed(1)])} />
          </Panel>
        </div>

        <div className={css.half}>
          <Panel title="Late rate by customer state" note="States with 500 or more deliveries. Rio de Janeiro is highlighted."
            soWhat={`Some northeastern states have higher rates but few orders. Rio has both: ${pct(rio.pct_of_deliveries)} of deliveries and ${pct(rio.pct_of_late_orders)} of late orders.`}>
            <ResponsiveContainer width="100%" height={520}>
              <BarChart data={states} layout="vertical" margin={{ right: 44, left: -16 }} accessibilityLayer>
                <XAxis type="number" hide />
                <YAxis type="category" dataKey="customer_state" {...axis} interval={0} />
                <Tooltip cursor={{ fill: C.grid }} content={<Tip lines={(r) => [['State', r.customer_state], ['Late', pct(r.late_pct)], ['Late orders', int(r.late_orders)], ['Deliveries', int(r.delivered_orders)]]} />} />
                <Bar dataKey="late_pct" radius={[0, 4, 4, 0]} isAnimationActive={false}>
                  {states.map((s: any) => <Cell key={s.customer_state} fill={s.customer_state === 'RJ' ? C.coral : C.mocha} />)}
                  <LabelList dataKey="late_pct" position="right" formatter={(v: any) => pct(Number(v))} {...valueLabel} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Panel>
          <div className={css.stack}>
            <Panel title="A few big sellers, or just big sellers?" note="Sellers in 10 equal groups. Group 1 has the most late orders."
              soWhat={`The top 10% of sellers have ${pct(groups[0].running_pct_of_late_orders)} of late orders, but they also ship ${pct(groups[0].running_pct_of_orders)} of all orders. Most of this is size.`}>
              <div className={css.legend}><span><i style={{ background: C.coral }} />Share of late orders</span><span><i style={{ background: C.amber }} />Share of all orders</span></div>
              <ResponsiveContainer width="100%" height={220}>
                <LineChart data={groups} margin={{ top: 8, right: 12, left: -12 }} accessibilityLayer>
                  <CartesianGrid stroke={C.grid} vertical={false} />
                  <XAxis dataKey="seller_group" {...axis} />
                  <YAxis {...axis} domain={[0, 100]} unit="%" />
                  <Tooltip content={<Tip lines={(r) => [['Seller groups', `1 to ${r.seller_group}`], ['Late orders', pct(r.running_pct_of_late_orders)], ['All orders', pct(r.running_pct_of_orders)]]} />} />
                  <Line dataKey="running_pct_of_late_orders" stroke={C.coral} strokeWidth={2} dot={{ r: 4, fill: C.coral }} isAnimationActive={false} />
                  <Line dataKey="running_pct_of_orders" stroke={C.amber} strokeWidth={2} dot={{ r: 4, fill: C.amber }} isAnimationActive={false} />
                </LineChart>
              </ResponsiveContainer>
            </Panel>
            <Panel title="Product category matters little" note="The three highest and three lowest late rates, among categories with 500 or more orders."
              soWhat={`All ${cats.length} categories fall between ${pct(cats[cats.length - 1].late_pct)} and ${pct(cats[0].late_pct)}.`}>
              <DataTable head={['Category', 'Late rate']} numeric={[1]} rows={[...cats.slice(0, 3), ...cats.slice(-3)].map((c: any) => [words(c.category), pct(c.late_pct)])} />
              <Numbers head={['Category', 'Deliveries', 'Late rate']} numeric={[1, 2]} rows={cats.map((c: any) => [words(c.category), int(c.delivered_orders), pct(c.late_pct)])} />
            </Panel>
          </div>
        </div>
      </div>
    </>
  )
}
