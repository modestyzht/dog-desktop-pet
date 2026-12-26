import { defineConfig } from 'vite';

export default defineConfig({
  root: 'src',
  publicDir: '../assets/processed',
  build: {
    outDir: '../dist',
    emptyOutDir: true,
  },
});
