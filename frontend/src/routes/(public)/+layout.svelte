<!-- src/routes/(public)/+layout.svelte -->
<script lang="ts">
	import '../../app.css';
	let { children } = $props();
</script>

<main class="app-shell public-shell">
	{@render children()}
</main>
