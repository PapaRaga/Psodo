<!-- src/routes/(public)/login/+page.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/state';
	import { authenticate } from '$lib/api/auth';
	import Button from '$lib/components/Button.svelte';
	import PasswordVisibility from '$lib/components/PasswordVisibility.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import CircleCheck from 'lucide-svelte/icons/circle-check';
	import { session, setSession } from '$lib/stores/session';
	import { SvelteSet, SvelteURLSearchParams } from 'svelte/reactivity';

	// Redirect to main if already logged in
	$effect(() => {
		if ($session) goto('/main');
	});

	// Handle token expiration
	$effect(() => {
		const reason = page.url.searchParams.get('reason');
		if (reason === 'expired') {
			errorMessage = 'Your session has expired. Please log in again.';
			invalidFields.clear();
		}
	});

	// Local state variables
	let username = $state('');
	let password = $state('');
	let errorMessage = $state('');
	let invalidFields = new SvelteSet<'username' | 'password'>();
	let authMode = $state<'user' | 'admin' | null>(null);
	let showPassword = $state(false);
	let forgotOpen = $state(false);
	let forgotEmail = $state('');
	let forgotStep = $state<'form' | 'success'>('form');

	// Handle input changes
	function handleUsernameFocus() {
		invalidFields.clear();
		errorMessage = '';
	}

	function openForgot() {
		forgotEmail = '';
		forgotStep = 'form';
		forgotOpen = true;
	}

	function closeForgot() {
		forgotOpen = false;
		forgotStep = 'form';
	}

	// TO DO: wire up password resetting
	function submitForgot(e: Event) {
		e.preventDefault();
		forgotStep = 'success';
	}

	// Main login function
	async function login() {
		if (authMode !== null) return;
		errorMessage = '';
		invalidFields.clear();

		if (!username) invalidFields.add('username');
		if (!password) invalidFields.add('password');

		if (invalidFields.size > 0) {
			errorMessage = 'Please fill in both fields.';
			return;
		}

		authMode = 'user';
		try {
			const user = await authenticate(username, password); // Gets & sets cookie

			if (user.role === 'org_admin' || user.role === 'super_admin') {
				await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' });
				errorMessage = 'Admin accounts must use the admin sign-in button.';
				return;
			}

			setSession(user); // Store user info in session
			goto('/main');
		} catch (err) {
			const msg = (err as Error).message?.toLowerCase() || '';

			if (msg.includes('user')) {
				errorMessage = 'Invalid username or email.';
				invalidFields.add('username');
			} else if (msg.includes('password')) {
				errorMessage = 'Incorrect password.';
				invalidFields.add('password');
			} else {
				errorMessage = 'Incorrect username or password.';
			}
		} finally {
			authMode = null;
		}
	}

	async function loginAdmin() {
		if (authMode !== null) return;
		errorMessage = '';
		invalidFields.clear();

		if (!username || !password) {
			if (!username) invalidFields.add('username');
			if (!password) invalidFields.add('password');
			errorMessage = 'Please fill in both fields.';
			return;
		}

		authMode = 'admin';
		try {
			const body = new SvelteURLSearchParams();
			body.append('username', username);
			body.append('password', password);

			const res = await fetch('/api/auth/token', {
				method: 'POST',
				headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
				body,
				credentials: 'include'
			});

			if (!res.ok) {
				throw new Error('Invalid admin credentials');
			}

			const meRes = await fetch('/api/auth/me/', { credentials: 'include' });
			if (!meRes.ok) throw new Error('Failed to verify role');
			const user = await meRes.json();

			if (user.role !== 'org_admin' && user.role !== 'super_admin') {
				await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' });
				throw new Error('Admin access only. Use regular sign-in.');
			}

			goto('/admin');
		} catch (err) {
			errorMessage =
				(err as Error).message || 'Admin login failed. Please check your credentials.';
			invalidFields.add('username');
			invalidFields.add('password');
		} finally {
			authMode = null;
		}
	}

	// Shared input field classes
	const inputClass = `
		h-12 w-full
		rounded-2xl
		border border-slate-200/90
		bg-white/90
		px-4
		text-[15px] text-carbon
		placeholder:text-slate-400
		shadow-sm
		transition
		focus:outline-none
		focus:ring-2 focus:ring-blue/45
	`.trim();
</script>

<div class="auth-scene">
	<div class="relative z-10 flex min-h-screen w-full items-center justify-center px-6 py-10">
		<div class="auth-card auth-login-card w-full max-w-[460px]">
			<div class="auth-brand">
				<img
					src="/logos/wordmark/raw/svg/wordmarkDark.svg"
					alt="Psodo logo"
					class="auth-brand-logo"
					draggable="false"
				/>
			</div>

			<div class="auth-copy">
				<p class="auth-kicker">Secure workspace access</p>
				<h1 class="text-carbon text-3xl leading-tight font-semibold">
					Sign in to your account
				</h1>
				<p class="text-darkgrey mt-2 text-sm">
					Continue your report workflows with one secure login.
				</p>
			</div>

			<form
				onsubmit={(e) => {
					e.preventDefault();
					login();
				}}
				class="mt-8 space-y-3"
			>
				<label for="username" class="sr-only">Username</label>
				<input
					id="username"
					type="text"
					disabled={authMode !== null}
					bind:value={username}
					placeholder="Username"
					onfocus={handleUsernameFocus}
					class={`${inputClass} ${invalidFields.has('username') ? 'border-red ring-red/40 ring-2' : ''}`}
				/>

				<label for="password" class="sr-only">Password</label>
				<div class="relative">
					<input
						id="password"
						type={showPassword ? 'text' : 'password'}
						disabled={authMode !== null}
						bind:value={password}
						placeholder="Password"
						oninput={() => {
							invalidFields.delete('password');
							errorMessage = '';
						}}
						class={`${inputClass} ${invalidFields.has('password') ? 'border-red ring-red/40 ring-2' : ''} pr-11`}
					/>
					<PasswordVisibility
						show={showPassword}
						toggle={() => (showPassword = !showPassword)}
						class="absolute top-1/2 right-4 h-5 w-5 -translate-y-1/2"
					/>
				</div>

				<div class="-mt-1 flex justify-end">
					<button
						type="button"
						disabled={authMode !== null}
						onclick={openForgot}
						class="text-lightgrey decoration-lightgrey hover:text-darkgrey text-xs font-medium underline underline-offset-4 transition"
					>
						Forgot password?
					</button>
				</div>

				<div class="min-h-6 pt-0.5">
					{#if errorMessage}
						<div role="alert"><p class="text-red text-sm">{errorMessage}</p></div>
					{/if}
				</div>

				<div class="space-y-3 pt-0.5">
					<Button
						type="submit"
						class="bg-blue hover:text-blue w-full"
						disabled={authMode !== null}
					>
						{authMode === 'user' ? 'Signing in...' : 'Sign In'}
					</Button>
					<div class="flex items-center gap-3 py-1">
						<span class="h-px flex-1 bg-slate-300/80"></span>
						<span
							class="text-[11px] font-semibold tracking-[0.2em] text-slate-400 uppercase"
							>or</span
						>
						<span class="h-px flex-1 bg-slate-300/80"></span>
					</div>
					<Button
						type="button"
						disabled={authMode !== null}
						class="w-full bg-[#5a6ed9] hover:text-[#5a6ed9]"
						onclick={loginAdmin}
					>
						{authMode === 'admin' ? 'Signing in as Admin...' : 'Sign in as Admin'}
					</Button>
				</div>
			</form>
		</div>

		{#if forgotOpen}
			<ModalShell
				open={forgotOpen}
				onClose={closeForgot}
				ariaLabelledBy="forgot-password"
				panelClass="w-[500px] rounded-2xl bg-white p-6"
				containerClass="fixed inset-0 z-50 flex items-start justify-center px-4 pt-[110px]"
			>
				<ModalHeader
					id="forgot-password"
					title={forgotStep === 'form' ? 'Reset password' : ''}
					titleClass="text-lg text-left"
					onClose={closeForgot}
				/>

				{#if forgotStep === 'form'}
					<ModalBody>
						<p class="text-darkgrey text-sm">
							Enter your email and we'll send a link to change your password.
						</p>

						<form class="mt-4" onsubmit={submitForgot}>
							<input
								id="forgot-email"
								type="email"
								required
								bind:value={forgotEmail}
								placeholder="you@practice.com"
								class={`${inputClass} w-full`}
							/>
							<div class="mt-6 flex gap-3">
								<Button type="submit" class="bg-blue hover:text-blue w-full"
									>Send reset link</Button
								>
							</div>
						</form>
					</ModalBody>
				{:else}
					<ModalBody
						class="mt-2 flex flex-col items-center justify-center gap-3 py-7 text-center"
					>
						<CircleCheck
							class="h-16 w-16 text-[#204f39]"
							strokeWidth={1.7}
							aria-hidden="true"
						/>
						<p class="text-darkgrey text-base">You'll receive a reset link shortly.</p>
					</ModalBody>
				{/if}
			</ModalShell>
		{/if}
	</div>
</div>

<style>
	.auth-scene {
		position: relative;
		min-height: 100vh;
		overflow: hidden;
		background:
			radial-gradient(circle at 20% 18%, rgb(215 224 255) 0%, rgb(215 224 255 / 0%) 52%),
			radial-gradient(circle at 80% 84%, rgb(232 220 255) 0%, rgb(232 220 255 / 0%) 46%),
			linear-gradient(165deg, #f3f7ff 0%, #f9f2ff 100%);
	}

	.auth-card {
		position: relative;
		overflow: hidden;
		border: 1px solid rgb(255 255 255 / 70%);
		border-radius: 30px;
		background: linear-gradient(165deg, rgb(255 255 255 / 93%) 0%, rgb(247 250 255 / 88%) 100%);
		backdrop-filter: blur(12px);
		box-shadow: 0 26px 58px rgb(21 36 76 / 20%);
	}

	.auth-login-card {
		padding: 2.3rem 2rem 2rem;
		animation: authCardIn 360ms cubic-bezier(0.2, 0.9, 0.2, 1) both;
	}

	.auth-brand {
		position: absolute;
		top: 50px;
		left: 50%;
		transform: translateX(-50%);
	}

	.auth-brand-logo {
		height: 56px;
		width: auto;
	}

	.auth-copy {
		margin-top: 6.3rem;
		text-align: center;
	}

	.auth-kicker {
		margin-bottom: 0.35rem;
		font-size: 0.76rem;
		font-weight: 600;
		letter-spacing: 0.14em;
		text-transform: uppercase;
		color: #4f46e5;
	}

	@keyframes authCardIn {
		from {
			opacity: 0;
			transform: translateY(14px) scale(0.985);
		}
		to {
			opacity: 1;
			transform: translateY(0) scale(1);
		}
	}

	@media (max-width: 640px) {
		.auth-login-card {
			padding: 2rem 1.25rem 1.5rem;
			border-radius: 24px;
		}
	}
</style>
