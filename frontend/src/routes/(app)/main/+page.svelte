<!-- src/routes/(app)/main/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { formatTimestamp } from '$lib/utils/dates';
	import Button from '$lib/components/Button.svelte';
	import { deletePatient } from './api/deletePatient';
	import { getPatients } from './api/getPatients';
	import { commitSelections } from './helpers/commitSelections';
	import { toggle, toggleMulti } from './helpers/toggle';
	import { selections } from '$lib/stores/selections';
	import type { EditablePatient, PatientLite } from '$lib/types/patient';
	import type { ReportFormat } from '$lib/types/reportFormat';
	import type { TextInputResponse } from '$lib/types/textInput';
	import { tick, untrack } from 'svelte';
	import PatientPanel from './components/PatientPanel.svelte';
	import FormatPanel from './components/FormatPanel.svelte';
	import FilesPanel from './components/FilesPanel.svelte';
	import MainModals from './components/MainModals.svelte';

	// Data from server side load
	const { data } = $props();

	// Local state variables
	let patients = $state(untrack(() => data.patients));
	let formats = $state(untrack(() => data.formats));
	let inputs = $state(untrack(() => data.inputs));

	let selectedPatientId = $state<string>('');
	let selectedFormatId = $state<string>('');
	let selectedInputIds = $state<string[]>([]);
	let patientRefs: Record<string, HTMLButtonElement> = {};
	let customFormatRefs: Record<string, HTMLButtonElement> = {};

	let errorMessage = $state<string>('');
	let pModalOpen = $state(false);
	let tModalOpen = $state(false);
	let psModalOpen = $state(false);
	let rfModalOpen = $state(false);
	let fModalOpen = $state(false);

	// Edit and Delete patient context menu
	let contextMenuOpen = $state(false);
	let contextMenuX = $state(0);
	let contextMenuY = $state(0);
	let contextPatientId = $state<string | null>(null);

	// Used for patient deletion
	let confirmDeleteOpen = $state(false);
	let patientToDeleteId = $state<string | null>(null);

	// Used for patient editing
	let editingPatient = $state<EditablePatient | null>(null);
	let editModalOpen = $state(false);

	function requestDelete(patientId: string) {
		patientToDeleteId = patientId;
		confirmDeleteOpen = true;
	}

	async function confirmDelete() {
		if (!patientToDeleteId) return;

		try {
			await deletePatient(patientToDeleteId); // deleted data.userId

			patients = patients.filter(
				(p: { patient_id: string | null }) => p.patient_id !== patientToDeleteId
			);

			if (selectedPatientId === patientToDeleteId) {
				selectedPatientId = '';
			}
		} catch {
			errorMessage = 'Patient cannot be deleted because reports about him/her exist!';
		} finally {
			confirmDeleteOpen = false;
			contextMenuOpen = false;
			patientToDeleteId = null;
		}
	}

	$effect(() => {
		if (!selectedPatientId) return;

		(async () => {
			await tick();

			patientRefs[selectedPatientId]?.scrollIntoView({
				block: 'center',
				behavior: 'smooth'
			});
		})();
	});

	$effect(() => {
		if (!selectedFormatId) return;

		(async () => {
			await tick();

			customFormatRefs[selectedFormatId]?.scrollIntoView({
				block: 'center',
				behavior: 'smooth'
			});
		})();
	});

	// Rehydrate selections from store on update
	$effect(() => {
		const sel = $selections;
		if (sel?.patient?.id) selectedPatientId = sel.patient.id;
		if (sel?.reportType?.id) selectedFormatId = sel.reportType.id;
		selectedInputIds = Array.isArray(sel?.textInputs) ? sel!.textInputs.map((i) => i.id) : [];
	});

	function setPatientRef(node: HTMLButtonElement, id: string) {
		patientRefs[id] = node;
	}

	function setReportFormatRef(node: HTMLButtonElement, id: string) {
		customFormatRefs[id] = node;
	}

	function openPatientContextMenu(event: MouseEvent, patientId: string) {
		event.preventDefault();
		contextMenuX = event.clientX;
		contextMenuY = event.clientY;
		contextPatientId = patientId;
		contextMenuOpen = true;
	}

	function handleContextMenuEdit() {
		const patient = patients.find(
			(entry: { patient_id: string | null }) => entry.patient_id === contextPatientId
		);

		if (!patient) return;

		editingPatient = {
			patient_id: patient.patient_id,
			fname: patient.fname,
			lname: patient.lname,
			dob: patient.dob ?? '',
			patient_email_address: patient.patient_email_address ?? '',
			patient_phone_number: patient.patient_phone_number ?? ''
		};
		editModalOpen = true;
		contextMenuOpen = false;
	}

	function handleContextMenuDelete() {
		if (!contextPatientId) return;
		requestDelete(contextPatientId);
	}

	async function handlePatientSaved(patient: PatientLite | null) {
		if (patient) {
			patients = [patient, ...patients];
			return;
		}

		patients = await getPatients();
	}

	function handleEditedPatientSaved(updated: PatientLite | null) {
		if (!updated) return;

		patients = patients.map((patient) =>
			patient.patient_id === updated.patient_id ? updated : patient
		);
	}

	function handleTextInputUploaded(textInput: TextInputResponse) {
		inputs = [textInput, ...inputs];
	}

	function handlePatientSelected(patient: PatientLite) {
		selectedPatientId = patient.patient_id;
		psModalOpen = false;
	}

	function handleReportFormatSelected(format: ReportFormat) {
		selectedFormatId = format.custom_format_id;
		rfModalOpen = false;
	}

	// Commit current selections and navigate to summary page
	function handleNext() {
		const res = commitSelections({
			patients,
			formats,
			inputs,
			selectedPatientId,
			selectedFormatId,
			selectedInputIds
		});

		if (!res.ok) {
			errorMessage = res.message;
			return;
		}
		goto('/summary');
	}

	// Shared panel classes
	const panelClasses = `
		h-[500px]
		w-[450px]
		text-lg
	`;

	// Shared button classes
	const buttonClasses = `
		border-darkgrey
		w-full
		border-b
		p-3
		text-left
	`;
</script>

<!-- Page Wrapper -->
<div class="page-container flex flex-col items-center pt-20">
	<!-- Panel Grid Form-->
	<form
		onsubmit={(e) => {
			e.preventDefault();
			handleNext();
		}}
		class="grid grid-cols-3 gap-x-16"
	>
		<PatientPanel
			{patients}
			{selectedPatientId}
			{panelClasses}
			{buttonClasses}
			{setPatientRef}
			onOpenSearch={() => (psModalOpen = true)}
			onOpenAdd={() => (pModalOpen = true)}
			onSelectPatient={(patientId) =>
				(selectedPatientId = toggle(selectedPatientId, patientId))}
			onOpenContextMenu={openPatientContextMenu}
		/>

		<FormatPanel
			{formats}
			{selectedFormatId}
			{panelClasses}
			{buttonClasses}
			{setReportFormatRef}
			onOpenSearch={() => (rfModalOpen = true)}
			onSelectFormat={(formatId) => (selectedFormatId = toggle(selectedFormatId, formatId))}
		/>

		<FilesPanel
			{inputs}
			{selectedInputIds}
			{panelClasses}
			{buttonClasses}
			{formatTimestamp}
			onOpenSearch={() => (fModalOpen = true)}
			onOpenAdd={() => (tModalOpen = true)}
			onToggleInput={(inputId) => (selectedInputIds = toggleMulti(selectedInputIds, inputId))}
		/>

		<!-- Error handling -->
		<div class="col-span-3 mt-8 flex min-h-5 items-center justify-center">
			{#if errorMessage}
				<p class="text-red text-sm" role="alert">{errorMessage}</p>
			{/if}
		</div>

		<!-- Next Button -->
		<div class="col-span-3 mt-8 flex justify-center">
			<Button type="submit" class="bg-blue hover:text-blue">Next</Button>
		</div>
	</form>

	<MainModals
		ownerId={data.userId}
		{contextMenuOpen}
		{contextMenuX}
		{contextMenuY}
		{confirmDeleteOpen}
		{editingPatient}
		{editModalOpen}
		patientModalOpen={pModalOpen}
		textInputModalOpen={tModalOpen}
		searchPatientModalOpen={psModalOpen}
		searchReportFormatModalOpen={rfModalOpen}
		searchInputFilesModalOpen={fModalOpen}
		{selectedInputIds}
		onCloseContextMenu={() => (contextMenuOpen = false)}
		onEditFromContextMenu={handleContextMenuEdit}
		onDeleteFromContextMenu={handleContextMenuDelete}
		onCancelDelete={() => {
			confirmDeleteOpen = false;
			patientToDeleteId = null;
		}}
		onConfirmDelete={confirmDelete}
		onClosePatientModal={() => (pModalOpen = false)}
		onSavedPatient={handlePatientSaved}
		onCloseEditModal={() => {
			editModalOpen = false;
			editingPatient = null;
		}}
		onSavedEditPatient={handleEditedPatientSaved}
		onCloseTextInputModal={() => (tModalOpen = false)}
		onUploadedTextInput={handleTextInputUploaded}
		onCloseSearchPatientModal={() => (psModalOpen = false)}
		onSelectPatient={handlePatientSelected}
		onCloseSearchReportFormatModal={() => (rfModalOpen = false)}
		onSelectReportFormat={handleReportFormatSelected}
		onCloseSearchInputFilesModal={() => (fModalOpen = false)}
		onChangeSelectedInputIds={(ids: string[]) => (selectedInputIds = ids)}
	/>
</div>
