<script lang="ts">
	import type { Snippet } from 'svelte';
	import { clickOutside } from '$lib/helpers/closeModal';

	type Props = {
		open: boolean;
		onClose: () => void;
		ariaLabelledBy?: string;
		panelClass?: string;
		containerClass?: string;
		children?: Snippet;
	};

	let {
		open,
		onClose,
		ariaLabelledBy,
		panelClass = 'bg-offwhite w-[500px] rounded-2xl p-6 shadow-2xl',
		containerClass = 'fixed inset-0 z-50 flex items-center justify-center px-4',
		children
	}: Props = $props();
</script>

<svelte:window
	on:keydown={(e: KeyboardEvent) => open && e.key === 'Escape' && onClose()}
/>

{#if open}
	<div class="fixed inset-0 z-40 bg-black/40"></div>

	<div class={containerClass}>
		<div
			role="dialog"
			aria-modal="true"
			aria-labelledby={ariaLabelledBy}
			class={panelClass}
			use:clickOutside
			onoutclick={onClose}
		>
			{#if children}
				{@render children()}
			{/if}
		</div>
	</div>
{/if}
