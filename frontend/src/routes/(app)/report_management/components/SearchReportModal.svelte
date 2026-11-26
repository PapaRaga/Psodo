<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import EmptyState from '$lib/components/ui/EmptyState.svelte';
	import type { ReportResponse } from '$lib/types/reportMan';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import { searchReport } from '../api/searchReport';

	type Props = {
		open: boolean;
		ownerId: string;
		onClose: () => void;
		onSelect: (r: ReportResponse) => void;
	};

	let { open, ownerId, onClose, onSelect }: Props = $props();

	let query = $state('');
	let results = $state<ReportResponse[]>([]);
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
			results = await searchReport(query); //removed ownerId
		} catch {
			error = 'Failed to search reports.';
		} finally {
			busy = false;
		}
	}

	let searchTimeout: ReturnType<typeof setTimeout>;

    $effect(() => {
        if (!open) return;

        clearTimeout(searchTimeout);

        if (!query.trim()) {
            results = [];
            return;
        }

        searchTimeout = setTimeout(() => {
            runSearch();
        }, 300);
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

<ModalShell open={open} onClose={onClose}>
	<ModalHeader id="search-report-title" title="Search Report" onClose={closeModal} />

	<ModalBody>
			<input
				class="ds-input mb-4 w-full"
				placeholder="Search by filename"
				bind:value={query}
			/>

			<div class="max-h-[400px] overflow-y-auto space-y-2">
				{#if busy}
					<EmptyState message="Searching…" />
				{:else if error}
					<EmptyState message={error} tone="error" />
				{:else if results.length === 0 && query}
					<EmptyState message="No reports found." />
				{:else}
					{#each results as report (report.report_id)}
						<Button
							unstyled
							class="w-full rounded-xl border px-4 py-3 text-left hover:bg-lightgrey/30"
							onclick={() => {
								onSelect(report);
								reset();
								onClose();
							}}
						>
							{report.filename}
						</Button>
					{/each}
				{/if}
			</div>
	</ModalBody>
</ModalShell>
