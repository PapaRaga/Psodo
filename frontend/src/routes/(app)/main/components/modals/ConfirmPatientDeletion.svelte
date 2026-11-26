<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalFooter from '$lib/components/ui/modal/ModalFooter.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';

	type Props = {
		open: boolean;
		title?: string;
		message?: string;
		onConfirm: () => void;
		onCancel: () => void;
	};

	let {
		open,
		title = 'Delete patient',
		message = 'Are you sure you want to delete this patient? This action cannot be undone.',
		onConfirm,
		onCancel
	}: Props = $props();
</script>

<ModalShell
	open={open}
	onClose={onCancel}
	ariaLabelledBy="confirm-patient-title"
	panelClass="w-[420px] rounded-2xl bg-white p-6 shadow-2xl"
>
	<ModalHeader
		id="confirm-patient-title"
		title={title}
		titleClass="text-lg font-semibold text-red text-left"
		hideClose={true}
		class="mb-2"
	/>

	<ModalBody>
		<p class="mb-6 text-sm text-grey">{message}</p>
	</ModalBody>

	<ModalFooter class="mt-0 justify-end">
		<Button type="button" class="bg-yellow hover:text-yellow text-carbon" onclick={onCancel}>
			Cancel
		</Button>

		<Button type="button" class="bg-red hover:text-red" onclick={onConfirm}>
			Delete
		</Button>
	</ModalFooter>
</ModalShell>
