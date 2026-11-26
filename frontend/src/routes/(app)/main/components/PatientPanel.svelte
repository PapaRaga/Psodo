<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import Panel from '$lib/components/ui/Panel.svelte';
	import type { Patient } from '$lib/types/userData';
	import Plus from 'lucide-svelte/icons/plus';
	import Search from 'lucide-svelte/icons/search';

	type Props = {
		patients: Patient[];
		selectedPatientId: string;
		panelClasses: string;
		buttonClasses: string;
		setPatientRef: (node: HTMLButtonElement, id: string) => void;
		onOpenSearch: () => void;
		onOpenAdd: () => void;
		onSelectPatient: (patientId: string) => void;
		onOpenContextMenu: (event: MouseEvent, patientId: string) => void;
	};

	let {
		patients,
		selectedPatientId,
		panelClasses,
		buttonClasses,
		setPatientRef,
		onOpenSearch,
		onOpenAdd,
		onSelectPatient,
		onOpenContextMenu
	}: Props = $props();
</script>

<div class="text-center">
	<div class="mb-1 flex justify-center">
		<Button
			unstyled
			type="button"
			onclick={onOpenSearch}
			class="h-7 w-7 hover:opacity-70"
			aria-label="Search patient"
		>
			<Search class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
		</Button>
		<h2 id="patients" class="text-2xl">Patients</h2>
		<div class="flex items-center gap-2 pl-2">
			<Button
				unstyled
				type="button"
				onclick={onOpenAdd}
				class="h-7 w-7 hover:opacity-70"
				aria-label="Add patient"
			>
				<Plus class="text-darkgrey h-5 w-5" strokeWidth={2} aria-hidden="true" />
			</Button>
		</div>
	</div>

	<Panel labelledBy="patients" class={panelClasses}>
		{#each patients as patient (patient.patient_id)}
			<Button
				unstyled
				type="button"
				elementRef={(node) => {
					if (node) setPatientRef(node, patient.patient_id);
				}}
				onclick={() => onSelectPatient(patient.patient_id)}
				oncontextmenu={(event) => onOpenContextMenu(event, patient.patient_id)}
				class={`${buttonClasses} ${selectedPatientId === patient.patient_id ? 'bg-blue text-offwhite' : 'bg-white hover:brightness-90'}`}
			>
				{patient.fname}
				{patient.lname}
			</Button>
		{/each}
	</Panel>
</div>
