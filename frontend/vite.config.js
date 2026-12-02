import { defineConfig } from 'vite';
const proxy = {'/api': {target: 'http://127.0.0.1:8000', changeOrigin: true}};
export default defineConfig({
  // Vercel forwards /api to Render, including preview domains.
  define: {__VERCEL_API_PROXY__: JSON.stringify(process.env.VERCEL === '1')},
  server: {port: 5173, strictPort: true, proxy},
  preview: {port: 5173, proxy},
  esbuild: {jsx: 'automatic'},
});
