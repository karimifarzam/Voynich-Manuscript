import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// The page is published as a folder of files and served from a path that is not the
// site root, so every asset is referenced relatively.
export default defineConfig({
  base: './',
  plugins: [react()],
  build: {
    target: 'es2022',
    assetsInlineLimit: 0,
    chunkSizeWarningLimit: 1500,
  },
  test: {
    environment: 'node',
    include: ['src/**/*.test.ts'],
  },
});
