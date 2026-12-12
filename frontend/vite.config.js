import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Port 5173 matches the CORS origin allowed by the backend.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
})
