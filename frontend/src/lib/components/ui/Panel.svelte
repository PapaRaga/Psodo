<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		labelledBy?: string;
		scrollable?: boolean;
		class?: string;
		children?: Snippet;
	};

	let {
		labelledBy,
		scrollable = true,
		class: customClass = '',
		children
	}: Props = $props();
</script>

<div
	role="group"
	aria-labelledby={labelledBy}
	class={`ds-panel ${scrollable ? 'scrollable overflow-y-auto' : ''} ${customClass}`}
>
	{#if children}
		{@render children()}
	{/if}
</div>
