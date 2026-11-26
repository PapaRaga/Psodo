<script lang="ts">
	import Button from '$lib/components/Button.svelte';
	import PasswordVisibility from '$lib/components/PasswordVisibility.svelte';
	import { adminElevations } from '$lib/stores/adminElevations';
	import { adminSession, type AdminSession } from '$lib/stores/adminSession';
	import type { User } from '$lib/types/user';
	import ElevationAction from './components/ElevationAction.svelte';
	import ElevationRequestPanel from './components/ElevationRequestPanel.svelte';
	import SearchUsers from './components/SearchUsersModal.svelte';

	type UserStatusAction = '' | 'ACTIVATE_USER' | 'DEACTIVATE_USER';
	type UserManagementAction = '' | 'CREATE_USER' | 'CREATE_USER_GROUP' | 'ASSIGN_USER_GROUP';
	type OrgManagementAction =
		| ''
		| 'ADD_ORG_REPORT_FORMAT'
		| 'REMOVE_ORG_REPORT_FORMAT'
		| 'ADD_GROUP_REPORT_FORMAT'
		| 'REMOVE_GROUP_REPORT_FORMAT';

	type UserGroup = {
		user_group_id: string;
		name: string;
		description: string | null;
	};

	type CustomReportFormat = {
		custom_format_id: string;
		title: string;
	};

	let searchOpen = $state(false);

	const admin = $derived<AdminSession | null>($adminSession);

	let selectedUsers = $state<User[]>([]);
	let selectedUserIds = $state<string[]>([]);
	let confirmedUserIds = $state<string[]>([]);

	let userManagementSuccess = $state<string | null>(null);
	let userStatusSuccess = $state<string | null>(null);
	let userStatusError = $state<string | null>(null);
	let resetPasswordSuccess = $state<string | null>(null);

	let createUserPasswordErrors = $state<string[]>([]);
	let resetPasswordErrors = $state<string[]>([]);

	let showCreateUserPassword = $state(false);

	let selectedUserStatusAction = $state<UserStatusAction>('');
	let previousStatusAction = $state<UserStatusAction>('');
	let statusProcessing = $state(false);

	let selectedUserManagementAction = $state<UserManagementAction>('');
	let previousUserManagementAction = $state<UserManagementAction>('');

	let selectedOrgManagementAction = $state<OrgManagementAction>('');

	let customReportFormats = $state<CustomReportFormat[]>([]);
	let selectedReportFormatId = $state('');
	let selectedGroupId = $state('');

	let orgManagementError = $state<string | null>(null);
	let orgManagementSuccess = $state<string | null>(null);
	let loadingReportFormats = $state(false);

	let newUser = $state({
		fname: '',
		lname: '',
		username: '',
		email: '',
		password: '',
		user_group_id: ''
	});

	let createUserError = $state<string | null>(null);

	let newUserGroup = $state({
		name: '',
		description: ''
	});

	let createUserGroupError = $state<string | null>(null);

	let assignUserGroupId = $state('');
	let assignUserGroupError = $state<string | null>(null);

	let userGroups = $state<UserGroup[]>([]);
	let loadingUserGroups = $state(false);

	$effect(() => {
		if (selectedUserStatusAction !== previousStatusAction) {
			userStatusSuccess = null;
			userStatusError = null;
			previousStatusAction = selectedUserStatusAction;
		}
	});

	$effect(() => {
		if (
			selectedUserManagementAction === 'ASSIGN_USER_GROUP' ||
			selectedUserManagementAction === 'CREATE_USER'
		) {
			void fetchUserGroups();
		}
	});

	$effect(() => {
		if (selectedUserManagementAction !== previousUserManagementAction) {
			userManagementSuccess = null;
			createUserError = null;
			createUserGroupError = null;
			assignUserGroupError = null;
			previousUserManagementAction = selectedUserManagementAction;
		}
	});

	$effect(() => {
		if (!selectedOrgManagementAction) return;
		void fetchCustomReportFormats();
		void fetchUserGroups();
	});

	async function fetchUserGroups() {
		loadingUserGroups = true;

		try {
			const res = await fetch('/api/admins/users/groups', {
				method: 'GET',
				credentials: 'include'
			});

			if (!res.ok) return;
			userGroups = await res.json();
		} catch {
			// Keep current values when request fails.
		} finally {
			loadingUserGroups = false;
		}
	}

	async function executeUserStatus(): Promise<boolean> {
		if (!selectedUserStatusAction || confirmedUserIds.length === 0) return false;

		statusProcessing = true;
		userStatusError = null;
		userStatusSuccess = null;

		const userCount = confirmedUserIds.length;

		try {
			const endpoint = selectedUserStatusAction === 'ACTIVATE_USER' ? 'activate' : 'deactivate';

			await Promise.all(
				confirmedUserIds.map((userId) =>
					fetch(`/api/admins/users/${userId}/${endpoint}`, {
						method: 'PUT',
						credentials: 'include'
					}).then((res) => {
						if (!res.ok) throw new Error('Failed status update');
					})
				)
			);

			confirmedUserIds = [];
			selectedUserIds = [];
			selectedUsers = [];

			userStatusSuccess =
				userCount === 1
					? selectedUserStatusAction === 'ACTIVATE_USER'
						? 'User activated successfully.'
						: 'User deactivated successfully.'
					: selectedUserStatusAction === 'ACTIVATE_USER'
						? `${userCount} users activated successfully.`
						: `${userCount} users deactivated successfully.`;

			setTimeout(() => {
				userStatusSuccess = null;
			}, 3000);

			return true;
		} catch {
			userStatusError = 'Operation failed for one or more users.';
			return false;
		} finally {
			statusProcessing = false;
		}
	}

	async function executeUserManagement(): Promise<boolean> {
		userManagementSuccess = null;

		let success = false;

		switch (selectedUserManagementAction) {
			case 'CREATE_USER':
				success = await createUser();
				if (success) userManagementSuccess = 'User created successfully.';
				break;
			case 'CREATE_USER_GROUP':
				success = await createUserGroup();
				if (success) userManagementSuccess = 'User group created successfully.';
				break;
			case 'ASSIGN_USER_GROUP':
				success = await assignUserGroup();
				if (success) userManagementSuccess = 'User(s) assigned to group successfully.';
				break;
			default:
				success = false;
		}

		return success;
	}

	async function createUser(): Promise<boolean> {
		createUserPasswordErrors = validatePassword(newUser.password);
		if (createUserPasswordErrors.length > 0) return false;

		createUserError = null;

		try {
			const res = await fetch('/api/admins/users', {
				method: 'POST',
				credentials: 'include',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({
					fname: newUser.fname,
					lname: newUser.lname,
					username: newUser.username,
					email: newUser.email,
					password: newUser.password,
					user_group_id: newUser.user_group_id || null
				})
			});

			if (!res.ok) {
				const data = await res.json().catch(() => null);
				const detail = data?.detail;
				createUserError = Array.isArray(detail)
					? detail.map((e: { msg: string }) => e.msg).join(', ')
					: detail || 'Failed to create user.';
				return false;
			}

			newUser = {
				fname: '',
				lname: '',
				username: '',
				email: '',
				password: '',
				user_group_id: ''
			};

			return true;
		} catch {
			createUserError = 'Unexpected error occurred.';
			return false;
		}
	}

	async function createUserGroup(): Promise<boolean> {
		createUserGroupError = null;
		if (!admin) return false;

		try {
			const res = await fetch('/api/admins/user-groups', {
				method: 'POST',
				credentials: 'include',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({
					name: newUserGroup.name,
					description: newUserGroup.description || null,
					organisation_id: admin.organisation_id
				})
			});

			if (!res.ok) {
				const data = await res.json().catch(() => null);
				createUserGroupError = data?.detail || 'Failed to create user group.';
				return false;
			}

			newUserGroup = {
				name: '',
				description: ''
			};

			await fetchUserGroups();
			return true;
		} catch {
			createUserGroupError = 'Unexpected error occurred.';
			return false;
		}
	}

	async function assignUserGroup(): Promise<boolean> {
		assignUserGroupError = null;

		if (!assignUserGroupId || selectedUserIds.length === 0) {
			assignUserGroupError = 'Please select user(s) and provide a user group ID.';
			return false;
		}

		try {
			await Promise.all(
				selectedUserIds.map((userId) =>
					fetch(`/api/admins/users/${userId}/set-user-group/${assignUserGroupId}`, {
						method: 'PUT',
						credentials: 'include'
					}).then(async (res) => {
						if (!res.ok) {
							const data = await res.json().catch(() => null);
							throw new Error(data?.detail || `Failed for ${userId}`);
						}
					})
				)
			);

			assignUserGroupId = '';
			return true;
		} catch (error) {
			assignUserGroupError = error instanceof Error ? error.message : 'Failed to assign user group.';
			return false;
		}
	}

	async function resetPassword(newPassword?: string): Promise<boolean> {
		resetPasswordErrors = [];
		resetPasswordSuccess = null;

		if (!newPassword || confirmedUserIds.length === 0) return false;

		resetPasswordErrors = validatePassword(newPassword);
		if (resetPasswordErrors.length > 0) return false;

		const userCount = confirmedUserIds.length;

		try {
			for (const userId of confirmedUserIds) {
				const res = await fetch(`/api/admins/users/${userId}/reset-password`, {
					method: 'PATCH',
					credentials: 'include',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify({ new_password: newPassword })
				});

				if (!res.ok) return false;
			}

			confirmedUserIds = [];
			selectedUserIds = [];
			selectedUsers = [];

			resetPasswordSuccess =
				userCount === 1
					? 'Password reset successfully.'
					: `Passwords reset successfully for ${userCount} users.`;

			setTimeout(() => {
				resetPasswordSuccess = null;
			}, 3000);

			return true;
		} catch {
			resetPasswordErrors = ['Failed to reset password for one or more users.'];
			return false;
		}
	}

	async function fetchCustomReportFormats() {
		loadingReportFormats = true;

		try {
			const res = await fetch('/api/admins/custom-report-formats', {
				method: 'GET',
				credentials: 'include'
			});

			if (!res.ok) return;
			customReportFormats = await res.json();
		} catch {
			// Keep current values when request fails.
		} finally {
			loadingReportFormats = false;
		}
	}

	function getOrgSuccessMessage() {
		switch (selectedOrgManagementAction) {
			case 'ADD_ORG_REPORT_FORMAT':
				return 'Report format successfully added to organisation.';
			case 'REMOVE_ORG_REPORT_FORMAT':
				return 'Report format successfully removed from organisation.';
			case 'ADD_GROUP_REPORT_FORMAT':
				return 'Report format successfully added to group.';
			case 'REMOVE_GROUP_REPORT_FORMAT':
				return 'Report format successfully removed from group.';
			default:
				return 'Operation completed successfully.';
		}
	}

	function showTemporarySuccess(message: string, duration = 3000) {
		orgManagementSuccess = message;
		setTimeout(() => {
			orgManagementSuccess = '';
		}, duration);
	}

	async function executeOrgManagement(): Promise<boolean> {
		orgManagementError = null;
		orgManagementSuccess = null;

		if (!selectedReportFormatId) {
			orgManagementError = 'Please select a report format.';
			return false;
		}

		if (
			(selectedOrgManagementAction === 'ADD_GROUP_REPORT_FORMAT' ||
				selectedOrgManagementAction === 'REMOVE_GROUP_REPORT_FORMAT') &&
			!selectedGroupId
		) {
			orgManagementError = 'Please select a user group.';
			return false;
		}

		try {
			let res: Response;

			switch (selectedOrgManagementAction) {
				case 'ADD_ORG_REPORT_FORMAT':
					res = await fetch(`/api/admins/organisation/custom-report-formats/${selectedReportFormatId}`, {
						method: 'PUT',
						credentials: 'include'
					});
					break;
				case 'REMOVE_ORG_REPORT_FORMAT':
					res = await fetch(`/api/admins/organisation/custom-report-formats/${selectedReportFormatId}`, {
						method: 'DELETE',
						credentials: 'include'
					});
					break;
				case 'ADD_GROUP_REPORT_FORMAT':
					res = await fetch(
						`/api/admins/user-groups/${selectedGroupId}/custom-report-formats/${selectedReportFormatId}`,
						{
							method: 'PUT',
							credentials: 'include'
						}
					);
					break;
				case 'REMOVE_GROUP_REPORT_FORMAT':
					res = await fetch(
						`/api/admins/user-groups/${selectedGroupId}/custom-report-formats/${selectedReportFormatId}`,
						{
							method: 'DELETE',
							credentials: 'include'
						}
					);
					break;
				default:
					return false;
			}

			if (!res.ok) {
				const data = await res.json().catch(() => null);
				orgManagementError = data?.detail || 'Operation failed.';
				return false;
			}

			await fetchCustomReportFormats();

			if (
				selectedOrgManagementAction === 'REMOVE_ORG_REPORT_FORMAT' ||
				selectedOrgManagementAction === 'REMOVE_GROUP_REPORT_FORMAT'
			) {
				selectedReportFormatId = '';
			}

			showTemporarySuccess(getOrgSuccessMessage());
			return true;
		} catch {
			orgManagementError = 'Operation failed.';
			return false;
		}
	}

	function validatePassword(password: string): string[] {
		const errors: string[] = [];

		if (password.length < 12) errors.push('At least 12 characters');
		if (!/[A-Z]/.test(password)) errors.push('At least one uppercase letter');
		if (!/[a-z]/.test(password)) errors.push('At least one lowercase letter');
		if (!/[0-9]/.test(password)) errors.push('At least one number');
		if (!/[^A-Za-z0-9]/.test(password)) errors.push('At least one symbol');

		return errors;
	}

</script>

<div class="flex w-full justify-center px-8 py-10">
	<div class="w-full max-w-[1750px] space-y-8">
		<h1 class="text-center text-2xl font-semibold">User Administration</h1>

		<div class="grid grid-cols-3 items-start gap-6">
			<div class="space-y-6">
				<ElevationRequestPanel />
			</div>

			<div class="space-y-6">
				<div class="ds-card space-y-4 p-6">
					<h2 class="text-lg font-medium">Select Users</h2>

					<Button
						unstyled
						type="button"
						class="w-full rounded-lg border border-lightgrey px-4 py-2 text-left transition hover:bg-lightgrey/30"
						onclick={() => (searchOpen = true)}
					>
						<p class="font-medium">{selectedUsers.length > 0 ? `${selectedUsers.length} users selected` : 'Add users'}</p>
					</Button>

					{#if selectedUsers.length > 0}
						<div class="space-y-2">
							{#each selectedUsers as user (user.user_id)}
								<div class="flex items-center justify-between rounded border px-3 py-2">
									<span>{user.fname} {user.lname}</span>
									<Button
										type="button"
										class="bg-red hover:text-red"
										onclick={() => {
											selectedUsers = selectedUsers.filter((u) => u.user_id !== user.user_id);
											selectedUserIds = selectedUserIds.filter((id) => id !== user.user_id);
											confirmedUserIds = [...selectedUserIds];
										}}
									>
										Remove
									</Button>
								</div>
							{/each}
						</div>
					{/if}
				</div>
				<div class="ds-card space-y-4 p-6">
					<h2 class="text-lg font-medium">User Management</h2>

					<select class="w-full rounded-lg border px-4 py-2" bind:value={selectedUserManagementAction}>
						<option value="">Select Action</option>
						<option value="CREATE_USER">Create User</option>
						<option value="CREATE_USER_GROUP">Create User Group</option>
						<option value="ASSIGN_USER_GROUP">Assign User to Group</option>
					</select>

					{#if selectedUserManagementAction}
						<ElevationAction
							scope="USER_MANAGEMENT"
							disabled={false}
							onExecute={executeUserManagement}
							autoRevoke={false}
							showRequestControls={false}
							showPendingStatus={false}
						/>
					{/if}

					{#if selectedUserManagementAction === 'CREATE_USER' && $adminElevations.USER_MANAGEMENT?.status === 'active'}
						<div class="space-y-3 border-t pt-4">
							<input type="text" placeholder="First Name" class="w-full rounded-md border px-3 py-2" bind:value={newUser.fname} />
							<input type="text" placeholder="Last Name" class="w-full rounded-md border px-3 py-2" bind:value={newUser.lname} />
							<input type="text" placeholder="Username" class="w-full rounded-md border px-3 py-2" bind:value={newUser.username} />
							<input type="email" placeholder="Email" class="w-full rounded-md border px-3 py-2" bind:value={newUser.email} />

							<div class="relative">
								<input
									type={showCreateUserPassword ? 'text' : 'password'}
									placeholder="Password"
									class="w-full rounded-md border px-3 py-2 pr-12"
									bind:value={newUser.password}
								/>
								<PasswordVisibility
									show={showCreateUserPassword}
									toggle={() => (showCreateUserPassword = !showCreateUserPassword)}
								/>
							</div>

							{#if newUser.password}
								<ul class="mt-2 space-y-1 text-sm">
									{#each validatePassword(newUser.password) as error (error)}
										<li class="text-red">• {error}</li>
									{/each}
								</ul>
							{/if}

							<select class="w-full rounded-md border px-3 py-2" bind:value={newUser.user_group_id}>
								<option value="">No User Group (optional)</option>
								{#each userGroups as group (group.user_group_id)}
									<option value={group.user_group_id}>{group.name} — {group.description}</option>
								{/each}
							</select>

							{#if createUserError}
								<p class="text-sm text-red">{createUserError}</p>
							{/if}
						</div>
					{/if}

					{#if selectedUserManagementAction === 'CREATE_USER_GROUP' && $adminElevations.USER_MANAGEMENT?.status === 'active'}
						<div class="space-y-3 border-t pt-4">
							<input type="text" placeholder="Group Name" class="w-full rounded-md border px-3 py-2" bind:value={newUserGroup.name} />
							<textarea placeholder="Description (optional)" class="w-full rounded-md border px-3 py-2" rows="3" bind:value={newUserGroup.description}></textarea>

							{#if createUserGroupError}
								<p class="text-sm text-red">{createUserGroupError}</p>
							{/if}
						</div>
					{/if}

					{#if selectedUserManagementAction === 'ASSIGN_USER_GROUP' && $adminElevations.USER_MANAGEMENT?.status === 'active'}
						<div class="space-y-3 border-t pt-4">
							<select class="w-full rounded-md border px-3 py-2" bind:value={assignUserGroupId} disabled={loadingUserGroups}>
								<option value="">Select User Group</option>
								{#each userGroups as group (group.user_group_id)}
									<option value={group.user_group_id}>{group.name} — {group.description}</option>
								{/each}
							</select>

							{#if assignUserGroupError}
								<p class="text-sm text-red">{assignUserGroupError}</p>
							{/if}
						</div>
					{/if}

					{#if userManagementSuccess}
						<div class="rounded-md border border-blue/40 bg-blue/10 px-3 py-2 text-sm text-carbon">
							{userManagementSuccess}
						</div>
					{/if}
				</div>

				<div class="ds-card space-y-4 p-6">
					<h2 class="text-lg font-medium">User Status Management</h2>

					<select class="w-full rounded-lg border px-4 py-2" bind:value={selectedUserStatusAction}>
						<option value="">Select Action</option>
						<option value="ACTIVATE_USER">Activate User</option>
						<option value="DEACTIVATE_USER">Deactivate User</option>
					</select>

					{#if selectedUserStatusAction}
						<ElevationAction
							scope={selectedUserStatusAction === 'ACTIVATE_USER' ? 'USER_ACTIVATION' : 'USER_DEACTIVATION'}
							disabled={confirmedUserIds.length === 0 || statusProcessing}
							onExecute={executeUserStatus}
							showRequestControls={false}
							showPendingStatus={false}
						/>
					{/if}

					{#if userStatusSuccess}
						<div class="rounded-md border border-blue/40 bg-blue/10 px-3 py-2 text-sm text-carbon">
							{userStatusSuccess}
						</div>
					{/if}

					{#if userStatusError}
						<div class="rounded-md border border-red/50 bg-red/10 px-3 py-2 text-sm text-red">
							{userStatusError}
						</div>
					{/if}
				</div>

				<div class="ds-card space-y-4 p-6">
					<h2 class="text-lg font-medium">Password Reset</h2>

					<ElevationAction
						scope="PASSWORD_RESET"
						disabled={confirmedUserIds.length === 0}
						onExecute={resetPassword}
						showRequestControls={false}
						showPendingStatus={false}
					/>

					{#if resetPasswordErrors.length > 0}
						<ul class="space-y-1 text-sm">
							{#each resetPasswordErrors as error (error)}
								<li class="text-red">• {error}</li>
							{/each}
						</ul>
					{/if}

					{#if resetPasswordSuccess}
						<div class="rounded-md border border-blue/40 bg-blue/10 px-3 py-2 text-sm text-carbon">
							{resetPasswordSuccess}
						</div>
					{/if}
				</div>
			</div>

			<div class="space-y-6">
				<div class="ds-card space-y-4 p-6">
					<h2 class="text-lg font-medium">Organisation Management</h2>

					<select class="w-full rounded-lg border px-4 py-2" bind:value={selectedOrgManagementAction}>
						<option value="">Select Action</option>
						<option value="ADD_ORG_REPORT_FORMAT">Add Report Format to Organisation</option>
						<option value="REMOVE_ORG_REPORT_FORMAT">Remove Report Format from Organisation</option>
						<option value="ADD_GROUP_REPORT_FORMAT">Add Report Format to User Group</option>
						<option value="REMOVE_GROUP_REPORT_FORMAT">Remove Report Format from User Group</option>
					</select>

					{#if selectedOrgManagementAction}
						<ElevationAction
							scope="ORG_MANAGEMENT"
							disabled={false}
							onExecute={executeOrgManagement}
							autoRevoke={false}
							showRequestControls={false}
							showPendingStatus={false}
						/>
					{/if}

					{#if selectedOrgManagementAction && $adminElevations.ORG_MANAGEMENT?.status === 'active'}
						<div class="space-y-3 border-t pt-4">
							<select class="w-full rounded-md border px-3 py-2" bind:value={selectedReportFormatId} disabled={loadingReportFormats}>
								<option value="">Select Report Format</option>
								{#each customReportFormats as format (format.custom_format_id)}
									<option value={format.custom_format_id}>{format.title}</option>
								{/each}
							</select>

							{#if selectedOrgManagementAction === 'ADD_GROUP_REPORT_FORMAT' || selectedOrgManagementAction === 'REMOVE_GROUP_REPORT_FORMAT'}
								<select class="w-full rounded-md border px-3 py-2" bind:value={selectedGroupId}>
									<option value="">Select User Group</option>
									{#each userGroups as group (group.user_group_id)}
										<option value={group.user_group_id}>{group.name}</option>
									{/each}
								</select>
							{/if}

							{#if orgManagementError}
								<p class="text-sm text-red">{orgManagementError}</p>
							{/if}
						</div>
					{/if}

					{#if orgManagementSuccess}
						<div class="rounded-md border border-blue/40 bg-blue/10 px-3 py-2 text-sm text-carbon">
							{orgManagementSuccess}
						</div>
					{/if}
				</div>
			</div>
		</div>
	</div>
</div>

<SearchUsers
	open={searchOpen}
	orgId={admin?.organisation_id ?? ''}
	initialSelectedUsers={selectedUsers}
	onConfirm={(users) => {
		selectedUsers = users;
		selectedUserIds = users.map((u) => u.user_id);
		confirmedUserIds = [...selectedUserIds];
	}}
	onClose={() => (searchOpen = false)}
/>
