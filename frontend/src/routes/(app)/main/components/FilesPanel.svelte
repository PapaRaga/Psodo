<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import Panel from '$lib/components/ui/Panel.svelte';
	import type { TextInput } from '$lib/types/userData';
	import Plus from 'lucide-svelte/icons/plus';
	import Search from 'lucide-svelte/icons/search';

	type Props = {
		inputs: TextInput[];
		selectedInputIds: string[];
		panelClasses: string;
		buttonClasses: string;
		onOpenSearch: () => void;
		onOpenAdd: () => void;
		onToggleInput: (textInputId: string) => void;
		formatTimestamp: (timestamp: string) => { time: string; date: string };
	};

	let {
		inputs,
		selectedInputIds,
		panelClasses,
		buttonClasses,
		onOpenSearch,
		onOpenAdd,
		onToggleInput,
		formatTimestamp
	}: Props = $props();
</script>

<div class="text-center">
	<div class="mb-1 flex justify-center">
		<Button
			unstyled
			type="button"
			onclick={onOpenSearch}
			class="h-7 w-7 hover:opacity-70"
			aria-label="Search files"
		>
			<Search class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
		</Button>
		<h2 id="files" class="text-2xl">Files</h2>
		<!-- <div class="flex items-center gap-2 pl-2">
			<Button
				unstyled
				type="button"
				onclick={onOpenAdd}
				class="h-7 w-7 hover:opacity-70"
				aria-label="Add file"
			>
				<Plus class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
			</Button>
		</div> -->
	</div>

	<Panel labelledBy="files" class={panelClasses}>
		{#each inputs as inputFile (inputFile.input_id)}
			<Button
				unstyled
				type="button"
				onclick={() => onToggleInput(inputFile.input_id)}
				class={`${buttonClasses} flex justify-between gap-6 p-3 ${selectedInputIds.includes(inputFile.input_id) ? 'bg-blue text-offwhite' : 'bg-white hover:brightness-90'}`}
			>
				<span class="min-w-0 flex-1 truncate text-left" title={inputFile.filename}>
					{inputFile.filename}
				</span>
				<span class="flex flex-col items-center text-sm leading-tight">
					<span>{formatTimestamp(inputFile.timestamp).time}</span>
					<span>{formatTimestamp(inputFile.timestamp).date}</span>
				</span>
			</Button>
		{/each}
	</Panel>
</div>
