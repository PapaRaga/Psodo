<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import Button from '$lib/components/Button.svelte';
	import tinymce from 'tinymce/tinymce';

	// Props
	const {
		value,
		onSave,
		manage = false,
		onBack
	} = $props<{
		value: string;
		onSave: (content: string) => void;
		manage?: boolean;
		onBack?: () => void;
	}>();

	// Static id per instance
	let editorId = `editor-${Math.floor(Math.random() * 10000)}`;

	// Ensures content is only applied once
	let didApply = $state(false);

	// Save content handler
	function save() {
		const editor = tinymce.get(editorId);
		if (editor) onSave(editor.getContent({ format: 'html' }));
	}

	// Initialise TinyMCE
	onMount(() => {
		tinymce.init({
			license_key: 'gpl',
			selector: `#${editorId}`,
			base_url: '/tinymce/js/tinymce',
			suffix: '.min',
			height: 750,
			width: '100%',
			plugins: 'link table lists searchreplace',
			toolbar:
				'undo redo | fontfamily fontsize | bold italic | alignleft aligncenter alignright lineheight | bullist numlist outdent indent | link table | searchreplace',
			menubar: false,
			setup: (editor) => {
				editor.on('init', () => {
					if (value && !didApply) {
						editor.setContent(value);
						didApply = true;
					}
				});
			}
		});
	});

	// Set content only once & dont overwrite user changes
	$effect(() => {
		const ed = tinymce.get(editorId);
		if (ed && value && !didApply) {
			ed.setContent(value);
			didApply = true;
		}
	});

	// Cleanup on destroy
	onDestroy(() => { tinymce.get(editorId)?.remove();});
</script>

<div>
	<label for={editorId} class="sr-only">Report editor</label> <!-- Screen reader announcement-->
	<!-- Text editor display -->
	<textarea id={editorId} aria-label="Report editor">{value}</textarea>
	<!-- Buttons -->
	<div class="mt-4 flex w-full flex-wrap justify-center gap-3">
		{#if manage}
			<Button type="button" class="bg-red hover:text-red" onclick={() => onBack?.()}>Back</Button>
		{/if}
		<Button type="button" class="bg-blue hover:text-blue" onclick={save}>Save Changes</Button>
	</div>
</div>
