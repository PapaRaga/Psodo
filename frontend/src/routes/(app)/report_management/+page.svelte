<script lang="ts">
	import { goto } from '$app/navigation';
	import { reportFileUrl, transformReportTo } from '$lib/api/download';
	import Button from '$lib/components/Button.svelte';
	import { download, ensureExt } from '$lib/helpers/reportDownload';
	import { fetchMarkdownPreview } from './helpers/reportManagement';
	import { getReportDisplay, type ReportListItem } from '$lib/types/reportMan';
	import Pencil from 'lucide-svelte/icons/pencil';
	import Search from 'lucide-svelte/icons/search';
	import { untrack } from 'svelte';
	import ReportPreviewModal from './components/ReportPreviewModal.svelte';
	import SearchReportModal from './components/SearchReportModal.svelte';

	// Data from server side load
	const { data } = $props<{ data: { reports: ReportListItem[] } }>();

	// Local state
	let reports = $state<ReportListItem[]>(untrack(() => data.reports || []));
	let active: ReportListItem | null = $state(null);
	let previewOpen = $state(false);
	let previewHtml = $state<string>('');
	let selectedId = $state<string | null>(null);
	let downloadFor = $state<string | null>(null);
	let rsModalOpen = $state(false);
	let renamingId = $state<string | null>(null);
	let renameValue = $state('');
	let isRenaming = $state(false);

	// Open preview modal and load markdown
	async function openPreview(r: ReportListItem) {
		active = r;
		previewOpen = true;
		previewHtml = '';
		previewHtml = await fetchMarkdownPreview(r.report_id);
	}

	// Download handler
	async function clickDownload(type: 'markdown' | 'pdf' | 'docx') {
		const r = active;

		if (!r) {
			alert('Missing report or user.');
			return;
		}

		try {
			// Only transform pdf or docx
			if (type === 'pdf' || type === 'docx') {
				await transformReportTo(r.report_id, type);
			}

			// Use filename
			const base = (r.title ?? getReportDisplay(r).title ?? 'Untitled').trim();
			const fname = ensureExt(base, type);

			const url = reportFileUrl(r.report_id, type);
			await download(url, fname);
		} catch (error: unknown) {
			const message = error instanceof Error ? error.message : String(error);
			alert(`Download failed: ${message}`);
		}
	}

	// Toggle selection
	function toggleSelect(id: string) {
		selectedId = selectedId === id ? null : id;
	}

	// Navigate to editor
	function editReport(r: ReportListItem) {
		goto(`/editor?reportId=${encodeURIComponent(r.report_id)}&mode=manage`);
	}

	// Toggle download menu
	function toggleDownloadMenu(r: ReportListItem, e?: Event) {
		e?.stopPropagation();
		active = r;
		downloadFor = downloadFor === r.report_id ? null : r.report_id;
	}

	// Pick download type
	function pickDownload(type: 'markdown' | 'pdf' | 'docx') {
		if (!active) return;
		clickDownload(type);
		downloadFor = null;
	}

	async function renameReport(reportId: string) {
		if (isRenaming) return;
		isRenaming = true;

		if (!renameValue.trim()) {
			renamingId = null;
			isRenaming = false;
			return;
		}

		try {
			const res = await fetch(`/api/reports/${reportId}/rename`, {
				method: 'PATCH',
				credentials: 'include',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({ filename: renameValue.trim() })
			});

			if (!res.ok) throw new Error('Rename failed');

			const updated = await res.json();

			reports = reports.map((report) =>
				report.report_id === reportId
					? {
							...report,
							title:
								typeof updated?.filename === 'string' && updated.filename
									? updated.filename
									: renameValue.trim()
						}
					: report
			);

			renamingId = null;
		} catch {
			alert('Rename failed');
			renamingId = null;
		} finally {
			isRenaming = false;
		}
	}

	// Close preview modal
	function closeModal() {
		previewOpen = false;
		active = null;
	}
</script>

<!-- Close download on outside click -->
<svelte:window on:click={() => (downloadFor = null)} />

<!-- Page wrapper -->
<div class="flex w-full justify-center">
	<div class="w-full max-w-[1400px]">
		<!-- Header -->
		<div class="mt-10 mb-2 px-3 font-sans text-2xl font-extralight">
			<div class="grid w-full grid-cols-3 items-center">
				<span class="min-w-0 text-left">Filename</span>
				<span class="min-w-0 text-left">Patient</span>
				<span class="justify-self-end">
					<Button
						unstyled
						type="button"
						onclick={() => (rsModalOpen = true)}
						class="h-6 w-6 hover:opacity-70"
						aria-label="Search report"
					>
						<Search class="text-darkgrey h-6 w-6" strokeWidth={2} aria-hidden="true" />
					</Button>
				</span>
			</div>
		</div>

		<!-- Body -->
		<div
			class="border-darkgrey scrollable h-[700px] w-full overflow-y-auto rounded-2xl border text-lg"
			role="list"
			aria-label="Reports"
		>
			{#if reports.length === 0}
				<div class="flex h-full items-center justify-center px-4">
					<p class="text-darkgrey">No reports yet.</p>
				</div>
			{:else}
				<!-- List of reports -->
				{#each reports as r (r.report_id)}
					<div
						role="button"
						tabindex="0"
						onclick={() => toggleSelect(r.report_id)}
						onkeydown={(event) => {
							if (event.key === ' ') {
								event.stopPropagation(); // allow space in input
							}

							if (event.key === 'Enter') {
								event.preventDefault();
								(event.currentTarget as HTMLInputElement).blur();
							}

							if (event.key === 'Escape') {
								renamingId = null;
							}
						}}
						class={`border-darkgrey bg-offwhite text-darkgrey w-full border-b p-4 text-left transition
						${selectedId === r.report_id ? '' : 'hover:brightness-90'}`}
					>
						<div class="flex items-center">
							<span class="flex w-[37%] min-w-0 items-center gap-2">
								{#if renamingId === r.report_id}
									<input
										class="w-full rounded border px-2 py-1 text-sm"
										bind:value={renameValue}
										onclick={(event) => event.stopPropagation()}
										onkeydown={(event) => {
											if (event.key === 'Enter') {
												event.preventDefault();
												(event.currentTarget as HTMLInputElement).blur();
											}

											if (event.key === 'Escape') {
												renamingId = null;
											}
										}}
										onblur={() => renameReport(r.report_id)}
									/>
								{:else}
									<span class="truncate">
										{getReportDisplay(r).title}
									</span>

									<Button
										unstyled
										type="button"
										class="opacity-60 hover:opacity-100"
										onclick={(event) => {
											event.stopPropagation();
											renamingId = r.report_id;
											renameValue = getReportDisplay(r).title;
										}}
										aria-label="Rename report"
									>
										<Pencil
											class="text-darkgrey h-4 w-4"
											strokeWidth={2}
											aria-hidden="true"
										/>
									</Button>
								{/if}
							</span>
							<span class="w-[20%] min-w-0">{getReportDisplay(r).patientLabel}</span>
							<!-- Actions only visible + clickable when selected -->
							<span
								class={`ml-auto flex w-[40%] justify-end gap-2 transition-opacity
                          	${selectedId === r.report_id ? 'opacity-100' : 'pointer-events-none opacity-0'}`}
							>
								<!-- Preview -->
								<Button
									class="bg-blue hover:text-blue"
									onclick={(e) => {
										e.stopPropagation();
										openPreview(r);
									}}>Preview</Button
								>
								<!-- Editor -->
								<Button
									class="bg-red hover:text-red"
									onclick={(e) => {
										e.stopPropagation();
										editReport(r);
									}}>Edit</Button
								>
								<!-- Download dropdown -->
								<div class="relative">
									<Button
										aria-haspopup="menu"
										aria-expanded={downloadFor === r.report_id}
										aria-controls={`dl-${r.report_id}`}
										class="bg-blue hover:text-blue"
										onclick={(e) => toggleDownloadMenu(r, e)}
									>
										Download
									</Button>

									{#if downloadFor === r.report_id}
										<ul
											id={`dl-${r.report_id}`}
											role="menu"
											class="border-lightgrey absolute top-full right-0 z-50 mt-2 w-44 overflow-hidden rounded-xl border text-sm shadow-xl"
										>
											<li role="none">
												<Button
													unstyled
													role="menuitem"
													type="button"
													class="bg-offwhite block w-full px-4 py-2 text-left hover:brightness-90"
													onclick={() => pickDownload('pdf')}
												>
													PDF
												</Button>
											</li>
											<li role="none">
												<Button
													unstyled
													role="menuitem"
													type="button"
													class="bg-offwhite block w-full px-4 py-2 text-left hover:brightness-90"
													onclick={() => pickDownload('docx')}
												>
													DOCX
												</Button>
											</li>
											<li role="none">
												<Button
													unstyled
													role="menuitem"
													type="button"
													class="bg-offwhite block w-full px-4 py-2 text-left hover:brightness-90"
													onclick={() => pickDownload('markdown')}
												>
													Markdown
												</Button>
											</li>
										</ul>
									{/if}
								</div>
							</span>
						</div>
					</div>
				{/each}
			{/if}
		</div>
	</div>
</div>

<ReportPreviewModal open={previewOpen} {previewHtml} onClose={closeModal} />

<!-- Modals -->
<SearchReportModal
	open={rsModalOpen}
	ownerId={data.userId}
	onClose={() => (rsModalOpen = false)}
	onSelect={(report) => {
		selectedId = report.report_id;
		rsModalOpen = false;
	}}
/>
