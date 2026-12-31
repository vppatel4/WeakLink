import { DataTable, Intro, Panel } from '../components/ui'
import { REPO } from '../components/Layout'
import { int } from '../format'
import css from './pages.module.css'

const STEPS = [
  ['CSV files', '8 Olist tables'],
  ['PostgreSQL', 'Raw copy and 21 quality checks'],
  ['Star schema', '2 fact and 4 dimension tables'],
  ['KPI views', 'One SQL view per KPI'],
  ['Statistics', 'Python and SciPy tests'],
  ['Results', 'Power BI, Excel, this site'],
]
const SHOTS = [
  ['3_root_cause', 'Root Cause page: route matrix, delivery stages, categories and seller Pareto'],
  ['1_overview', 'Overview page: KPI cards and orders per month'],
  ['4_customer_impact', 'Customer Impact page: review scores by arrival'],
]
const FILES = [
  ['sql/03_star_schema.sql', 'Star schema'],
  ['sql/04_kpi_views.sql', 'KPI views'],
  ['sql/05_analysis_queries.sql', 'Analysis queries with CTEs and window functions'],
  ['sql/02_quality_checks.sql', 'Data quality checks'],
  ['python/stats_tests.py', 'Statistical tests'],
  ['powerbi/measures.dax', 'DAX measures'],
  ['docs/kpi_definitions.md', 'KPI definitions'],
]

export function Method({ data }: { data: any }) {
  return (
    <>
      <Intro title="How I got from CSV files to a decision">
        Every number on this site comes from a query or script in the project repository, run on real, anonymized orders.
      </Intro>
      <div className={css.stack}>
        <Panel title="The pipeline">
          <ol className={css.flow}>{STEPS.map(([a, b]) => <li key={a}><b>{a}</b><span>{b}</span></li>)}</ol>
        </Panel>
        <div className={css.wide}>
          <Panel title="Data quality" note={`${data.critical - data.criticalFailed} of ${data.critical} critical checks passed. These smaller gaps were handled and written down.`}>
            <DataTable head={['What I found', 'Rows', 'Decision']} numeric={[1]}
              rows={data.warnings.map((w: any) => [w.check, int(w.issues), `${w.action}. ${w.reason.replaceAll('`', '')}`])} />
          </Panel>
          <Panel title="Read the code">
            <ul className={css.links}>{FILES.map(([f, label]) => <li key={f}><a href={`${REPO}/blob/main/${f}`}>{label}</a></li>)}</ul>
          </Panel>
        </div>
        <Panel title="The Power BI report" note="Six pages with 7 relationships, DAX measures, slicers and drill-through to a single seller. Select a picture to enlarge it.">
          <div className={css.shots}>
            {SHOTS.map(([f, alt]) => <a key={f} href={`./powerbi/${f}.png`}><img src={`./powerbi/${f}.png`} alt={alt} loading="lazy" /></a>)}
          </div>
        </Panel>
      </div>
    </>
  )
}
