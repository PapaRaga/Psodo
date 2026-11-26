<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import Chatbot from './Chatbot.svelte';
	import { onMount } from 'svelte';

	let open = false;
	let chatbotRef: Chatbot | null = null;

	function openChat() {
		open = true;
	}

	function closeChat() {
		chatbotRef?.stopChat();
		open = false;
	}

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Escape' && open) closeChat();
	}

	onMount(() => {
		window.addEventListener('keydown', handleKeydown);
		return () => window.removeEventListener('keydown', handleKeydown);
	});
</script>

<Button
	unstyled
	type="button"
	onclick={openChat}
	class="fixed bottom-6 right-6 z-50 flex h-20 w-20 items-center justify-center"
	aria-label="Open chatbot"
>
	<img
		src="/logos/chatbot/png/botIconDark.png"
		class="h-15 w-15 hover:opacity-60"
		draggable="false"
		alt="PsodoBot"
	/>
</Button>

<div
	class={`fixed bottom-24 right-6 z-50 flex h-[520px] w-[360px] max-h-[calc(100vh-9rem)] max-w-[calc(100vw-3rem)] flex-col rounded-2xl border border-darkgrey bg-white shadow-xl transition-all duration-200 ${
		open ? 'pointer-events-auto translate-y-0 opacity-100' : 'pointer-events-none translate-y-2 opacity-0'
	}`}
	aria-hidden={!open}
>
	<div class="flex items-center justify-between border-b px-4 py-3">
		<span class="font-semibold">PsodoBot</span>
		<Button unstyled type="button" onclick={closeChat} aria-label="Close chatbot">✕</Button>
	</div>

	<Chatbot bind:this={chatbotRef} />
</div>
