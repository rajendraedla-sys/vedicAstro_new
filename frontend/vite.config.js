import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5000,
    host: '0.0.0.0',
    allowedHosts: 'all',
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
        changeOrigin: true
      },
      '/chart': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/session': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/nadi': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/profile': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/timeline': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/patterns': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/predictions': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/research': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/family': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/analysis': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/knowledge': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/health': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/geocode': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/auth': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/chat': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/events': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/names': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/confidence': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/intelligent-feedback': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      '/deep-matrix': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
