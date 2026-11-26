<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import { onMount } from 'svelte';

	let selectedElevationId: string | null = null;
	let pollInterval: ReturnType<typeof setInterval> | null = null;
	const PANEL_POLL_INTERVAL_MS = 15000;

	type ElevationItem = {
		request_id: string;
		requestor_id: string;
		scopes: string[];
		duration: number;
		requested_at: string;
		admin_name?: string;
	};

	type ActiveElevationItem = {
		elevation_id: string;
		user_id: string;
		scopes: string[];
		expires_at: string;
		admin_name?: string;
	};

	let elevations: ElevationItem[] = [];
	let loading = true;
	let error: string | null = null;
	let showActive = false;
	let selectedActiveElevationId: string | null = null;
	let activeElevations: ActiveElevationItem[] = [];

	function withCacheBust(url: string): string {
		const separator = url.includes('?') ? '&' : '?';
		return `${url}${separator}_ts=${Date.now()}`;
	}

	async function loadElevations() {
		loading = true;
		await fetchElevations();
		loading = false;
	}

	async function fetchElevations() {
		try {
			const res = await fetch(withCacheBust('/api/admins/pending-elevation-requests'), {
				method: 'GET',
				credentials: 'include'
			});

			if (!res.ok) throw new Error();

			const data: ElevationItem[] = await res.json();

			// Fetch admin names in parallel
			const enriched = await Promise.all(
				data.map(async (e) => {
					try {
						const adminRes = await fetch(`/api/admins/${e.requestor_id}`, {
							method: 'GET',
							credentials: 'include'
						});

						if (!adminRes.ok) return e;

						const adminData = await adminRes.json();

						return {
							...e,
							admin_name: adminData
								? `${adminData.fname} ${adminData.lname}`
								: 'Unknown Admin'
						};
					} catch {
						return e;
					}
				})
			);

			elevations = enriched;
			//hasPendingElevation = enriched.length > 0;

			if (
				!showActive &&
				selectedElevationId &&
				!enriched.find((e) => e.request_id === selectedElevationId)
			) {
				selectedElevationId = null;
			}

			error = null;
		} catch {
			error = 'Unable to fetch elevations';
		}
	}

	async function fetchActiveElevations() {
		try {
			const res = await fetch(withCacheBust('/api/admins/elevations'), {
				method: 'GET',
				credentials: 'include'
			});

			if (!res.ok) throw new Error();

			const data: ActiveElevationItem[] = await res.json();

			const enriched = await Promise.all(
				data.map(async (e) => {
					try {
						const adminRes = await fetch(`/api/admins/${e.user_id}`, {
							method: 'GET',
							credentials: 'include'
						});

						if (!adminRes.ok) return e;

						const adminData = await adminRes.json();

						return {
							...e,
							admin_name: adminData
								? `${adminData.fname} ${adminData.lname}`
								: 'Unknown Admin'
						};
					} catch {
						return e;
					}
				})
			);

			activeElevations = enriched.filter((e) => isElevationStillActive(e.expires_at));

			if (
				selectedActiveElevationId &&
				!activeElevations.find((a) => a.elevation_id === selectedActiveElevationId)
			) {
				selectedActiveElevationId = null;
			}
		} catch {
			console.error('Failed to fetch active elevations');
		}
	}

	async function approve(request_id: string) {
		try {
			const res = await fetch(`/api/admins/approve-elevation/${request_id}`, {
				method: 'POST',
				credentials: 'include'
			});

			if (!res.ok) throw new Error();

			await Promise.all([fetchElevations(), fetchActiveElevations()]);
		} catch {
			error = 'Failed to approve elevation';
		}
	}

	/*
	async function revoke(request_id: string) {
		try {
			const res = await fetch(
				`/api/admins/revoke-elevation/${request_id}`,
				{
					method: 'POST',
					credentials: 'include'
				}
			);

			if (!res.ok) throw new Error();

			await fetchElevations();
		} catch {
			error = 'Failed to revoke elevation';
		}
	}
	*/

	async function revokeActive(elevation_id: string) {
		try {
			const res = await fetch(`/api/admins/revoke-elevation/${elevation_id}`, {
				method: 'POST',
				credentials: 'include'
			});

			if (!res.ok) throw new Error();

			await Promise.all([fetchActiveElevations(), fetchElevations()]);
		} catch {
			error = 'Failed to revoke active elevation';
		}
	}

	async function reject(id: string) {
		const res = await fetch(`/api/admins/reject-elevation/${id}`, {
			method: 'POST',
			credentials: 'include'
		});

		if (!res.ok) {
			console.error('Reject failed');
			return;
		}

		elevations = elevations.filter((e) => e.request_id !== id);
	}

	function formatScopes(scopes: string[]) {
		return scopes.map((s) => s.replace(/_/g, ' ').toLowerCase()).join(', ');
	}

	onMount(() => {
		loadElevations();
		fetchActiveElevations();

		const refreshIfVisible = async () => {
			if (document.visibilityState !== 'visible') return;
			await Promise.all([fetchElevations(), fetchActiveElevations()]);
		};

		const handleVisibilityChange = () => {
			if (document.visibilityState === 'visible') {
				void refreshIfVisible();
			}
		};

		document.addEventListener('visibilitychange', handleVisibilityChange);
		pollInterval = setInterval(() => void refreshIfVisible(), PANEL_POLL_INTERVAL_MS);

		return () => {
			document.removeEventListener('visibilitychange', handleVisibilityChange);
			if (pollInterval !== null) {
				clearInterval(pollInterval);
			}
		};
	});

	function getRemainingMinutes(expires_at: string | undefined) {
		const time = getExpiryTimestamp(expires_at);
		if (time === null || isNaN(time)) return null;

		return Math.max(0, Math.floor((time - Date.now()) / 60000));
	}

	function getExpiryTimestamp(expires_at: string | undefined) {
		if (!expires_at) return null;
		return new Date(expires_at).getTime();
	}

	function isElevationStillActive(expires_at: string | undefined) {
		const time = getExpiryTimestamp(expires_at);
		// Treat missing/invalid expiry as active so we don't hide legitimate records.
		if (time === null || isNaN(time)) return true;
		return time > Date.now();
	}

	function formatRequestedAt(value: string | undefined) {
		if (!value) return 'Unknown';
		const date = new Date(value);
		if (isNaN(date.getTime())) return 'Unknown';
		return date.toLocaleString();
	}
</script>

<div class="bg-offwhite flex h-full min-h-0 flex-col">
	<div class="border-darkgrey flex h-[84px] flex-col justify-center border-b p-3">
		<div class="flex items-center justify-between gap-3">
			<h2 class="truncate text-xl font-light">Elevation Requests</h2>

			<div class="ui-segmented-control flex items-center rounded-full p-1">
				<Button
					unstyled
					type="button"
					class={`rounded-full px-3 py-1 text-sm ${
						!showActive ? 'bg-blue text-offwhite' : 'text-darkgrey ui-segmented-option'
					}`}
					onclick={() => (showActive = false)}
				>
					Pending ({elevations.length})
				</Button>
				<Button
					unstyled
					type="button"
					class={`rounded-full px-3 py-1 text-sm ${
						showActive ? 'bg-blue text-offwhite' : 'text-darkgrey ui-segmented-option'
					}`}
					onclick={() => (showActive = true)}
				>
					Active ({activeElevations.length})
				</Button>
			</div>
		</div>
	</div>

	<div class="scrollable flex-1 overflow-y-auto">
		{#if loading}
			<div class="flex h-full items-center justify-center px-4">
				<p class="text-darkgrey">Loading…</p>
			</div>
		{:else if error}
			<div class="flex h-full items-center justify-center px-4">
				<p class="text-red">{error}</p>
			</div>
		{:else if (showActive ? activeElevations.length : elevations.length) === 0}
			<div class="flex h-full items-center justify-center px-4">
				<p class="text-darkgrey">No elevations.</p>
			</div>
		{:else if showActive}
			{#each activeElevations as e (e.elevation_id)}
				<div
					class={`border-darkgrey w-full border-b px-4 py-3 transition ${
						selectedActiveElevationId === e.elevation_id
							? 'bg-blue text-offwhite'
							: 'bg-offwhite text-darkgrey hover:brightness-95'
					}`}
				>
					<div class="flex items-start justify-between gap-4">
						<Button
							unstyled
							type="button"
							onclick={() => {
								selectedActiveElevationId =
									selectedActiveElevationId === e.elevation_id ? null : e.elevation_id;
							}}
							class="min-w-0 flex-1 text-left"
						>
							<p class="truncate font-medium">{e.admin_name ?? 'Unknown Admin'}</p>
							<p class="truncate text-sm opacity-70">Scopes: {formatScopes(e.scopes)}</p>
							<p class="text-sm opacity-70">
								{#if getRemainingMinutes(e.expires_at) !== null}
									Remaining time: {getRemainingMinutes(e.expires_at)} min
								{:else}
									No expiry
								{/if}
							</p>
							<p class="mt-1 text-sm text-blue-600">Status: Active</p>
						</Button>

						{#if selectedActiveElevationId === e.elevation_id}
							<div class="flex shrink-0 items-center">
								<Button
									type="button"
									onclick={() => revokeActive(e.elevation_id)}
									class="bg-red hover:text-red text-sm"
								>
									Revoke
								</Button>
							</div>
						{/if}
					</div>
				</div>
			{/each}
		{:else}
			{#each elevations as e (e.request_id)}
				<div
					class={`border-darkgrey w-full border-b px-4 py-3 transition ${
						selectedElevationId === e.request_id
							? 'bg-blue text-offwhite'
							: 'bg-offwhite text-darkgrey hover:brightness-95'
					}`}
				>
					<div class="flex items-start justify-between gap-4">
						<Button
							unstyled
							type="button"
							onclick={() => {
								selectedElevationId = selectedElevationId === e.request_id ? null : e.request_id;
							}}
							class="min-w-0 flex-1 text-left"
						>
							<p class="truncate font-medium">{e.admin_name ?? 'Unknown Admin'}</p>
							<p class="truncate text-sm opacity-70">Scopes: {formatScopes(e.scopes)}</p>
							<p class="text-sm opacity-70">Duration: {e.duration} minutes</p>
							<p class="text-sm opacity-70">Requested: {formatRequestedAt(e.requested_at)}</p>
							<p class="mt-1 text-sm text-yellow-500">Status: Pending</p>
						</Button>

						{#if selectedElevationId === e.request_id}
							<div class="flex shrink-0 items-center gap-2">
								<Button
									type="button"
									onclick={() => approve(e.request_id)}
									class="bg-blue hover:text-blue text-sm"
								>
									Approve
								</Button>

								<Button
									type="button"
									onclick={() => reject(e.request_id)}
									class="bg-red hover:text-red text-sm"
								>
									Reject
								</Button>
							</div>
						{/if}
					</div>
				</div>
			{/each}
		{/if}
	</div>
</div>
