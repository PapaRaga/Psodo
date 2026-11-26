<!-- src/lib/components/Header.svelte -->
<script lang="ts">
	import { page } from '$app/state';

	let title = $state('');

	// Determine title based on current route
	const titles: Record<string, string> = {
		'/main': 'Workspace',
		'/patient_management': 'Patient Management',
		'/support': 'Support Centre',
		'/summary': 'Summary',
		'/generate': 'Generate',
		'/editor': 'Report Editor',
		'/download': 'Download',
		'/settings': 'Settings',
		'/report_management': 'Report Management',
		'/elevations': 'Elevations',
		'/admin': 'Admin'
	};

	// Update title on route change
	$effect(() => {
		const path = page.url.pathname;
		if (path.startsWith('/admin')) {
			title = 'Admin';
			return;
		}
		title = titles[path] ?? '';
	});
</script>

<nav class="w-full">
	<div class="flex h-16 w-full items-center justify-center px-6">
		<h1 class="text-carbon text-xl font-light">{title}</h1>
	</div>

	<div class="border-darkgrey w-full border-b"></div>
</nav>
