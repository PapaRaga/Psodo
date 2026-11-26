<!-- src/routes/(app)/generate/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { cancelGeneration } from './api/cancelGen';
	import { generateReport } from './api/generateReport';
	import { getGenerationStatus } from './api/generationStatus';
	import { getGenerationTask } from './api/generationTask';
	import Button from '$lib/components/Button.svelte';
	import { createReportGeneration } from './helpers/reportGeneration';
	import { reportId, reportPhase, reportProgress } from '$lib/stores/report';
	import { selections } from '$lib/stores/selections';
	import { session } from '$lib/stores/session';

	// Report generation handler
	const gen = createReportGeneration({ generateReport, getGenerationStatus, getGenerationTask, cancelGeneration });

	// Navigation
	const back = () => goto('/main');
	const next = () => {
		const id = $reportId;
		if (!id) {
			alert('No report id found');
			return;
		}
		goto(`/editor?reportId=${encodeURIComponent(id)}`);
	};

	// Local state
	let started = false;
	let hydrationTimer: ReturnType<typeof setTimeout> | null = null;
	let statusText = $state('Waiting');

	// Start generation if user and selections present
	$effect(() => {
		const user = $session;
		const sel = $selections;

		if (!started && user && sel?.patient && sel?.reportType && sel?.textInputs.length > 0) {
			started = true;
			statusText = 'Starting report generation';

			if (hydrationTimer) {
				clearTimeout(hydrationTimer);
				hydrationTimer = null;
			}
			const textInputIds = sel.textInputs.map((t) => t.id);

			gen.start({
				user_id: user.user_id,
				patient_id: sel.patient.id,
				custom_report_format_id: sel.reportType.id,
				textinput_ids: textInputIds
			});
		}
	});

	// Alert if selections missing after short delay
	$effect(() => {
		hydrationTimer = setTimeout(() => {
			if (!started) {
				statusText = 'Missing selections, returning to main';
				alert('Missing selections');
				back();
			}
		}, 3000); // 3 seconds to hydrate stores
	});

	// Navigation on phase change
	$effect(() => {
		if ($reportPhase === 'done') {statusText = 'Complete, opening editor'; next();}
		if ($reportPhase === 'error') {statusText = 'There was an error. Returning to main'; back()}
	});

	// Cleanup on destroy
	$effect(() => () => gen.destroy());
</script>

<!-- Page wrapper -->
<div class="flex min-h-screen items-start justify-center pt-70"
	aria-labelledby='generation'
	aria-busy={$reportPhase !== 'done' && $reportPhase !== 'error'}>
	<!-- Loading area-->
	<div class="flex flex-col items-center space-y-8">
		<h1 id="generation" class="text-3xl font-sans font-extralight">Generating your report...</h1>
		<p class="sr-only" aria-live="polite">{statusText}</p> <!-- Screen reader announcement -->

		<!-- Progress Bar -->
		<div class="w-[820px]">
			<div
				class="bg-offwhite border-lightgrey relative h-8 w-full overflow-hidden rounded-full border"
				role="progressbar"
				aria-label="Generation progress"
				aria-valuemin="0"
				aria-valuemax="100"
				{...{ 'aria-valuenow': Math.round($reportProgress) }}>

				<!-- Fill -->
				<div
					class="bg-blue absolute top-0 left-0 h-full transition-[width] duration-400 ease-out"
					style={`width:${$reportProgress}%;will-change:width`}>
				</div>

				<!-- Centred overlay label -->
				<div
					class="pointer-events-none absolute inset-0 flex items-center justify-center text-sm font-medium"
					class:text-darkgrey={$reportProgress < 49}
					class:text-offwhite={$reportProgress >= 49}>
					{$reportProgress > 0 ? `${Math.round($reportProgress)}%` : 'Waiting...'}
				</div>
			</div>
		</div>

		<!-- Cancel button -->
		<Button type="button" onclick={() => {gen.cancel(); back();}} class="bg-red hover:text-red">Cancel</Button>
	</div>
</div>
