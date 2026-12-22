import { defineConfig } from 'vite';
export default defineConfig({
  base: './',
  build: { outDir: '../v2', emptyOutDir: true, target: 'es2022', chunkSizeWarningLimit: 2500, assetsInlineLimit: 0 },
  server: { port: 5173, host: '127.0.0.1' }
});
