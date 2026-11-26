<!-- src/lib/components/Button.svelte -->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import type { HTMLButtonAttributes } from 'svelte/elements';

	type BtnType = 'button' | 'submit' | 'reset';
	type BtnSize = 'sm' | 'md' | 'lg';

	type Props = Omit<HTMLButtonAttributes, 'type' | 'children'> & {
		type?: BtnType;
		size?: BtnSize;
		unstyled?: boolean;
		elementRef?: (node: HTMLButtonElement | null) => void;
		children?: Snippet;
	};

	let {
		type = 'submit',
		size = 'md',
		unstyled = false,
		disabled = false,
		elementRef,
		class: customClass = '',
		children,
		...rest
	}: Props = $props();

	let buttonEl = $state<HTMLButtonElement | null>(null);

	$effect(() => {
		elementRef?.(buttonEl);
	});

	const sizeClasses: Record<BtnSize, string> = {
		sm: 'text-sm px-4 py-2',
		md: 'text-base px-5 py-2.5',
		lg: 'text-lg px-6 py-3'
	};

	const baseClasses = `
		inline-flex items-center justify-center
		font-sans font-light leading-none whitespace-nowrap rounded-full
		border-2 border-transparent
		text-offwhite
		transition-[background-color,color,border-color] duration-200 ease-out
		hover:bg-offwhite hover:border-current
		focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-carbon/25 focus-visible:ring-offset-1
		disabled:cursor-not-allowed disabled:opacity-60
	`;
</script>

<button
	bind:this={buttonEl}
	{type}
	class={`${unstyled ? '' : `${baseClasses} ${sizeClasses[size]}`} ${customClass}`.trim()}
	{disabled}
	{...rest}
>
	{#if children}{@render children?.()}{/if}
</button>
