<!-- src/routes/(app)/custom_report_format/cover_page/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import Button from '$lib/components/Button.svelte';
	import { validateCoverPageStep } from '../helpers/reportFormatValidation';
	import { reportFormatDraft } from '$lib/stores/customReportFormatDraft';
	import type { CoverKey } from '$lib/stores/customReportFormatDraft';
	import { onMount } from 'svelte';
	import { get } from 'svelte/store';

	let coverPageInfo: CoverKey[] = [
		{ uid: crypto.randomUUID(), display: '', key: '' }
	];
	let errorMessage: string | null = null;

	onMount(() => {
		const draft = get(reportFormatDraft);
		if (draft.cover_page_info && draft.cover_page_info.length > 0) {
			coverPageInfo = draft.cover_page_info.map(f => ({
				uid: crypto.randomUUID(),
				display: f.display || f.key || '',
				key: f.key || ''
			}));
		}
	});

	function normalize(value: string): string {
		return value
			.toLowerCase()
			.trim()
			.replace(/\s+/g, '_')
			.replace(/[^a-z0-9_]/g, '');
	}

	function updateKey(index: number, value: string) {
		errorMessage = null;
		coverPageInfo[index].display = value;
	}

	function addField() {
		coverPageInfo = [
			...coverPageInfo,
			{ uid: crypto.randomUUID(), display: '', key: '' }
		];
	}

	function removeField(index: number) {
		coverPageInfo = coverPageInfo.filter((_, i) => i !== index);
	}

	function nextStep() {
		const normalizedCoverPage = coverPageInfo.map(field => ({
			uid: field.uid,
			display: field.display,
			key: normalize(field.display)
		}));

		reportFormatDraft.update(draft => ({
			...draft,
			cover_page_info: normalizedCoverPage
		}));

		const payload = get(reportFormatDraft);
		const error = validateCoverPageStep(payload);

		if (error) {
			errorMessage = error;
			return;
		}

		goto('/custom_report_format/sections');
	}
</script>

<div class="mt-10 flex w-full justify-center">
	<div class="w-full max-w-3xl space-y-8">
		<!-- Page title -->
		<h1 class="text-center text-2xl font-semibold">
			Cover Page Information
		</h1>

		<!-- Fields container -->
		<div class="flex flex-col items-center gap-4">
			{#each coverPageInfo as field, index (field.uid)}
				<div class="flex w-full max-w-xl items-center gap-3">
					<input
						type="text"
						value={field.display}
						on:input={(e) =>
							updateKey(index, (e.target as HTMLInputElement).value)
						}
						placeholder="Key Information (e.g: Worker Name)"
						class="w-full rounded-lg border px-4 py-2 text-sm focus:outline-none focus:ring-2"
					/>

					{#if coverPageInfo.length > 1}
						<Button
							unstyled
							type="button"
							onclick={() => removeField(index)}
							class="text-sm text-red-500 hover:text-red"
							aria-label="Remove field"
						>
							✕
						</Button>
					{/if}
				</div>
			{/each}

			{#if errorMessage}
			<p class="text-center text-sm text-red-600">
				{errorMessage}
			</p>
			{/if}

			<!-- Add button -->
			<Button
				unstyled
				type="button"
				onclick={addField}
				class="mt-2 flex h-10 w-10 items-center justify-center rounded-full border text-xl hover:opacity-70"
				aria-label="Add field"
			>
				+
			</Button>
		</div>

		<!-- Actions -->
		<div class="flex justify-center gap-4 pt-6">
			<Button 
				onclick={() => goto('/custom_report_format')}
				class="bg-red hover:text-red"
			>
				Back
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
