<script lang="ts">
	import type { EditablePatient, NewPatient, PatientLite } from '$lib/types/patient';
	import { createEmptyPatient } from '$lib/types/patient';
	import { createPatient } from '../../api/createPatient';
	import Button from '$lib/components/Button.svelte';
	import FormField from '$lib/components/ui/FormField.svelte';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import ArrowLeft from 'lucide-svelte/icons/arrow-left';
	import AddCSVModal from './AddCSVModal.svelte';

	// Props
	type Props = {
		open: boolean;
		ownerId: string;
		mode?: 'add' | 'edit';
		patient?: EditablePatient | null;
		onClose: () => void;
		onSaved: (p: PatientLite | null) => void;
	};

	// Local state
	let { open, ownerId, onClose, onSaved, mode = 'add', patient = null }: Props = $props();
	let submitted = $state(false);
	let formInvalid = $state(false);
	let serverError = $state<string | null>(null);
	let step = $state<1 | 2>(1);
	let form = $state<NewPatient>(createEmptyPatient());
	let openCsv = $state(false);

	function handleUploaded() {
		openCsv = false;
		resetAll();
		onClose();
		onSaved(null);
	}

	// Required fields check
	function missingRequired(): boolean {
		return !form.fname || !form.lname || !form.dob;
	}

	function goBack() {
		step = 1;
		serverError = null;
		submitted = false;
		formInvalid = false;
	}

	// Reset all state
	function resetAll() {
		step = 1;
		submitted = false;
		formInvalid = false;
		serverError = null;
		form = createEmptyPatient();
	}

	// Fresh state whenever the modal opens
	$effect(() => {
		if (!open) return;

		step = 1;
		submitted = false;
		formInvalid = false;
		serverError = null;

		if (mode === 'add') {
			form = createEmptyPatient();
		}

		if (mode === 'edit' && patient) {
			form = {
				fname: patient.fname,
				lname: patient.lname,
				dob: patient.dob,
				patient_email_address: patient.patient_email_address ?? '',
				patient_phone_number: patient.patient_phone_number ?? ''
			};
		}
	});

	// Clear submitted state on input
	function clearSubmitted() {
		if (submitted) submitted = false;
		serverError = null;
	}

	// Handle form submission
	async function submit(e: SubmitEvent) {
		e.preventDefault();
		serverError = null;
		submitted = true;
		formInvalid = missingRequired();
		if (formInvalid) return;
		try {
			let result: PatientLite;

			if (mode === 'edit' && patient) {
				const res = await fetch(`/api/users/me/patients/modify/${patient.patient_id}`, {
					method: 'PATCH',
					headers: { 'Content-Type': 'application/json' },
					credentials: 'include',
					body: JSON.stringify({
						...form
					})
				});

				if (!res.ok) {
					const errData = await res.json().catch(() => ({}));
					throw new Error(errData.detail || 'Failed to save patient.');
				}

				result = await res.json();
			} else {
				result = await createPatient(ownerId, form);
			}

			onSaved(result);
			resetAll();
			onClose();
		} catch (err: unknown) {
			serverError = err instanceof Error ? err.message : 'Failed to save patient.';
		}
	}

	// CSS classes
	const inputClass = `w-full rounded-full border-lightgrey px-3 py-2 focus:outline-none focus:ring-1 focus:ring-blue`;
	const invalid = (cond: boolean) => (submitted && cond ? 'border-red' : 'border-lightgrey');

	function closeAndReset() {
		resetAll();
		onClose();
	}
</script>

{#if open && !openCsv}
	{#snippet backButton()}
		{#if step === 2}
			<Button
				unstyled
				type="button"
				class="h-7 w-7 hover:opacity-70"
				onclick={goBack}
				aria-label="Back"
			>
				<ArrowLeft class="text-darkgrey h-6 w-6" strokeWidth={2} aria-hidden="true" />
			</Button>
		{/if}
	{/snippet}

	<ModalShell
		open={open && !openCsv}
		{onClose}
		ariaLabelledBy="add-patient-title"
		panelClass="bg-offwhite h-[700px] w-[500px] rounded-2xl p-6 shadow-2xl"
	>
		<ModalHeader
			id="add-patient-title"
			title={mode === 'edit' ? 'Edit patient' : 'Add patient/s'}
			left={backButton}
			onClose={closeAndReset}
		/>

		<!-- Form  -->
		<form onsubmit={submit} novalidate class="flex h-[600px] flex-col">
			<div class="grid flex-1 grid-cols-1">
				<!-- Step 1: basic info -->
				{#if step === 1}
					<FormField forId="patient-fname" label="First name" required={true}>
						<input
							id="patient-fname"
							class={`${inputClass} ${invalid(!form.fname)}`}
							bind:value={form.fname}
							oninput={clearSubmitted}
							onfocus={clearSubmitted}
						/>
					</FormField>

					<FormField forId="patient-lname" label="Last name" required={true}>
						<input
							id="patient-lname"
							class={`${inputClass} ${invalid(!form.lname)}`}
							bind:value={form.lname}
							oninput={clearSubmitted}
							onfocus={clearSubmitted}
						/>
					</FormField>

					<FormField forId="patient-dob" label="Date of birth" required={true}>
						<input
							id="patient-dob"
							type="date"
							class={`${inputClass} ${invalid(!form.dob)}`}
							bind:value={form.dob}
						/>
					</FormField>

					<FormField forId="patient-email" label="Email">
						<input
							id="patient-email"
							class={`${inputClass}`}
							bind:value={form.patient_email_address}
						/>
					</FormField>

					<FormField forId="patient-phone" label="Phone">
						<input
							id="patient-phone"
							class={`${inputClass}`}
							bind:value={form.patient_phone_number}
						/>
					</FormField>
				{/if}

				<!-- Footer -->
				<div role="alert" class="mt-2 flex h-[10px] items-center justify-center">
					{#if submitted && formInvalid}
						<span class="text-red text-sm">Please fill out required fields.</span>
					{:else if serverError}
						<span class="text-red text-sm">{serverError}</span>
					{/if}
				</div>

				<div class="flex items-center justify-center gap-3">
					<Button
						type="button"
						class="bg-blue hover:text-blue"
						onclick={() => (openCsv = true)}
					>
						Add CSV
					</Button>
				</div>

				<!-- Buttons -->
				<div class="flex items-center justify-center gap-3">
					<Button type="button" class="bg-red hover:text-red" onclick={onClose}
						>Cancel</Button
					>
					<Button type="submit" class="bg-blue hover:text-blue">Save</Button>
				</div>
			</div>
		</form>
	</ModalShell>
{/if}

<AddCSVModal
	open={openCsv}
	{ownerId}
	onClose={() => (openCsv = false)}
	onUploaded={handleUploaded}
/>
