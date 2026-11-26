<!-- src/routes/(app)/custom_report_format/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import Button from '$lib/components/Button.svelte';
	import { validateTitleStep } from './helpers/reportFormatValidation';
	import { editingFormatId, reportFormatDraft } from '$lib/stores/customReportFormatDraft';
	import { onMount } from 'svelte';
	import { get } from 'svelte/store';

	let title = '';
	let description = '';

	let errorMessage: string | null = null;

	onMount(() => {
		const draft = get(reportFormatDraft);
		if (draft) {
			title = draft.title || '';
			description = draft.description || '';
		}
	});

	function cancel() {
		reportFormatDraft.set({
			title: '',
			description: '',
			cover_page_info: [],
			sections: []
		});
		editingFormatId.set(null);
		goto('/main');
	}

	function nextStep() {

		reportFormatDraft.update(draft => ({
			...draft,
			title: title.trim(),
			description: description.trim()
		}));

		const payload = get(reportFormatDraft);
		const error = validateTitleStep(payload);

		if (error) {
			errorMessage = error;
			return;
		}

		goto('/custom_report_format/cover_page');
	}

</script>

<div class="mt-10 w-full">
	<div class="mx-auto max-w-3xl space-y-8">
		<!-- Page title -->
		<h1 class="text-center text-2xl font-semibold">
			Create Report Format
		</h1>

		<!-- Form (left aligned) -->
		<div class="mr-[100px] w-[700px] space-y-6">
  			<div class="w-[700px] space-y-6 ">
				<!-- Title row -->
				<div class="grid grid-cols-[180px_1fr] items-center gap-4">
					<label
						for="title"
						class="text-sm font-medium text-right"
					>
						Title
					</label>

					<input
						id="title"
						type="text"
						bind:value={title}
						placeholder="Enter the title of the report"
						class="w-full rounded-lg border px-4 py-2 focus:outline-none focus:ring-2"
					/>
				</div>

				<!-- Description row -->
				<div class="grid grid-cols-[180px_1fr] items-start gap-4">
					<label
						for="description"
						class="pt-2 text-sm font-medium text-right"
					>
						Description
					</label>

					<textarea
						id="description"
						bind:value={description}
						rows="4"
						placeholder="If you were to select this report, what would it be for (the purpose)"
						class="w-full rounded-lg border px-4 py-2 focus:outline-none focus:ring-2"
					></textarea>
				</div>
			</div>
		</div>

		{#if errorMessage}
			<p class="text-center text-sm text-red-600">
				{errorMessage}
			</p>
		{/if}

		<!-- Buttons -->
		<div class="flex justify-center gap-4 pt-4">
			<Button
				onclick={cancel}
				class="bg-red hover:text-red"
			>
				Cancel
			</Button>

			<Button
				onclick={nextStep}
				class="bg-blue hover:text-blue"
			>
				Next
			</Button>
		</div>
	</div>
</div>
