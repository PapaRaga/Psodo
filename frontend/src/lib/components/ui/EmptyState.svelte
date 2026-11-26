<script lang="ts">
	type Tone = 'neutral' | 'error';

	type Props = {
		message: string;
		tone?: Tone;
		class?: string;
	};

	let { message, tone = 'neutral', class: customClass = '' }: Props = $props();
</script>

<p class={`${tone === 'error' ? 'ds-error' : 'ds-empty'} ${customClass}`}>{message}</p>
