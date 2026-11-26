<script lang="ts">
	import Button from '$lib/components/Button.svelte';

	type Props = {
		x: number;
		y: number;
		onEdit: () => void;
		onDelete: () => void;
		onClose: () => void;
	};

	let { x, y, onEdit, onDelete, onClose }: Props = $props();
</script>

<!-- Close on ESC -->
<svelte:window
	on:keydown={(e: KeyboardEvent) => e.key === 'Escape' && onClose()}
/>

<!-- Backdrop -->
<Button
	unstyled
	type="button"
	class="fixed inset-0 z-40 cursor-default"
	aria-label="Close menu"
	onclick={onClose}
></Button>

<!-- Menu -->
<div
	class="fixed z-50 w-40 rounded-xl border bg-white shadow-lg overflow-hidden"
	style={`top:${y}px; left:${x}px;`}
	role="menu"
>
	<Button
		unstyled
		class="w-full px-4 py-2 text-left text-blue hover:bg-lightgrey"
		role="menuitem"
		onclick={() => {
			onEdit();
			onClose();
		}}
	>
		Edit
	</Button>

	<div class="h-px bg-black"></div>

	<Button
		unstyled
		class="w-full px-4 py-2 text-left text-red hover:bg-lightgrey"
		role="menuitem"
		onclick={() => {
			onDelete();
			onClose();
		}}
	>
		Delete
	</Button>
</div>
