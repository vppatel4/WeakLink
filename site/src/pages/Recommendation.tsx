import { ButtonLink, DataTable, Intro, Panel, Tile } from '../components/ui'
import { REPO } from '../components/Layout'
import { int, pct, share } from '../format'
import css from './pages.module.css'

export function Recommendation({ data }: { data: any }) {
  const { rio, sellers: s, low_rate_late: lowLate, low_rate_on_time: lowOn } = data.impact
  const gap = lowLate - lowOn
  const early = data.estimateGap.slice(0, 2).reduce((sum: number, r: any) => sum + r.pct_of_deliveries, 0)
  return (
    <>
      <Intro title="Make the promise follow the road">
        Most promised dates have plenty of padding, but it did not grow when the route to Rio slowed down. My advice is to
        watch transit time and adjust the promise, starting with Rio de Janeiro.
      </Intro>
      <div className={css.stack}>
        <div className={css.wide}>
          <Panel title="1. Watch transit time weekly, and promise more when it slows">
            <div className={css.prose}>
              <p>In the {rio.peak_months} peak months, average transit to Rio went from {rio.transit_normal.toFixed(1)} to {rio.transit_peak.toFixed(1)} days. The average promise went from {rio.promise_normal.toFixed(1)} to {rio.promise_peak.toFixed(1)} days, which is the wrong direction.</p>
              <p>Check average transit days by destination every week. When a route slows, add the lost days to new promises. For Rio in those months, that was about {rio.extra_days} days.</p>
              <code className={css.maths}>
                {int(rio.late_avoided)} late orders covered ÷ {rio.peak_months} months = {int(rio.late_avoided / rio.peak_months)} fewer late per peak month<br />
                {int(rio.late_avoided)} × {gap.toFixed(3)} ÷ {rio.peak_months} = {int(rio.low_reviews_avoided / rio.peak_months)} fewer 1–2 star reviews per peak month
              </code>
              <p>{gap.toFixed(3)} is the gap in low reviews: {share(lowLate)} of late orders get 1–2 stars, compared with {share(lowOn)} of on-time orders.</p>
            </div>
          </Panel>
          <div className={css.stack}>
            <Tile value={`${share(rio.late_rate_before)} → ${share(rio.late_rate_after)}`} label={`Late rate to Rio in peak months, with ${rio.extra_days} more days`} />
            <Panel title="How many days?" soWhat="More days help, but each one adds less.">
              <DataTable head={['Extra days', 'Late rate']} numeric={[0, 1]} rows={data.extraDays.map((r: any) => [r.extra_days, pct(r.new_late_pct)])} />
            </Panel>
          </div>
        </div>
        <div className={css.half}>
          <Panel title="2. Hold sellers to the shipping deadline">
            <div className={css.prose}>
              <p>When a seller missed the deadline, {share(s.late_rate_missed)} of orders were late. When they met it, {share(s.late_rate_met)} were. Send a reminder before the deadline and follow up with sellers who often miss it.</p>
              <code className={css.maths}>
                {int(s.orders)} × ({share(s.late_rate_missed, 2)} − {share(s.late_rate_met, 2)}) ÷ {s.months} months<br />= up to {int(s.late_avoided / s.months)} fewer late orders per month
              </code>
              <p>That is about {int(s.low_reviews_avoided / s.months)} fewer 1–2 star reviews per month. This is the best case, where every missed deadline is fixed.</p>
            </div>
          </Panel>
          <Panel title="Are the promises too short?" note="Share of deliveries, by when they arrived."
            soWhat={`No. ${pct(early)} arrive at least 8 days early. The padding is not where it is needed.`}>
            <DataTable head={['Arrival', 'Deliveries']} numeric={[1]} rows={data.estimateGap.map((r: any) => [r.arrival.slice(3), pct(r.pct_of_deliveries)])} />
          </Panel>
        </div>
        <Panel title="Read these numbers with care">
          <div className={css.prose}>
            <ul>
              <li><b>They are best cases from past orders.</b> They assume an order that arrives within its promise is rated like any other on-time order.</li>
              <li><b>A longer promise does not move a package faster.</b> It makes the date honest, and it could put off some buyers. Test it on São Paulo to Rio first.</li>
              <li><b>Do not add the two estimates.</b> Some orders are in both.</li>
              <li><b>Association is not proof of cause.</b> Late orders may have had other problems too.</li>
              <li><b>The data has limits.</b> It covers Brazil from 2016 to 2018 and does not say which carrier was used.</li>
            </ul>
            <div><ButtonLink href={`${REPO}/blob/main/docs/decision_memo.md`}>Read the one-page memo</ButtonLink></div>
          </div>
        </Panel>
      </div>
    </>
  )
}
