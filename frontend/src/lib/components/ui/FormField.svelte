<script lang="ts">
	import type { Snippet } from 'svelte';

	type Props = {
		forId: string;
		label: string;
		required?: boolean;
		class?: string;
		children?: Snippet;
	};

	let {
		forId,
		label,
		required = false,
		class: customClass = '',
		children
	}: Props = $props();
</script>

<label for={forId} class={`flex flex-col gap-1 ${customClass}`}>
	<span>{label}{required ? ' *' : ''}</span>
	{#if children}
		{@render children()}
	{/if}
</label>
