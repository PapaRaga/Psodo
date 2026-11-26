<!-- src/routes/(app)/editor/+page.svelte -->
<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { goto } from '$app/navigation';
	import { reportId } from '$lib/stores/report';
	import TinyEditor from './components/TinyEditor.svelte';
	import { marked } from 'marked'; // For converting Markdown to HTML
	import TurndownService from 'turndown'; // For converting HTML back to Markdown

	// Local state
	let reportContent = $state<string>('');
	let currentReportId = $state<string | null>(null);
	let loaded = $state(false); // Track if the report content is loaded
	const mode = $derived(page.url.searchParams.get('mode') ?? 'default');
	const isManage = $derived(mode === 'manage'); // Check if in report management mode

	// Configure Turndown to output md in the exact style our backend expects
	const turndownService = new TurndownService({
		headingStyle: 'atx',
		hr: '---',
		bulletListMarker: '-',
		codeBlockStyle: 'fenced',
		emDelimiter: '*',
		strongDelimiter: '**'
	});

	// Convert mailto links to plain text email addresses
	turndownService.addRule('mailtoToPlain', {
		filter: (node): boolean => {
			if (!(node instanceof HTMLElement) || node.nodeName !== 'A') return false;
			const href = node.getAttribute('href') ?? '';
			return href.toLowerCase().startsWith('mailto:');
		},
		replacement: (_content: string, node): string => {
			if (!(node instanceof HTMLElement)) return '';
			const text = (node.textContent ?? '').trim();
			return text.replace(/\\_/g, '_');
		}
	});

	// Convert normal links to visible text only
	turndownService.addRule('httpLinksToText', {
		filter: (node) =>
			node.nodeName === 'A' &&
			/^https?:/i.test((node as HTMLElement).getAttribute('href') || ''),
		replacement: (content) => content.trim()
	});

	// Normalise <br> tags into md soft line breaks
	turndownService.addRule('lineBreak', {
		filter: 'br',
		replacement: () => '  \n'
	});

	// Normalise <hr> tags into md '---' horizontal rules
	turndownService.addRule('hrRule', {
		filter: (node) => node.nodeName === 'HR',
		replacement: () => '\n---\n'
	});

	// Flatten <p> inside list items into plain list text
	turndownService.addRule('listParas', {
		filter: (node) => node.nodeName === 'P' && node.parentNode?.nodeName === 'LI',
		replacement: (content) => content
	});

	// Fetch report content from backend
	async function fetchReportContent(reportId: string) {
		const res = await fetch(`/api/reports/${reportId}/edit`, {
			method: 'GET',
			credentials: 'include'
		});

		if (!res.ok) {throw new Error('Failed to fetch report content');}
		return await res.json();
	}

	// Load report content on mount
	onMount(async () => {
		try {
			loaded = false;
			reportContent = '';

			const rid = page.url.searchParams.get('reportId');
			if (!rid) {
				goto('/main');
				return;
			}

			currentReportId = rid;
			reportId.set(rid);

			const { content } = await fetchReportContent(rid);
			reportContent = marked.parse(content) as string;
			loaded = true;
		} catch (err) {
			console.error('Error loading report:', err);
			goto('/main');
		}
	});

	// Handle save and convert back to markdown
	async function handleSave(htmlContent: string) {
		const markdown = turndownService.turndown(htmlContent);
		const res = await fetch(`/api/reports/${currentReportId}/save`, {
			method: 'PUT',
			headers: { 'Content-Type': 'application/json' },
			credentials: 'include',
			body: JSON.stringify({ new_content: markdown })
		});

		if (!res.ok) {
			console.error('Failed to save report');
		} else {
			if (!isManage) goto('/download');
			else goto('/report_management');
		}
	}
</script>

<!-- Page wrapper -->
<div class="mt-10 flex w-full items-start justify-center" aria-labelledby="editor">
	<!-- Card -->
	<div class="border-lightgrey w-full max-w-[1200px] h-[850px] rounded-2xl border bg-white px-6 py-6">
		<h1 id="editor" class="sr-only">Report editor</h1> <!-- Screen reader announcement -->
		<!-- Prevent editor from mounting until content is ready -->
		{#key currentReportId}
			{#if loaded}
				<TinyEditor
					value={reportContent}
					onSave={handleSave}
					manage={isManage}
					onBack={() => goto('/report_management')}
				/>
			{:else}
				<p class="text-darkgrey text-center" role="status">Loading report…</p>
			{/if}
		{/key}
	</div>
</div>
