<script lang="ts">
	import { goto } from '$app/navigation';
	import { reportFileUrl, transformReportTo } from '$lib/api/download';
	import Button from '$lib/components/Button.svelte';
	import { download, ensureExt } from '$lib/helpers/reportDownload';
	import { formatTimestamp } from '$lib/utils/dates';
	import type { EditablePatient, PatientLite } from '$lib/types/patient';
	import type { TextInput, Patient } from '$lib/types/userData';
	import type { TextInputResponse } from '$lib/types/textInput';
	import { getPatients } from '../main/api/getPatients';
	import AddPatientModal from '../main/components/modals/AddPatientModal.svelte';
	import AddTextInputModal from '../main/components/modals/AddTextInputModal.svelte';
	import SearchPatientModal from '../main/components/modals/SearchPatientModal.svelte';
	import ReportPreviewModal from '../report_management/components/ReportPreviewModal.svelte';
	import { fetchMarkdownPreview } from '../report_management/helpers/reportManagement';
	import Pencil from 'lucide-svelte/icons/pencil';
	import Plus from 'lucide-svelte/icons/plus';
	import Search from 'lucide-svelte/icons/search';
	import { untrack } from 'svelte';

	type ReportRow = {
		report_id: string;
		patient_id?: string;
		filename?: string | null;
		title: string;
	};

	const { data } = $props<{
		data: {
			userId: string;
			patients: Patient[];
			inputs: TextInput[];
			reports: ReportRow[];
		};
	}>();

	let patients = $state<Patient[]>(untrack(() => data.patients ?? []));
	let inputs = $state<TextInput[]>(untrack(() => data.inputs ?? []));
	let reports = $state<ReportRow[]>(untrack(() => data.reports ?? []));
	let selectedPatientId = $state<string | null>(untrack(() => data.patients?.[0]?.patient_id ?? null));

	let activeTab = $state<'files' | 'reports'>('files');

	let patientQuery = $state('');
	let fileQuery = $state('');
	let reportQuery = $state('');
	let selectedReportId = $state<string | null>(null);
	let downloadFor = $state<string | null>(null);
	let previewOpen = $state(false);
	let previewHtml = $state('');
	let reportActionError = $state('');

	let addPatientOpen = $state(false);
	let editPatientOpen = $state(false);
	let searchPatientOpen = $state(false);
	let addFileOpen = $state(false);

	const selectedPatient = $derived(
		patients.find((patient) => patient.patient_id === selectedPatientId) ?? null
	);

	const editableSelectedPatient = $derived<EditablePatient | null>(
		selectedPatient
			? {
					patient_id: selectedPatient.patient_id,
					fname: selectedPatient.fname,
					lname: selectedPatient.lname,
					dob: selectedPatient.dob ?? '',
					patient_email_address: selectedPatient.patient_email_address ?? '',
					patient_phone_number: selectedPatient.patient_phone_number ?? ''
				}
			: null
	);

	const visiblePatients = $derived(
		(() => {
			const query = patientQuery.trim().toLowerCase();
			if (!query) return patients;
			return patients.filter((patient) =>
				`${patient.fname} ${patient.lname}`.toLowerCase().includes(query)
			);
		})()
	);

	const selectedPatientFiles = $derived(
		(() => {
			if (!selectedPatientId) return [];
			return inputs.filter(
				(input) =>
					String(input.patient_id ?? '') === String(selectedPatientId) &&
					(!input.input_type || input.input_type === 'text')
			);
		})()
	);

	const visibleFiles = $derived(
		(() => {
			const query = fileQuery.trim().toLowerCase();
			if (!query) return selectedPatientFiles;
			return selectedPatientFiles.filter((input) =>
				input.filename.toLowerCase().includes(query)
			);
		})()
	);

	const selectedPatientReports = $derived(
		(() => {
			if (!selectedPatientId) return [];
			return reports.filter(
				(report) => String(report.patient_id ?? '') === String(selectedPatientId)
			);
		})()
	);

	const visibleReports = $derived(
		(() => {
			const query = reportQuery.trim().toLowerCase();
			if (!query) return selectedPatientReports;
			return selectedPatientReports.filter((report) =>
				report.title.toLowerCase().includes(query)
			);
		})()
	);

	async function refreshPatients() {
		patients = await getPatients();
	}

	function selectPatient(patientId: string) {
		selectedPatientId = selectedPatientId === patientId ? null : patientId;
		fileQuery = '';
		reportQuery = '';
		reportActionError = '';
		selectedReportId = null;
		downloadFor = null;
	}

	function setTab(tab: 'files' | 'reports') {
		activeTab = tab;
		reportActionError = '';
		downloadFor = null;
	}

	async function handlePatientSaved(patient: PatientLite | null) {
		await refreshPatients();
		if (patient?.patient_id) selectedPatientId = patient.patient_id;
	}

	function handlePatientPicked(patient: PatientLite) {
		selectedPatientId = patient.patient_id;
	}

	function handleUploadedFile(file: TextInputResponse) {
		inputs = [
			{
				input_id: file.input_id,
				filename: file.filename,
				timestamp: file.timestamp,
				patient_id: selectedPatientId,
				input_type: 'text'
			},
			...inputs
		];
	}

	async function openPreview(report: ReportRow) {
		reportActionError = '';
		previewOpen = true;
		previewHtml = '';
		previewHtml = await fetchMarkdownPreview(report.report_id);
	}

	function editReport(report: ReportRow) {
		goto(`/editor?reportId=${encodeURIComponent(report.report_id)}&mode=manage`);
	}

	function toggleDownloadMenu(reportId: string, event?: Event) {
		event?.stopPropagation();
		downloadFor = downloadFor === reportId ? null : reportId;
	}

	async function clickDownload(report: ReportRow, type: 'markdown' | 'pdf' | 'docx') {
		reportActionError = '';
		try {
			if (type === 'pdf' || type === 'docx') {
				await transformReportTo(report.report_id, type);
			}

			const base = (report.title ?? 'Untitled').trim();
			const fileName = ensureExt(base, type);
			await download(reportFileUrl(report.report_id, type), fileName);
		} catch (error: unknown) {
			reportActionError =
				error instanceof Error ? `Download failed: ${error.message}` : 'Download failed.';
		}
	}

	function pickDownload(report: ReportRow, type: 'markdown' | 'pdf' | 'docx') {
		void clickDownload(report, type);
		downloadFor = null;
	}
</script>

<svelte:window on:click={() => (downloadFor = null)} />

<div class="h-[calc(100dvh-65px)] w-full">
	<div class="grid h-full w-full grid-cols-[330px_1fr]">
		<section class="border-darkgrey bg-offwhite flex min-h-0 flex-col border-r">
			<div class="border-darkgrey flex h-[112px] flex-col border-b p-3">
				<div class="mb-2 flex items-center justify-between">
					<h2 class="text-xl font-light">Patients</h2>
					<div class="flex items-center gap-2">
						<Button
							unstyled
							type="button"
							class="h-7 w-7 hover:opacity-70"
							onclick={() => (searchPatientOpen = true)}
							aria-label="Search patient"
						>
							<Search class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
						</Button>
						<Button
							unstyled
							type="button"
							class="h-7 w-7 hover:opacity-70"
							onclick={() => (addPatientOpen = true)}
							aria-label="Add patient"
						>
							<Plus class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
						</Button>
						<Button
							unstyled
							type="button"
							class="h-7 w-7 hover:opacity-70 disabled:opacity-30"
							onclick={() => (editPatientOpen = true)}
							disabled={!selectedPatient}
							aria-label="Edit selected patient"
						>
							<Pencil class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
						</Button>
					</div>
				</div>

				<input
					class="ds-input w-full"
					placeholder="Search patients by name"
					bind:value={patientQuery}
				/>
			</div>

			<div class="scrollable flex-1 overflow-y-auto">
				{#if patients.length === 0}
					<div class="flex h-full items-center justify-center px-4">
						<p class="text-darkgrey">No patients yet.</p>
					</div>
				{:else if visiblePatients.length === 0}
					<div class="flex h-full items-center justify-center px-4">
						<p class="text-darkgrey">No patients found.</p>
					</div>
				{:else}
					{#each visiblePatients as patient (patient.patient_id)}
						<Button
							unstyled
							type="button"
							class={`border-darkgrey w-full border-b px-4 py-3 text-left text-base transition ${
								selectedPatientId === patient.patient_id
									? 'bg-blue text-offwhite'
									: 'bg-offwhite text-darkgrey hover:brightness-95'
							}`}
							onclick={() => selectPatient(patient.patient_id)}
						>
							{patient.fname} {patient.lname}
						</Button>
					{/each}
				{/if}
			</div>
		</section>

		<section class="bg-offwhite flex min-h-0 flex-col">
			<div class="border-darkgrey flex h-[112px] flex-col border-b p-3">
				<div class="mb-2 flex items-center justify-between gap-3">
					<h2 class="truncate text-xl font-light">
						{selectedPatient
							? `${selectedPatient.fname} ${selectedPatient.lname}`
							: 'Select a patient'}
					</h2>

					<div class="ui-segmented-control flex items-center rounded-full p-1">
						<Button
							unstyled
							type="button"
							class={`rounded-full px-3 py-1 text-sm ${
								activeTab === 'files'
									? 'bg-blue text-offwhite'
									: 'text-darkgrey ui-segmented-option'
							}`}
							onclick={() => setTab('files')}
						>
							Files
						</Button>
						<Button
							unstyled
							type="button"
							class={`rounded-full px-3 py-1 text-sm ${
								activeTab === 'reports'
									? 'bg-blue text-offwhite'
									: 'text-darkgrey ui-segmented-option'
							}`}
							onclick={() => setTab('reports')}
						>
							Reports
						</Button>
					</div>
				</div>

				{#if activeTab === 'files'}
					<div class="flex items-center gap-2">
						<input
							class="ds-input w-full disabled:opacity-50"
							placeholder="Search selected patient's files"
							bind:value={fileQuery}
							disabled={!selectedPatient}
						/>
						<Button
							unstyled
							type="button"
							class="h-7 w-7 shrink-0 hover:opacity-70 disabled:opacity-30"
							onclick={() => (addFileOpen = true)}
							disabled={!selectedPatient}
							aria-label="Add file to selected patient"
						>
							<Plus class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
						</Button>
					</div>
				{:else}
					<input
						class="ds-input w-full disabled:opacity-50"
						placeholder="Search selected patient's reports"
						bind:value={reportQuery}
						disabled={!selectedPatient}
					/>
				{/if}
			</div>

			{#if activeTab === 'reports' && reportActionError}
				<p class="text-red px-4 pt-2 text-sm" role="alert">{reportActionError}</p>
			{/if}

			<div class="scrollable flex-1 overflow-y-auto">
				{#if !selectedPatient}
					<div class="flex h-full items-center justify-center px-4">
						<p class="text-darkgrey">
							Select a patient to view {activeTab === 'files' ? 'files' : 'reports'}.
						</p>
					</div>
				{:else if activeTab === 'files'}
					{#if selectedPatientFiles.length === 0}
						<div class="flex h-full items-center justify-center px-4">
							<p class="text-darkgrey">No files yet for this patient.</p>
						</div>
					{:else if visibleFiles.length === 0}
						<div class="flex h-full items-center justify-center px-4">
							<p class="text-darkgrey">No files found.</p>
						</div>
					{:else}
						{#each visibleFiles as inputFile (inputFile.input_id)}
							<div
								class="border-darkgrey bg-offwhite text-darkgrey border-b px-4 py-3"
							>
								<div class="min-w-0">
									<p class="truncate">{inputFile.filename}</p>
									<p class="text-sm opacity-70">
										{formatTimestamp(inputFile.timestamp).date}
										{formatTimestamp(inputFile.timestamp).time}
									</p>
								</div>
							</div>
						{/each}
					{/if}
				{:else}
					{#if selectedPatientReports.length === 0}
						<div class="flex h-full items-center justify-center px-4">
							<p class="text-darkgrey">No reports yet for this patient.</p>
						</div>
					{:else if visibleReports.length === 0}
						<div class="flex h-full items-center justify-center px-4">
							<p class="text-darkgrey">No reports found.</p>
						</div>
					{:else}
						{#each visibleReports as report (report.report_id)}
							<div
								role="button"
								tabindex="0"
								class="border-darkgrey bg-offwhite text-darkgrey w-full border-b px-4 py-3 text-left"
								onclick={() => (selectedReportId = selectedReportId === report.report_id ? null : report.report_id)}
								onkeydown={(event) => {
									if (event.key === 'Enter') {
										event.preventDefault();
										selectedReportId = selectedReportId === report.report_id ? null : report.report_id;
									}
								}}
							>
								<div class="flex items-center justify-between gap-4">
									<div class="min-w-0">
										<p class="truncate">{report.title}</p>
										{#if report.filename}
											<p class="text-sm opacity-70">{report.filename}</p>
										{/if}
									</div>

									<div
										class={`flex items-center gap-2 transition-opacity ${
											selectedReportId === report.report_id
												? 'opacity-100'
												: 'pointer-events-none opacity-0'
										}`}
									>
										<Button
											class="bg-blue hover:text-blue"
											onclick={(event) => {
												event.stopPropagation();
												openPreview(report);
											}}
										>
											Preview
										</Button>
										<Button
											class="bg-red hover:text-red"
											onclick={(event) => {
												event.stopPropagation();
												editReport(report);
											}}
										>
											Edit
										</Button>
										<div class="relative">
											<Button
												class="bg-blue hover:text-blue"
												aria-haspopup="menu"
												aria-expanded={downloadFor === report.report_id}
												onclick={(event) => toggleDownloadMenu(report.report_id, event)}
											>
												Download
											</Button>

											{#if downloadFor === report.report_id}
												<ul
													role="menu"
													class="border-lightgrey absolute top-full right-0 z-50 mt-2 w-40 overflow-hidden rounded-xl border text-sm shadow-xl"
												>
													<li role="none">
														<Button
															unstyled
															role="menuitem"
															type="button"
															class="bg-offwhite block w-full px-4 py-2 text-left hover:brightness-90"
															onclick={() => pickDownload(report, 'pdf')}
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
															onclick={() => pickDownload(report, 'docx')}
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
															onclick={() => pickDownload(report, 'markdown')}
														>
															Markdown
														</Button>
													</li>
												</ul>
											{/if}
										</div>
									</div>
								</div>
							</div>
						{/each}
					{/if}
				{/if}
			</div>
		</section>
	</div>
</div>

<AddPatientModal
	open={addPatientOpen}
	ownerId={data.userId}
	onClose={() => (addPatientOpen = false)}
	onSaved={handlePatientSaved}
/>

<AddPatientModal
	open={editPatientOpen}
	mode="edit"
	ownerId={data.userId}
	patient={editableSelectedPatient}
	onClose={() => (editPatientOpen = false)}
	onSaved={handlePatientSaved}
/>

<SearchPatientModal
	open={searchPatientOpen}
	ownerId={data.userId}
	onClose={() => (searchPatientOpen = false)}
	onSelect={handlePatientPicked}
/>

<AddTextInputModal
	open={addFileOpen}
	ownerId={data.userId}
	patientId={selectedPatientId}
	onClose={() => (addFileOpen = false)}
	onUploaded={handleUploadedFile}
/>

<ReportPreviewModal
	open={previewOpen}
	{previewHtml}
	onClose={() => {
		previewOpen = false;
		previewHtml = '';
	}}
/>
