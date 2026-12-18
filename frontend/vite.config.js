import { defineConfig } from 'vite'
import { reactRouter } from '@react-router/dev/vite'
import netlifyReactRouter from '@netlify/vite-plugin-react-router'

const netlifyPlugins = process.env.NETLIFY === 'true' ? [netlifyReactRouter()] : []

export default defineConfig({
  plugins: [reactRouter(), ...netlifyPlugins],
  server: { port: 5174 },
})
