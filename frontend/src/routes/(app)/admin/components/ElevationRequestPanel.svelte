<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import {
		adminElevations,
		fetchElevations,
		startPolling,
		stopPolling,
		type ElevationScope
	} from '$lib/stores/adminElevations';
	import { requestElevation } from '../api/adminElevations';
	import { onMount } from 'svelte';

	type ScopeOption = {
		scope: ElevationScope;
		label: string;
		section: 'user' | 'organisation';
	};

	const scopeOptions: ScopeOption[] = [
		{ scope: 'USER_MANAGEMENT', label: 'User Management', section: 'user' },
		{ scope: 'USER_ACTIVATION', label: 'User Activation', section: 'user' },
		{ scope: 'USER_DEACTIVATION', label: 'User Deactivation', section: 'user' },
		{ scope: 'PASSWORD_RESET', label: 'Password Reset', section: 'user' },
		{ scope: 'ORG_MANAGEMENT', label: 'Organisation Management', section: 'organisation' }
	];
	const userScopes = scopeOptions.filter((option) => option.section === 'user');
	const organisationScopes = scopeOptions.filter((option) => option.section === 'organisation');

	let selectedScopes: ElevationScope[] = [];
	let duration = 30;
	let submitting = false;
	let requestError: string | null = null;

	//$: selectedScopes = selectedScopes.filter((scope) => $adminElevations[scope]?.status === 'none');
	$: selectedCount = selectedScopes.length;
	$: requestButtonLabel = submitting
		? 'Requesting...'
		: selectedCount > 0
			? `Request ${selectedCount} ${selectedCount === 1 ? 'scope' : 'scopes'} for ${duration} min`
			: 'Request access';

	function scopeStatus(scope: ElevationScope) {
		return $adminElevations[scope]?.status ?? 'none';
	}

	function toggleScope(scope: ElevationScope) {
		if (submitting || scopeStatus(scope) !== 'none') return;

		selectedScopes = selectedScopes.includes(scope)
			? selectedScopes.filter((s) => s !== scope)
			: [...selectedScopes, scope];
	}

	async function requestSelected() {
		if (submitting || duration <= 0) return;

		const scopesToRequest = selectedScopes.filter((scope) => scopeStatus(scope) === 'none');
		if (scopesToRequest.length === 0) return;

		submitting = true;
		requestError = null;

		adminElevations.update((state) => {
			const next = { ...state };
			for (const scope of scopesToRequest) {
				next[scope] = { status: 'pending' };
			}
			return next;
		});

		try {
			await requestElevation(scopesToRequest, duration);
			await fetchElevations();
			selectedScopes = [];
		} catch {
			requestError = 'Failed to request elevation.';
			adminElevations.update((state) => {
				const next = { ...state };
				for (const scope of scopesToRequest) {
					if (next[scope]?.status === 'pending') {
						next[scope] = { status: 'none' };
					}
				}
				return next;
			});
		} finally {
			submitting = false;
		}
	}

	onMount(() => {
		startPolling();

		const handleVisibilityChange = () => {
			if (document.visibilityState === 'visible') {
				void fetchElevations();
			}
		};

		document.addEventListener('visibilitychange', handleVisibilityChange);

		return () => {
			document.removeEventListener('visibilitychange', handleVisibilityChange);
			stopPolling();
		};
	});
</script>

<div class="ds-card space-y-4 p-6">
	<h2 class="text-lg font-medium">Elevation Requests</h2>

	<div class="space-y-4">
		<div class="space-y-2">
			<p class="text-xs font-semibold uppercase tracking-wide text-grey">User scopes</p>
			{#each userScopes as option (option.scope)}
				<label class="flex items-center justify-between rounded-md border px-3 py-2">
					<div class="flex items-center gap-3">
						<input
							type="checkbox"
							checked={selectedScopes.includes(option.scope)}
							disabled={submitting || scopeStatus(option.scope) !== 'none'}
							on:change={() => toggleScope(option.scope)}
						/>
						<span>{option.label}</span>
					</div>
					<span
						class={`text-xs ${
							$adminElevations[option.scope]?.status === 'active'
								? 'text-emerald-600'
								: $adminElevations[option.scope]?.status === 'pending'
									? 'text-yellow'
									: 'text-red'
						}`}
					>
						{$adminElevations[option.scope]?.status === 'active'
							? 'Active'
							: $adminElevations[option.scope]?.status === 'pending'
								? 'Pending'
								: 'Inactive'}
					</span>
				</label>
			{/each}
		</div>

		<div class="space-y-2">
			<p class="text-xs font-semibold uppercase tracking-wide text-grey">Organisation scopes</p>
			{#each organisationScopes as option (option.scope)}
				<label class="flex items-center justify-between rounded-md border px-3 py-2">
					<div class="flex items-center gap-3">
						<input
							type="checkbox"
							checked={selectedScopes.includes(option.scope)}
							disabled={submitting || scopeStatus(option.scope) !== 'none'}
							on:change={() => toggleScope(option.scope)}
						/>
						<span>{option.label}</span>
					</div>
					<span
						class={`text-xs ${
							$adminElevations[option.scope]?.status === 'active'
								? 'text-emerald-600'
								: $adminElevations[option.scope]?.status === 'pending'
									? 'text-yellow'
									: 'text-red'
						}`}
					>
						{$adminElevations[option.scope]?.status === 'active'
							? 'Active'
							: $adminElevations[option.scope]?.status === 'pending'
								? 'Pending'
								: 'Inactive'}
					</span>
				</label>
			{/each}
		</div>
	</div>

	<div class="flex flex-wrap items-center gap-3 border-t pt-3">
		<input
			type="number"
			min="1"
			class="w-24 rounded-md border px-2 py-1"
			bind:value={duration}
			disabled={submitting}
		/>
		<span class="text-base font-semibold text-black">minutes</span>
		<Button
			type="button"
			onclick={requestSelected}
			disabled={submitting || duration <= 0 || selectedCount === 0}
			class="bg-red hover:text-red disabled:opacity-50"
		>
			{requestButtonLabel}
		</Button>
	</div>

	{#if requestError}
		<p class="text-sm text-red">{requestError}</p>
	{/if}
</div>
