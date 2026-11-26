<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import EmptyState from '$lib/components/ui/EmptyState.svelte';
	import type { User } from '$lib/types/user';
	import ModalShell from '$lib/components/ui/ModalShell.svelte';
	import ModalBody from '$lib/components/ui/modal/ModalBody.svelte';
	import ModalHeader from '$lib/components/ui/modal/ModalHeader.svelte';
	import { searchUsers } from '../api/searchUsers';

	// Props
	type Props = {
		open: boolean;
		orgId: string;
		selectedUserId?: string | null;
		initialSelectedUsers?: User[];
		onClose: () => void;
		onSelect?: (u: User) => void;
		onConfirm?: (users: User[]) => void;
	};

	let {
		open,
		orgId,
		selectedUserId,
		initialSelectedUsers = [],
		onClose,
		onSelect,
		onConfirm
	}: Props = $props();
	$effect(() => {
		void orgId;
		void selectedUserId;
	});

	// Local state
	let query = $state('');
	let results = $state<User[]>([]);
	let busy = $state(false);
	let error = $state<string | null>(null);
	let selectedUsers = $state<User[]>([]);

	async function runSearch() {
		if (!query.trim()) {
			results = [];
			return;
		}

		busy = true;
		error = null;

		try {
			results = await searchUsers(query);
		} catch {
			error = 'Failed to search users.';
		} finally {
			busy = false;
		}
	}

	// Debounced auto-search
	let searchTimeout: ReturnType<typeof setTimeout>;

	$effect(() => {
		if (!open) return;

		clearTimeout(searchTimeout);

		if (selectedUsers.length === 0 && initialSelectedUsers.length > 0) {
			selectedUsers = [...initialSelectedUsers];
		}

		if (!query.trim()) {
			results = [];
			return;
		}

		searchTimeout = setTimeout(runSearch, 300);
	});

	function reset() {
		query = '';
		results = [];
		error = null;
		selectedUsers = [];
	}

	function closeModal() {
		reset();
		onClose();
	}

	function toggleUser(user: User) {
		if (selectedUsers.some((u) => u.user_id === user.user_id)) {
			selectedUsers = selectedUsers.filter((u) => u.user_id !== user.user_id);
			return;
		}

		selectedUsers = [...selectedUsers, user];
	}
</script>

<ModalShell open={open} onClose={onClose} ariaLabelledBy="search-user-title">
	<ModalHeader id="search-user-title" title="Search User" onClose={closeModal} />

			<!-- Search input -->
	<ModalBody>
			<div class="mb-4">
				<input
					class="ds-input w-full"
					placeholder="Search by first name, last name, or email"
					bind:value={query}
				/>
			</div>

			<!-- Results -->
			<div class="max-h-[400px] overflow-y-auto space-y-2">
				{#if busy}
					<EmptyState message="Searching…" />

				{:else if error}
					<EmptyState message={error} tone="error" />

				{:else if results.length === 0 && query}
					<EmptyState message="No users found." />

					{:else}
						{#each results as user (user.user_id)}
							{#if onConfirm}
								<Button
									unstyled
									type="button"
									class={`w-full rounded-xl border px-4 py-3 text-left transition ${
										selectedUsers.some((u) => u.user_id === user.user_id)
											? 'border-blue bg-blue/10 ring-1 ring-blue'
											: 'border-lightgrey hover:bg-lightgrey/30'
									}`}
									onclick={() => toggleUser(user)}
								>
									<p class="font-medium">
										{user.fname} {user.lname}
									</p>
									<p class="text-sm text-grey">
										{user.email}
									</p>
								</Button>
							{:else}
								<Button
									unstyled
									type="button"
									class="w-full rounded-xl border border-lightgrey px-4 py-3 text-left hover:bg-lightgrey/30"
									onclick={() => {
										onSelect?.(user);
										reset();
										onClose();
									}}
								>
									<p class="font-medium">
										{user.fname} {user.lname}
									</p>
									<p class="text-sm text-grey">
										{user.email}
									</p>
								</Button>
							{/if}
						{/each}
					{/if}
				</div>

				{#if onConfirm && selectedUsers.length > 0}
					<div class="mt-4">
						<Button
							type="button"
							class="bg-blue hover:text-blue w-full"
							onclick={() => {
								onConfirm(selectedUsers);
								reset();
								onClose();
							}}
						>
							Confirm ({selectedUsers.length})
						</Button>
					</div>
				{/if}
	</ModalBody>
</ModalShell>
