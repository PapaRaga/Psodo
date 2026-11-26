<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		class?: string;
		children?: Snippet;
	};

	let { class: customClass = '', children }: Props = $props();
</script>

<div class={customClass}>
	{#if children}
		{@render children()}
	{/if}
</div>
