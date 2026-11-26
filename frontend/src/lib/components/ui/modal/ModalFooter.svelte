<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		class?: string;
		children?: Snippet;
	};

	let { class: customClass = '', children }: Props = $props();
</script>

<div class={`mt-2 flex items-center justify-center gap-3 ${customClass}`}>
	{#if children}
		{@render children()}
	{/if}
</div>
