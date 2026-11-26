<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import EmptyState from '$lib/components/ui/EmptyState.svelte';
	import type { TextInput } from '$lib/types/userData';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import { searchInputFile } from '../../api/searchInputFile';
	import { tick } from 'svelte';

	// Props
	type Props = {
		open: boolean;
		ownerId: string;
		selectedIds: string[];
		onChange: (ids: string[]) => void;
		onClose: () => void;
	};

	let { open, ownerId, selectedIds, onChange, onClose }: Props = $props();

	// Local state
	let query = $state('');
	let results = $state<TextInput[]>([]);
	let busy = $state(false);
	let error = $state<string | null>(null);

	// Refs
	let inputRefs: Record<string, HTMLButtonElement> = {};

	function setInputRef(node: HTMLButtonElement, id: string) {
		inputRefs[id] = node;
	}

	// Helpers
	function toggle(arr: string[], id: string) {
		return arr.includes(id)
			? arr.filter(x => x !== id)
			: [...arr, id];
	}

	// Search
	async function runSearch() {
		if (!query.trim()) {
			results = [];
			return;
		}

		busy = true;
		error = null;

		try {
			results = await searchInputFile(query); //removed ownerId
		} catch {
			error = 'Failed to search input files.';
		} finally {
			busy = false;
		}
	}

	// Auto-Search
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

	// Scroll to last selected
	$effect(() => {
		if (!selectedIds.length) return;

		const lastId = selectedIds[selectedIds.length - 1];

		(async () => {
			await tick();
			inputRefs[lastId]?.scrollIntoView({
				block: 'center',
				behavior: 'smooth'
			});
		})();
	});

	function forceClose() {
		busy = false;
		error = null;
		query = '';
		results = [];
		onClose();
	}
</script>

<ModalShell open={open} onClose={forceClose}>
	<ModalHeader id="search-input-files-title" title="Search Input Files" onClose={forceClose} />

			<!-- Search -->
	<ModalBody>
			<input
				class="ds-input mb-4 w-full"
				placeholder="Search input files"
				bind:value={query}
			/>

			<!-- Results -->
			<div class="max-h-[400px] overflow-y-auto space-y-2">
				{#if busy}
					<EmptyState message="Searching…" />

				{:else if error}
					<EmptyState message={error} tone="error" />

				{:else if results.length === 0 && query}
					<EmptyState message="No input files found." />

				{:else}
					{#each results as inputFile (inputFile.input_id)}
						<Button
							unstyled
							type="button"
							elementRef={(node) => {
								if (node) setInputRef(node, inputFile.input_id);
							}}
							onclick={() => {
								if (!selectedIds.includes(inputFile.input_id) && selectedIds.length === 3) {
									return;
								}
								const next = toggle(selectedIds, inputFile.input_id);
								onChange(next);
								if (next.length === 3) {
									onClose();
								}
							}}
							class={`w-full rounded-xl border px-4 py-3 text-left transition ${selectedIds.includes(inputFile.input_id) ? 'bg-blue text-offwhite' : ''}`}
						>
							<p class="font-medium truncate">
								{inputFile.filename}
							</p>
						</Button>
					{/each}
				{/if}
			</div>
	</ModalBody>
</ModalShell>
