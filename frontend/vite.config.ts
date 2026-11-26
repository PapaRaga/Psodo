import tailwindcss from '@tailwindcss/vite';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
	plugins: [
		tailwindcss(),
		sveltekit(),
		react({
			include: [
				"/*.tsx",
				"/*.jsx"
			]
		})
	],
	server: {
		host: '0.0.0.0',
		port: 3000,
		watch: {
			usePolling: true,
			interval: 300,
			ignored: ['**/.svelte-kit/**', '**/build/**', '**/.DS_Store']
		},
		proxy: {
			'/api': {
				target: 'http://backend:8001',
				changeOrigin: true
			}
		}
	}
});
