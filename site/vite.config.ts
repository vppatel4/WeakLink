import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  // Relative paths work both locally and under /WeakLink/ on GitHub Pages.
  base: './',
  plugins: [react()],
  build: { chunkSizeWarningLimit: 700 },
})
