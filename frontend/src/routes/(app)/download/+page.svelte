<!-- src/routes/(app)/download/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { transformReportTo, reportFileUrl } from '$lib/api/download';
	import { getReport, renameFile } from '$lib/api/manageReport';
	import Button from '$lib/components/Button.svelte';
	import { download, ensureExt, filepathForType, stripExt } from '$lib/helpers/reportDownload';
	import { requireReport } from '$lib/helpers/guards';
	import { reportId } from '$lib/stores/report';
	import { selections } from '$lib/stores/selections';
	import { session } from '$lib/stores/session';
	import CircleCheck from 'lucide-svelte/icons/circle-check';

	// Local state
	let selectedType = $state<'markdown' | 'pdf' | 'docx' | null>(null);
	let nameInput = $state<string>('');
	let saving = $state(false);
	let errorMessage = $state<string>('');

	// Redirect to main if no report
	if (!requireReport()) {
		goto('/main');
	}

	// Navigation
	function restart() {
		selections.reset();
		reportId.set(null);
		goto('/main');
	}

	// Pick download type
	async function pickDownload(type: 'markdown' | 'pdf' | 'docx') {
		selectedType = type;
		errorMessage = '';

		try {
			const id = $reportId as string;
			const data = await getReport(id);
			nameInput =
				stripExt(data.filename ?? '') || ($selections.reportType?.title ?? 'Untitled'); // Prefill name input
		} catch {
			nameInput = $selections.reportType?.title ?? 'Untitled';
		}
	}

	// Save changes and download
	async function saveAndDownload() {
		const id = $reportId as string;
		const user = $session;
		const type = selectedType;

		if (!user || !id || !type) {
			alert('Missing report, user, or file type.');
			return;
		}

		saving = true;
		errorMessage = '';

		try {
			// Transform if needed
			if (type === 'pdf' || type === 'docx') {
				await transformReportTo(id, type);
			}

			// Refresh metadata to get the latest paths
			const data = await getReport(id);

			// Rename if needed
			const filepath = filepathForType(data, type);
			if (!filepath) throw new Error('File not found. Try again.');
			const currentName = stripExt(data.filename ?? '');
			const fullName = ensureExt((nameInput || currentName || 'Untitled').trim(), type);

			// Only rename if it actually changed
			if (fullName !== ensureExt(currentName, type)) {
				await renameFile(id, type, filepath, fullName);
			}

			// Download: server figures out the path from ids & type
			const url = reportFileUrl(id, type); //removed user.user_id
			await download(url, fullName);
		} catch (error: unknown) {
			errorMessage = error instanceof Error ? error.message : String(error);
		} finally {
			saving = false;
		}
	}
</script>

<!-- Page wrapper -->
<div class="grid h-[700px] place-items-center px-4">
	<!-- Card -->
	<div class="w-[600px]">
		<!-- Success header -->
		<header class="mb-10 flex items-center gap-3">
			<CircleCheck
				class="mr-2 h-15 w-15 text-[#204f39]"
				strokeWidth={1.7}
				aria-hidden="true"
			/>
			<div>
				<h1 class="mb-2 font-sans text-3xl font-extralight">Your report is ready!</h1>
				<p class="text-darkgrey text-md">
					<span>{$selections.reportType?.title}</span>
				</p>
			</div>
		</header>

		<!-- Choose file type -->
		<div class="mb-4">
			<label for="filetype" class="mb-2 block text-sm">Choose file type</label>
			<select
				id="filetype"
				class="border-lightgrey w-full rounded-xl border bg-white px-3 py-2"
				onchange={(e) => {
					const v = (e.target as HTMLSelectElement).value as 'pdf' | 'docx' | 'markdown';
					pickDownload(v);
				}}
				aria-describedby="filetype-help"
			>
				<option value="" selected disabled>Select...</option>
				<option value="pdf">PDF</option>
				<option value="docx">DOCX</option>
				<option value="markdown">Markdown</option>
			</select>
		</div>

		<!-- Rename file -->
		<div class="border-lightgrey mt-4 rounded-2xl border p-4">
			<label for="fname" class="mb-2 block text-sm">File name</label>
			<input
				id="fname"
				class="border-lightgrey bg-offwhite w-full rounded-xl border px-3 py-2"
				type="text"
				bind:value={nameInput}
				spellcheck="false"
				aria-describedby="fname-help"
				disabled={!selectedType}
			/>
			<p id="fname-help" class="text-darkgrey mt-1 text-sm">
				{#if selectedType}
					Do not include extension.
				{:else}
					Choose a file type first to enable renaming.
				{/if}
			</p>

			{#if errorMessage}
				<p class="text-red mt-2 text-sm" role="alert" aria-live="polite">
					{errorMessage}
				</p>{/if}
		</div>

		<!-- Buttons -->
		<div class="mt-6 grid grid-cols-2 gap-4">
			<Button
				class={`bg-blue hover:text-blue w-full ${!selectedType || saving ? 'pointer-events-none opacity-50' : ''}`}
				disabled={!selectedType || saving}
				onclick={saveAndDownload}
			>
				{saving ? 'Saving…' : 'Save & download'}
			</Button>

			<Button
				type="button"
				class="bg-blue hover:text-blue w-full"
				disabled={saving}
				onclick={restart}>New report</Button
			>
		</div>
	</div>
</div>
