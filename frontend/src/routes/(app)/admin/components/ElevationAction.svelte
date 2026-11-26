<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import PasswordVisibility from '$lib/components/PasswordVisibility.svelte';
	import { requestElevation } from '../api/adminElevations';
	import { adminElevations } from '$lib/stores/adminElevations';

	export let scope:
		| 'PASSWORD_RESET'
		| 'USER_DEACTIVATION'
		| 'USER_MANAGEMENT'
		| 'ORG_MANAGEMENT'
		| 'USER_ACTIVATION';
	export let onExecute: (password?: string) => Promise<boolean>;
	export let disabled: boolean = false;
	export let autoRevoke: boolean = true;
	export let showRequestControls: boolean = true;
	export let showPendingStatus: boolean = true;

	let newPassword = '';
	let showPassword = false;

	let duration = 30;

	$: elevation = $adminElevations[scope];
	$: status = $adminElevations[scope]?.status ?? 'none';

	async function request() {
		if (disabled || duration <= 0) return;

		adminElevations.update((state) => ({
			...state,
			[scope]: { status: 'pending' }
		}));

		try {
			await requestElevation([scope], duration);
		} catch {
			adminElevations.update((state) => ({
				...state,
				[scope]: { status: 'none' }
			}));
		}
	}

	async function execute() {
		const success =
			scope === 'PASSWORD_RESET'
				? await onExecute(newPassword)
				: await onExecute();

		if (!success) return;

		const elevationId = elevation?.id;

		if (autoRevoke && elevationId) {
			await fetch(`/api/admins/revoke-elevation/${elevationId}`, {
				method: 'POST',
				credentials: 'include'
			});
		}

		if (autoRevoke) {
			adminElevations.update((state) => ({
				...state,
				[scope]: { status: 'none' }
			}));
		}

		newPassword = '';
		showPassword = false;
	}
</script>

{#if status === 'none'}
	{#if showRequestControls}
		<div class="flex items-center gap-3">

			<Button
				type="button"
				onclick={request}
				disabled={disabled || duration <= 0}
				class="bg-red hover:text-red disabled:opacity-50"
			>
				Request {scope.replace('_', ' ').toLowerCase()} access
			</Button>

			<input
				type="number"
				min="1"
				class="w-24 rounded-md border px-2 py-1"
				bind:value={duration}
				disabled={disabled}
			/>

			<span class="text-base font-semibold text-black">minutes</span>

		</div>
	{/if}

{:else if status === 'pending'}
	{#if showPendingStatus}
		<Button
			type="button"
			disabled
			class="bg-yellow hover:text-yellow text-carbon"
		>
			Waiting for approval
		</Button>
	{/if}

	{:else if status === 'active'}
		<div class="flex flex-col gap-3">
			{#if scope === 'PASSWORD_RESET'}
				<div class="relative">
					<input
						type={showPassword ? 'text' : 'password'}
						placeholder="Enter new password"
						class="w-full rounded-md border px-3 py-2 pr-12"
						bind:value={newPassword}
					/>
					<PasswordVisibility
						show={showPassword}
						toggle={() => (showPassword = !showPassword)}
					/>
				</div>
			{/if}

			<Button
				type="button"
				onclick={execute}
				disabled={disabled || (scope === 'PASSWORD_RESET' && !newPassword)}
				class="bg-blue hover:text-blue disabled:opacity-50"
			>
				Execute
			</Button>
		</div>
{/if}
