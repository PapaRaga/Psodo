<!-- src/lib/components/PasswordEye.svelte -->
<script lang="ts">
	import Button from './Button.svelte';
	import Eye from 'lucide-svelte/icons/eye';
	import EyeOff from 'lucide-svelte/icons/eye-off';

	// Props
	const all = $props<{
		show: boolean;
		toggle: () => void;
		class?: string;
	}>();
</script>

<!-- Toggle button -->
<Button
	unstyled
	type="button"
	class={all.class ?? 'absolute top-1/2 right-4 h-5 w-5 -translate-y-1/2'}
	onclick={all.toggle}
	aria-label={all.show ? 'Hide password' : 'Show password'}
>
	{#if all.show}
		<Eye class="text-darkgrey h-full w-full" strokeWidth={1.8} aria-hidden="true" />
	{:else}
		<EyeOff class="text-darkgrey h-full w-full" strokeWidth={1.8} aria-hidden="true" />
	{/if}
</Button>
