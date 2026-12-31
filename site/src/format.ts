export const int = (n: number) => Math.round(n).toLocaleString('en-US')
export const pct = (n: number, digits = 1) => `${n.toFixed(digits)}%`
export const share = (n: number, digits = 1) => pct(n * 100, digits)
export const month = (iso: string) =>
  new Date(`${iso}T00:00:00`).toLocaleDateString('en-US', { month: 'short', year: '2-digit' })
export const words = (s: string) => s.replaceAll('_', ' ')
