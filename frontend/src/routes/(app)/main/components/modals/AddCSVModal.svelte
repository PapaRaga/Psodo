<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalFooter from '$lib/components/ui/modal/ModalFooter.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import { uploadPatientsCsv } from '../../api/uploadPatientCSV';

	type Props = {
		open: boolean;
		ownerId: string;
		onClose: () => void;
		onUploaded: (_uploaded: unknown) => void;
	};

	let { open, ownerId, onClose, onUploaded }: Props = $props();

	let busy = $state(false);
	let error = $state<string | null>(null);
	let file: File | null = $state(null);

	const MAX_SIZE = 10 * 1024 * 1024; // 10MB

	$effect(() => {
		if (open) {
			busy = false;
			error = null;
			file = null;
		}
	});

	async function submit(e: SubmitEvent) {
        e.preventDefault();
        error = null;

        if (!file) {
            error = 'Please choose a CSV file.';
            return;
        }

        busy = true;

        try {
            const result = await uploadPatientsCsv(ownerId, file);
            onUploaded(result);
            onClose();
        } catch (err: unknown) {
            error = err instanceof Error ? err.message : 'Upload failed.';
        } finally {
            busy = false;
        }
    }

	function closeModal() {
		onClose();
	}
</script>

<ModalShell open={open} onClose={onClose} ariaLabelledBy="add-csv-title" panelClass="bg-offwhite relative w-[500px] rounded-2xl p-6 shadow-2xl">
	<ModalHeader id="add-csv-title" title="Add CSV File" onClose={closeModal} />

	<ModalBody>
		<ul class="mb-4 space-y-1 text-sm text-darkgrey">
				<li>Please upload one CSV file at a time.</li>
				<li>Supported format: .csv</li>
				<li>Maximum file size: 10 MB</li>
		</ul>

		<form onsubmit={submit} class="grid gap-4">
				<div class="flex flex-col gap-2 truncate">
					<span>Choose CSV file *</span>

					<label
						for="add-csv-input"
						class="flex w-full max-w-full min-w-0 items-center rounded-full overflow-hidden border-2 border-blue px-4 py-2 text-lightgrey"
						title={file ? file.name : 'No file chosen'}
					>
						<span class="block min-w-0 flex-1 truncate">
							{file ? file.name : 'No file chosen'}
						</span>
					</label>

					<input
						id="add-csv-input"
						type="file"
						accept=".csv,text/csv"
						class="sr-only"
						onchange={(e: Event) => {
							const t = e.target as HTMLInputElement;
							const picked = t.files?.[0] ?? null;

							if (!picked) {
								file = null;
								return;
							}

							if (!picked.name.toLowerCase().endsWith('.csv')) {
								error = 'Only CSV files are allowed.';
								file = null;
								t.value = '';
								return;
							}

							if (picked.size > MAX_SIZE) {
								error = `File size exceeds ${MAX_SIZE / (1024 * 1024)} MB.`;
								file = null;
								t.value = '';
								return;
							}

							error = null;
							file = picked;
						}}
					/>
				</div>

				<div role="alert" class="h-2 text-center text-sm">
					{#if error}
						<span class="text-red">{error}</span>
					{/if}
				</div>

				<ModalFooter>
					<Button
						type="button"
						class="bg-red hover:text-red"
						onclick={onClose}
						disabled={busy}
					>
						Cancel
					</Button>

					<Button
						type="submit"
						class="bg-blue hover:text-blue"
						disabled={busy}
					>
						Upload
					</Button>
				</ModalFooter>
		</form>
	</ModalBody>
</ModalShell>
