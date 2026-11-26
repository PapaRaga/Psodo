<!-- src/routes/(app)/custom_report_format/sections/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import Button from '$lib/components/Button.svelte';
	import { validateSectionsStep } from '../helpers/reportFormatValidation';
	import { reportFormatDraft } from '$lib/stores/customReportFormatDraft';
	import { editingFormatId } from '$lib/stores/customReportFormatDraft';
	import { session } from '$lib/stores/session';
	import type { ReportSection } from '$lib/stores/customReportFormatDraft';
	import { get } from 'svelte/store';
	import { onMount } from 'svelte';

    const currentUserId = get(session)?.user_id;

    let errorMessage: string | null = null;

	let sections: ReportSection[] = [];

    onMount(() => {
		const draft = get(reportFormatDraft);

		if (draft.sections && draft.sections.length > 0) {
			sections = draft.sections.map(s => ({
				uid: s.uid || crypto.randomUUID(),
				id: s.id || '',
				title: s.title || '',
				prompt: s.prompt || ''
			}));
		} else {
			sections = [
				{
					uid: crypto.randomUUID(),
					id: '',
					title: '',
					prompt: ''
				}
			];
		}
	});

	function normalizeId(value: string): string {
		return value
			.toLowerCase()
			.trim()
			.replace(/\s+/g, '_')
			.replace(/[^a-z0-9_]/g, '');
	}

	function updateTitle(index: number, value: string) {
		errorMessage = null;
        sections[index].title = value;
        sections[index].id = normalizeId(value);

        reportFormatDraft.update(draft => ({
            ...draft,
            sections
        }));
    }

    function updatePrompt(index: number, value: string) {
		errorMessage = null;
        sections[index].prompt = value;

        reportFormatDraft.update(draft => ({
            ...draft,
            sections
        }));
    }

	function addSection() {
		sections = [
			...sections,
			{ uid: crypto.randomUUID(), id: '', title: '', prompt: '' }
		];
		reportFormatDraft.update(draft => ({ ...draft, sections }));
	}

    function removeSection(index: number) {
        sections = sections.filter((_, i) => i !== index);
        reportFormatDraft.update(draft => ({ ...draft, sections }));
    }

	let isSubmitting = false;

    async function finalStep() {
        if (isSubmitting) return;

        isSubmitting = true;
        errorMessage = null;
        const formatId = get(editingFormatId);

        try {
            reportFormatDraft.update(draft => ({
                ...draft,
                sections
            }));

            const payload = get(reportFormatDraft);

            const validationError = validateSectionsStep(payload);
			if (validationError) {
				errorMessage = validationError;
				return;
			}

            const url = formatId
				? `/api/customreportformats/${formatId}`
				: '/api/customreportformats/';

			const method = formatId ? 'PATCH' : 'POST';

            const res = await fetch(url, {
                method,
                headers: { 'Content-Type': 'application/json' },
                credentials: 'include',
                body: JSON.stringify({
                    title: payload.title,
                    description: payload.description,
                    cover_page_info: JSON.stringify(payload.cover_page_info || []),
                    sections: JSON.stringify(payload.sections || []),
                    createdby_id: currentUserId
                })
            });

            if (!res.ok) {
                throw new Error('Failed to create report format');
            }

            reportFormatDraft.set({
                title: '',
                description: '',
                cover_page_info: [],
                sections: []
            });
			editingFormatId.set(null);

            goto('/main');

	        } catch {
				errorMessage = formatId
					? 'Something went wrong while updating the report format.'
					: 'Something went wrong while creating the report format.';
	        } finally {
	            isSubmitting = false;
	        }
    }

	const isEditing = get(editingFormatId);
</script>

<div class="mt-10 flex w-full justify-center">
	<div class="w-full max-w-4xl space-y-8">
		<!-- Page title -->
		<h1 class="text-center text-2xl font-semibold">
			Sections
		</h1>

		<!-- Sections -->
		<div class="flex flex-col items-center gap-6">
			{#each sections as section, index (section.uid)}
				<div class="w-full max-w-3xl space-y-4 rounded-lg border p-4">
					<!-- Title -->
					<div>
						<label for={`section-title-${section.uid}`} class="mb-1 block text-sm font-medium">
							Section title
						</label>
						<input
                            id={`section-title-${section.uid}`}
							type="text"
							value={section.title}
							on:input={(e) =>
								updateTitle(index, (e.target as HTMLInputElement).value)
							}
							placeholder="Enter a title for a section of the report"
							class="w-full rounded-lg border px-4 py-2 text-sm"
						/>
					</div>

					<!-- Prompt -->
					<div>
						<label for={`prompt-${section.uid}`} class="mb-1 block text-sm font-medium">
							Prompt
						</label>
						<textarea
                            id={`prompt-${section.uid}`}
							rows="6"
							value={section.prompt}
							on:input={(e) =>
								updatePrompt(index, (e.target as HTMLTextAreaElement).value)
							}
							placeholder="Put instructions for the AI about what and how you want it to write the information"
							class="w-full rounded-lg border px-4 py-2 text-sm"
						></textarea>
					</div>

					{#if sections.length > 1}
						<Button
							onclick={() => removeSection(index)}
							class="bg-red hover:text-red"
						>
							Remove section
						</Button>

					{/if}
				</div>
			{/each}

			<!-- Add section -->
			<Button
				unstyled
				type="button"
				onclick={addSection}
				class="flex h-10 w-10 items-center justify-center rounded-full border text-xl hover:opacity-70"
				aria-label="Add section"
			>
				+
			</Button>
		</div>

        {#if errorMessage}
        <p class="text-center text-sm text-red-600">
            {errorMessage}
        </p>
        {/if}

		<!-- Actions -->
		<div class="flex justify-center gap-4 pt-6">
			<Button 
                onclick={() => goto('/custom_report_format/cover_page')}
                class="bg-red hover:text-red"
            >
				Back
			</Button>

			<Button
				onclick={finalStep}
				class="bg-blue hover:text-blue"
			>
				{isSubmitting
					? isEditing
						? 'Updating…'
						: 'Creating…'
					: isEditing
						? 'Update'
						: 'Create'}
			</Button>
		</div>
	</div>
</div>
