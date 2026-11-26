<!-- src/routes/(app)/+layout.svelte -->
<script lang="ts">
	import '../../app.css';
	import AppSidebar from '$lib/components/AppSidebar.svelte';
	import Header from '$lib/components/Header.svelte';
	import ChatbotLauncher from '$lib/components/chatbot/ChatbotLauncher.svelte';
	import { initSession } from '$lib/stores/session';
	import { onMount } from 'svelte';

	let { children } = $props();
	let sidebarOpen = $state(false);

	function toggleSidebar() {
		sidebarOpen = !sidebarOpen;
	}

	function closeSidebar() {
		sidebarOpen = false;
	}

	function handleWindowKeydown(event: KeyboardEvent) {
		if (event.key === 'Escape' && sidebarOpen) {
			closeSidebar();
		}
	}

	onMount(async () => {
		// Hydrate session once you enter the app
		await initSession();
	});
</script>

<svelte:window onkeydown={handleWindowKeydown} />

<div class="app-layout">
	<AppSidebar open={sidebarOpen} onToggle={toggleSidebar} />
	{#if sidebarOpen}
		<button
			type="button"
			class="app-sidebar-backdrop"
			aria-label="Close sidebar"
			onclick={closeSidebar}
		></button>
	{/if}

	<div class="app-main-column">
		<!-- Display header -->
		<Header />

		<main class="app-shell">
			{@render children()}
		</main>
	</div>
</div>

<ChatbotLauncher />
