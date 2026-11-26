<script lang="ts">
	import AddPatient from './modals/AddPatientModal.svelte';
	import AddTextInputModal from './modals/AddTextInputModal.svelte';
	import ConfirmPatientDeletion from './modals/ConfirmPatientDeletion.svelte';
	import ContextMenu from './modals/ContextMenu.svelte';
	import SearchInputFilesModal from './modals/SearchInputFilesModal.svelte';
	import SearchPatientModal from './modals/SearchPatientModal.svelte';
	import SearchReportFormatModal from './modals/SearchReportFormatModal.svelte';
	import type { EditablePatient, PatientLite } from '$lib/types/patient';
	import type { ReportFormat } from '$lib/types/reportFormat';
	import type { TextInputResponse } from '$lib/types/textInput';

	type Props = {
		ownerId: string;
		contextMenuOpen: boolean;
		contextMenuX: number;
		contextMenuY: number;
		confirmDeleteOpen: boolean;
		editingPatient: EditablePatient | null;
		editModalOpen: boolean;
		patientModalOpen: boolean;
		textInputModalOpen: boolean;
		searchPatientModalOpen: boolean;
		searchReportFormatModalOpen: boolean;
		searchInputFilesModalOpen: boolean;
		selectedInputIds: string[];
		onCloseContextMenu: () => void;
		onEditFromContextMenu: () => void;
		onDeleteFromContextMenu: () => void;
		onCancelDelete: () => void;
		onConfirmDelete: () => void;
		onClosePatientModal: () => void;
		onSavedPatient: (patient: PatientLite | null) => void | Promise<void>;
		onCloseEditModal: () => void;
		onSavedEditPatient: (patient: PatientLite | null) => void;
		onCloseTextInputModal: () => void;
		onUploadedTextInput: (textInput: TextInputResponse) => void;
		onCloseSearchPatientModal: () => void;
		onSelectPatient: (patient: PatientLite) => void;
		onCloseSearchReportFormatModal: () => void;
		onSelectReportFormat: (format: ReportFormat) => void;
		onCloseSearchInputFilesModal: () => void;
		onChangeSelectedInputIds: (ids: string[]) => void;
	};

	let {
		ownerId,
		contextMenuOpen,
		contextMenuX,
		contextMenuY,
		confirmDeleteOpen,
		editingPatient,
		editModalOpen,
		patientModalOpen,
		textInputModalOpen,
		searchPatientModalOpen,
		searchReportFormatModalOpen,
		searchInputFilesModalOpen,
		selectedInputIds,
		onCloseContextMenu,
		onEditFromContextMenu,
		onDeleteFromContextMenu,
		onCancelDelete,
		onConfirmDelete,
		onClosePatientModal,
		onSavedPatient,
		onCloseEditModal,
		onSavedEditPatient,
		onCloseTextInputModal,
		onUploadedTextInput,
		onCloseSearchPatientModal,
		onSelectPatient,
		onCloseSearchReportFormatModal,
		onSelectReportFormat,
		onCloseSearchInputFilesModal,
		onChangeSelectedInputIds
	}: Props = $props();
</script>

{#if contextMenuOpen}
	<ContextMenu
		x={contextMenuX}
		y={contextMenuY}
		onClose={onCloseContextMenu}
		onEdit={onEditFromContextMenu}
		onDelete={onDeleteFromContextMenu}
	/>
{/if}

<ConfirmPatientDeletion
	open={confirmDeleteOpen}
	onCancel={onCancelDelete}
	onConfirm={onConfirmDelete}
/>

<AddPatient
	open={patientModalOpen}
	ownerId={ownerId}
	onClose={onClosePatientModal}
	onSaved={onSavedPatient}
/>

<AddPatient
	open={editModalOpen}
	mode="edit"
	ownerId={ownerId}
	patient={editingPatient}
	onClose={onCloseEditModal}
	onSaved={onSavedEditPatient}
/>

<AddTextInputModal
	open={textInputModalOpen}
	ownerId={ownerId}
	onClose={onCloseTextInputModal}
	onUploaded={onUploadedTextInput}
/>

<SearchPatientModal
	open={searchPatientModalOpen}
	ownerId={ownerId}
	onClose={onCloseSearchPatientModal}
	onSelect={onSelectPatient}
/>

<SearchReportFormatModal
	open={searchReportFormatModalOpen}
	ownerId={ownerId}
	onClose={onCloseSearchReportFormatModal}
	onSelect={onSelectReportFormat}
/>

<SearchInputFilesModal
	open={searchInputFilesModalOpen}
	ownerId={ownerId}
	selectedIds={selectedInputIds}
	onChange={onChangeSelectedInputIds}
	onClose={onCloseSearchInputFilesModal}
/>
