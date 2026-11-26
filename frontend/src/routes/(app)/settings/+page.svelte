<!-- src/routes(app)/settings/+page.svelte -->

<!-- CURRENTLY READ ONLY: need to add functionality for all buttons in backend -->
<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import PasswordVisibility from '$lib/components/PasswordVisibility.svelte';
	import { session } from '$lib/stores/session';
	import type { User } from '$lib/types/user';

	// Local state variables
	let firstName = $state<string>('');
	let lastName = $state<string>('');
	let email = $state<string>('');

	let currentPassword = $state<string>('');
	let newPassword = $state<string>('');
	let confirmPassword = $state<string>('');

	let showCurrent = $state(false);
	let showNew = $state(false);
	let showConfirm = $state(false);

	// Seed once from session
	let initialised = $state(false);
	$effect(() => {
		if (initialised) return;
		const s = $session as User | null;
		if (!s) return;

		firstName = s.fname ?? '';
		lastName = s.lname ?? '';
		email = s.email ?? '';
		initialised = true;
	});

	// Simple match validation (no backend yet)
	const pwMismatch = $derived(
		newPassword.length > 0 && confirmPassword.length > 0 && newPassword !== confirmPassword
	);
	const pwNoChange = $derived(
		currentPassword.length > 0 && newPassword.length > 0 && currentPassword === newPassword
	);
	const canSubmitPw = $derived(
		!!currentPassword && !!newPassword && !!confirmPassword && !pwMismatch && !pwNoChange
	);

	// Prevent submit for now, just validate
	function onChangePasswordSubmit(e: SubmitEvent) {
		e.preventDefault();
	}
</script>

<!-- Page wrapper-->
<div class="bg-offwhite mx-auto w-full max-w-3xl space-y-8 rounded-2xl p-10">
	<!-- Section Header -->
	<div>
		<h1 class="text-xl">Account Details</h1>
		<p class="pt-1 text-sm">Log a request to update your details.</p>
	</div>

	<hr />

	<!-- Name -->
	<div>
		<label for="name" class="mb-2 block">Name</label>
		<div class="flex space-x-4">
			<input
				type="text"
				placeholder="First name"
				bind:value={firstName}
				class="placeholder:text-lightgrey focus:border-blue flex-1 rounded-full border px-4 py-2"
			/>
			<input
				type="text"
				placeholder="Last name"
				bind:value={lastName}
				class="placeholder:text-lightgrey focus:border-blue flex-1 rounded-full border px-4 py-2"
			/>
		</div>
	</div>

	<!-- Email -->
	<div>
		<label for="email" class="mb-2 block">Email</label>
		<div class="flex space-x-4">
			<input
				type="email"
				placeholder="Email"
				bind:value={email}
				class="placeholder:text-lightgrey focus:border-blue flex-1 rounded-full border px-4 py-2"
			/>
		</div>
	</div>

	<!-- Save Changes Button -->
	<div class="mt-10 flex justify-center">
		<Button class="bg-blue hover:text-blue text-sm">Save</Button>
	</div>

	<!-- Section Header -->
	<div>
		<h2 class="text-xl">Change Password</h2>
		<p class="pt-1 text-sm">
			Password must be at least 8 characters and contain a mix of letters, numbers & symbols.
		</p>
	</div>

	<hr />

	<!-- Password -->
	<div>
		<form onsubmit={onChangePasswordSubmit} class="space-y-4" novalidate>
			<!-- Current password -->
			<div class="relative">
				<label for="current_password" class="sr-only">Current password</label>
				<input
					id="current_password"
					type={showCurrent ? 'text' : 'password'}
					autocomplete="current-password"
					placeholder="Current password"
					bind:value={currentPassword}
					class="placeholder:text-lightgrey focus:border-blue w-full rounded-full border px-4 py-2"
				/>
				<PasswordVisibility
					show={showCurrent}
					toggle={() => (showCurrent = !showCurrent)}
					class="absolute top-1/2 right-4 h-5 w-5 -translate-y-1/2"
				/>
			</div>

			<!-- New password -->
			<div class="relative">
				<label for="new_password" class="sr-only">New password</label>
				<input
					id="new_password"
					type={showNew ? 'text' : 'password'}
					autocomplete="new-password"
					placeholder="New password"
					bind:value={newPassword}
					class="placeholder:text-lightgrey focus:border-blue w-full rounded-full border px-4 py-2"
					aria-invalid={pwNoChange || pwMismatch}
				/>
				<PasswordVisibility
					show={showNew}
					toggle={() => (showNew = !showNew)}
					class="absolute top-1/2 right-4 h-5 w-5 -translate-y-1/2"
				/>
			</div>

			<!-- Confirm new password -->
			<div class="relative">
				<label for="confirm_password" class="sr-only">Confirm new password</label>
				<input
					id="confirm_password"
					type={showConfirm ? 'text' : 'password'}
					autocomplete="new-password"
					placeholder="Confirm new password"
					bind:value={confirmPassword}
					class="placeholder:text-lightgrey focus:border-blue w-full rounded-full border px-4 py-2"
					aria-invalid={pwMismatch}
				/>
				<PasswordVisibility
					show={showConfirm}
					toggle={() => (showConfirm = !showConfirm)}
					class="absolute top-1/2 right-4 h-5 w-5 -translate-y-1/2"
				/>
			</div>

			<!-- Inline validation messages -->
			{#if pwNoChange}
				<p class="text-red text-sm" aria-live="polite">
					New password must be different from the current password.
				</p>
			{/if}
			{#if pwMismatch}
				<p class="text-red text-sm" aria-live="polite">New passwords don't match.</p>
			{/if}

			<!-- Submit -->
			<div class="mt-10 flex justify-center">
				<Button
					type="submit"
					class="bg-blue hover:text-blue text-sm disabled:cursor-not-allowed disabled:opacity-50"
					disabled={!canSubmitPw}
				>
					Update
				</Button>
			</div>
		</form>
	</div>
</div>
