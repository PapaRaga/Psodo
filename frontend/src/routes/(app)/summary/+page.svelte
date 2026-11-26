<!-- src/routes/(app)/summary/+page.svelte -->
<script lang="ts">
	import { tick } from 'svelte';
	import { goto } from '$app/navigation';
	import Button from '$lib/components/Button.svelte';
	import { reportId, reportPhase, reportProgress } from '$lib/stores/report';
	import { selections } from '$lib/stores/selections';

	// Redirect to main on reload (selection dont persist)
	$effect(() => {
		const s = $selections;
		const ok = !!(s?.patient && s?.reportType && s.textInputs.length > 0);
		if (!ok) goto('/main');
	});

	// Navigation
	const back = () => goto('/main');
	const next = async () => {
		// Reset loading bar before navigating
		$reportProgress = 0;
		$reportPhase = 'idle';
		$reportId = null;
		await tick(); // Let Svelte flush DOM updates
		await goto('/generate');
	};
</script>

<!-- Page wrapper -->
<div class="flex w-full flex-col items-center p-10 pt-50" aria-labelledby="summary">
<h1 id="summary" class="sr-only">Report summary</h1> <!-- Screen reader anouncement -->
	<!-- Summary section -->
	<div class=" mb-15 w-[1200px] pr-45">

		<!-- Patient row -->
		<div class="flex text-lg">
			<div class="w-1/2 p-4 pr-6 text-right font-bold">Patient</div>
			<div class="w-1/2 p-4 pl-6 text-left">{$selections.patient?.name}</div>
		</div>

		<!-- Document row -->
		<div class="border-darkgrey ml-45 border-t"></div>
		<div class="flex text-lg">
			<div class="w-1/2 p-4 pr-6 text-right font-bold">Document</div>
			<div class="w-1/2 p-4 pl-6 text-left">{$selections.reportType?.title}</div>
		</div>

		<!-- Files row -->
		<div class="border-darkgrey ml-45 border-t"></div>
		<div class="flex text-lg">
			<div class="w-1/2 p-4 pr-6 text-right font-bold">Files</div>
			<div class="flex w-1/2 flex-col p-4 pl-6 text-left">
				{#each $selections.textInputs as fi (fi.id)}
					<span>{fi.filename}</span>
				{/each}
			</div>
		</div>
		<div class="border-darkgrey ml-45 border-t" aria-hidden="true"></div>
	</div>

	<div class="flex gap-10">
		<!-- Back button -->
		<Button type="button" onclick={back} class="bg-red hover:text-red">Back</Button>

		<!-- Generate button -->
		<Button type="button" onclick={next} class="bg-blue hover:text-blue">Generate</Button>
	</div>
</div>
