<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import EmptyState from '$lib/components/ui/EmptyState.svelte';
	import type { ReportFormat } from '$lib/types/reportFormat';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import { searchReportFormat } from '../../api/searchReportFormat';

	// Props
	type Props = {
		open: boolean;
		ownerId: string;
		onClose: () => void;
		onSelect: (f: ReportFormat) => void;
	};

	let { open, ownerId, onClose, onSelect }: Props = $props();

	// Local state
	let query = $state('');
	let results = $state<ReportFormat[]>([]);
	let busy = $state(false);
	let error = $state<string | null>(null);

	async function runSearch() {
		if (!query.trim()) {
			results = [];
			return;
		}

		busy = true;
		error = null;

		try {
			results = await searchReportFormat(query); //removed ownerId
		} catch {
			error = 'Failed to search document formats.';
		} finally {
			busy = false;
		}
	}

	// Auto-search when modal opens
	let searchTimeout: ReturnType<typeof setTimeout>;

    $effect(() => {
		if (!open || !query.trim()) {
			results = [];
			busy = false;
			return;
		}

		clearTimeout(searchTimeout);

		searchTimeout = setTimeout(runSearch, 300);
	});

	function reset() {
		query = '';
		results = [];
		error = null;
	}

	function closeModal() {
		reset();
		onClose();
	}
</script>

<ModalShell open={open} onClose={onClose} ariaLabelledBy="search-report-format-title">
	<ModalHeader id="search-report-format-title" title="Search Format" onClose={closeModal} />

			<!-- Search input -->
	<ModalBody>
			<div class="mb-4">
				<input
					class="ds-input w-full"
					placeholder="Search format title"
					bind:value={query}
				/>
			</div>

			<!-- Results -->
			<div class="max-h-[400px] overflow-y-auto space-y-2">
				{#if busy}
					<EmptyState message="Searching…" />

				{:else if error}
					<EmptyState message={error} tone="error" />

				{:else if results.length === 0 && query}
					<EmptyState message="No documents found." />

				{:else}
					{#each results as format (format.custom_format_id)}
						<Button
							unstyled
							type="button"
							class="w-full rounded-xl border border-lightgrey px-4 py-3 text-left hover:bg-lightgrey/30"
							onclick={() => {
								onSelect(format);
								reset();
								onClose();
							}}
						>
							<p class="font-medium">
								{format.title}
							</p>
						</Button>
					{/each}
				{/if}
			</div>
	</ModalBody>
</ModalShell>
