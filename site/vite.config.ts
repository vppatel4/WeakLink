import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  // Relative paths let the built site work from any folder on a web server.
  base: './',
  plugins: [react()],
  build: { chunkSizeWarningLimit: 700 },
})
