<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalFooter from '$lib/components/ui/modal/ModalFooter.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import { uploadTextInput } from '../../api/createTextInput';
	import type { TextInputResponse } from '$lib/types/textInput';

	// Props
	type Props = {
		open: boolean;
		ownerId: string;
		patientId?: string | null;
		onClose: () => void;
		onUploaded: (f: TextInputResponse) => void;
	};

	// Local state
	let { open, ownerId, patientId = null, onClose, onUploaded }: Props = $props();
	let busy = $state(false);
	let error = $state<string | null>(null);
	let file: File | null = $state(null);
	const MAX_SIZE = 10 * 1024 * 1024; // 10 MB

	// Fresh state whenever the modal opens
	$effect(() => {
		if (open) {
			busy = false;
			error = null;
			file = null;
		}
	});

	// Handle form submission
	async function submit(e: SubmitEvent) {
		e.preventDefault();
		error = null;
		if (!file) {
			error = 'Please choose a file.';
			return;
		}
		busy = true;
		try {
			const created = await uploadTextInput(ownerId, file, patientId);
			onUploaded(created);
			onClose();
		} catch (err: unknown) {
			error = err instanceof Error ? err.message : 'Upload failed. Please try again.';
		} finally {
			busy = false;
		}
	}

	function closeModal() {
		onClose();
	}
</script>

<ModalShell open={open} onClose={onClose} ariaLabelledBy="add-file-title" panelClass="bg-offwhite relative w-[500px] rounded-2xl p-6 shadow-2xl">
	<ModalHeader id="add-file-title" title="Add file" onClose={closeModal} />

	<ModalBody>
		<!-- Instructions -->
		<ul class="mb-4 space-y-1 text-sm text-darkgrey" aria-label="Upload rules">
				<li>Please upload one file at a time.</li>
				<li>Supported formats: .txt, .pdf, .docx, .md</li>
				<li>Maximum file size: 10 MB</li>
		</ul>

		<!-- Form -->
		<form onsubmit={submit} class="grid gap-4">
				<div class="flex flex-col gap-2 truncate">
					<span>Choose file *</span>

					<!-- The visible button -->
					<label
						for="add-file-input"
						class="flex w-full max-w-full min-w-0 items-center rounded-full overflow-hidden border-2 border-blue px-4 py-2 text-lightgrey"
						title={file ? file.name : 'No file chosen'}
					>
						<span class="block min-w-0 flex-1 truncate">
							{file ? file.name : 'No file chosen'}
						</span>
					</label>

					<!-- The real input -->
					<input
						id="add-file-input"
						type="file"
						accept=".txt,.pdf,.docx,.md"
						class="sr-only"
						onchange={(e: Event) => {
						const t = e.target as HTMLInputElement;
						const picked = t.files && t.files[0] ? t.files[0] : null;

						if (!picked) {
							file = null;
							return;
						}

						if (picked.size > MAX_SIZE) {
							error = `File size exceeds the maximum of ${MAX_SIZE / (1024 * 1024)} MB.`;
							file = null;
							t.value = ''; // clear input so they can repick
							return;
						}

						error = null;

						file = picked;
						}}
					/>
				</div>

				<!-- Errors -->
				<div role="alert" class="h-2 text-center text-sm">
					{#if error}
					    <span class="text-red">{error}</span>
					{/if}
				  </div>

				<!-- Actions -->
				<ModalFooter>
					<Button type="button" class="bg-red hover:text-red" onclick={onClose} disabled={busy}>Cancel</Button>
					<Button type="submit" class="bg-blue hover:text-blue" disabled={busy}>Upload</Button>
				</ModalFooter>
		</form>
	</ModalBody>
</ModalShell>
