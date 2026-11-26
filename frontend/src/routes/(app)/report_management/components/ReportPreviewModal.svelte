<script lang="ts">
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';

	// Props
	type Props = {
		open: boolean;
		previewHtml?: string;
		onClose: () => void;
	};

	// Local state
	let { open, previewHtml = '', onClose }: Props = $props();
</script>

<ModalShell
	open={open}
	onClose={onClose}
	ariaLabelledBy="report-preview-title"
	panelClass="bg-offwhite relative grid h-[700px] w-[1200px] grid-rows-[auto,1fr] rounded-2xl pt-6 pb-6 shadow-lg"
>
	<ModalHeader
		id="report-preview-title"
		title="Report preview"
		titleClass="sr-only"
		class="pb-6"
		onClose={onClose}
	/>

	<ModalBody class="prose min-h-0 max-w-none overflow-y-auto pb-10 pl-15 pr-15" >
		<!-- disabling this warning because we have sanity checks-->
		<!-- eslint-disable-next-line svelte/no-at-html-tags -->
		{@html previewHtml}
	</ModalBody>
</ModalShell>
