import { Layout } from './components/Layout'
import { Intro } from './components/ui'

export function App() {
  return (
    <Layout pages={[{ id: 'overview', label: 'Overview' }]} current="overview">
      <Intro title="Where late deliveries really come from">Case study in progress.</Intro>
    </Layout>
  )
}
