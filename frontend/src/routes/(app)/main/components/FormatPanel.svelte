<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import Panel from '$lib/components/ui/Panel.svelte';
	import type { CustomReportFormat } from '$lib/types/userData';
	import Search from 'lucide-svelte/icons/search';

	type Props = {
		formats: CustomReportFormat[];
		selectedFormatId: string;
		panelClasses: string;
		buttonClasses: string;
		setReportFormatRef: (node: HTMLButtonElement, id: string) => void;
		onOpenSearch: () => void;
		onSelectFormat: (formatId: string) => void;
	};

	let {
		formats,
		selectedFormatId,
		panelClasses,
		buttonClasses,
		setReportFormatRef,
		onOpenSearch,
		onSelectFormat
	}: Props = $props();
</script>

<div class="text-center">
	<div class="mb-1 flex items-center justify-center">
		<Button
			unstyled
			type="button"
			onclick={onOpenSearch}
			class="h-7 w-7 hover:opacity-70"
			aria-label="Search report format"
		>
			<Search class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
		</Button>
		<h2 id="formats" class="text-2xl">Format</h2>
	</div>

	<Panel labelledBy="formats" class={panelClasses}>
		{#each formats as format (format.custom_format_id)}
			<Button
				unstyled
				type="button"
				elementRef={(node) => {
					if (node) setReportFormatRef(node, format.custom_format_id);
				}}
				onclick={() => onSelectFormat(format.custom_format_id)}
				class={`${buttonClasses} ${selectedFormatId === format.custom_format_id ? 'bg-blue text-offwhite' : 'bg-white hover:brightness-90'}`}
			>
				{format.title}
			</Button>
		{/each}
	</Panel>
</div>
