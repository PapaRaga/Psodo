<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import X from 'lucide-svelte/icons/x';
	import type { Snippet } from 'svelte';

	type Props = {
		id?: string;
		title?: string;
		titleClass?: string;
		class?: string;
		closeLabel?: string;
		onClose?: () => void;
		hideClose?: boolean;
		left?: Snippet;
		right?: Snippet;
		children?: Snippet;
	};

	let {
		id,
		title = '',
		titleClass = 'text-center text-xl',
		class: customClass = '',
		closeLabel = 'Close',
		onClose,
		hideClose = false,
		left,
		right,
		children
	}: Props = $props();
</script>

<header class={`mb-4 grid grid-cols-[1fr_auto_1fr] items-center ${customClass}`}>
	<div class="justify-self-start">
		{#if left}{@render left()}{/if}
	</div>

	<h2 {id} class={titleClass}>
		{#if children}
			{@render children()}
		{:else}
			{title}
		{/if}
	</h2>

	<div class="justify-self-end">
		{#if right}
			{@render right()}
		{:else if !hideClose && onClose}
			<Button
				unstyled
				type="button"
				class="h-7 w-7 hover:opacity-70"
				onclick={onClose}
				aria-label={closeLabel}
			>
				<X class="text-darkgrey h-6 w-6" strokeWidth={1.9} aria-hidden="true" />
			</Button>
		{/if}
	</div>
</header>
