<!-- src/lib/components/AppSidebar.svelte -->
<script lang="ts">
	import { goto } from '$app/navigation';
	import { logout } from '$lib/api/auth';
	import { clearAdminSession } from '$lib/stores/adminSession';
	import { clearSession, session } from '$lib/stores/session';
	import ChevronLeft from 'lucide-svelte/icons/chevron-left';
	import ChevronRight from 'lucide-svelte/icons/chevron-right';
	import CircleHelp from 'lucide-svelte/icons/circle-help';
	import FilePen from 'lucide-svelte/icons/file-pen';
	import Folders from 'lucide-svelte/icons/folders';
	import LayoutDashboard from 'lucide-svelte/icons/layout-dashboard';
	import LogOut from 'lucide-svelte/icons/log-out';
	import Settings from 'lucide-svelte/icons/settings';
	import ShieldCheck from 'lucide-svelte/icons/shield-check';
	import Users from 'lucide-svelte/icons/users';
	import Archive from "lucide-svelte/icons/archive";
	import Button from './Button.svelte';

	type IconComponent = any;
	type NavItem = {
		id: string;
		label: string;
		icon: IconComponent;
		path?: string;
		onActivate?: () => Promise<void>;
	};

	type Props = {
		open?: boolean;
		onToggle?: () => void;
	};

	let { open = false, onToggle }: Props = $props();
	let closedToggleHover = $state(false);
	let isSigningOut = $state(false);
	let hoveredHintId = $state<string | null>(null);

	const mainItems: NavItem[] = [
		{ id: 'workspace', label: 'Workspace', icon: LayoutDashboard, path: '/main' },
		{ id: 'patients', label: 'Patient Management', icon: Users, path: '/patient_management' },
		{ id: 'formats', label: 'Format Creation', icon: FilePen, path: '/custom_report_format' },
		{ id: 'reports', label: 'Report Management', icon: Folders, path: '/report_management' },
		{ id: 'storage', label: 'Storage Browser', icon: Archive, path: '/storage' }
	];
	const orgOwnerItems: NavItem[] = [
		{ id: 'elevations', label: 'Elevations', icon: ShieldCheck, path: '/elevations' }
	];
	const visibleMainItems = $derived(
		$session?.role === 'org_owner' ? [...mainItems, ...orgOwnerItems] : mainItems
	);

	async function signOut() {
		if (isSigningOut) return;
		isSigningOut = true;

		try {
			await logout();
		} catch {
			// Continue with local logout state reset even if request fails.
		}

		clearSession();
		clearAdminSession();
		isSigningOut = false;
		await goto('/login', { replaceState: true });
	}

	const utilityItems: NavItem[] = [
		{ id: 'support', label: 'Support Centre', icon: CircleHelp, path: '/support' },
		{ id: 'settings', label: 'Settings', icon: Settings, path: '/settings' },
		{ id: 'logout', label: 'Log out', icon: LogOut, onActivate: signOut }
	];

	$effect(() => {
		if (open) hoveredHintId = null;
	});

	async function activateItem(item: NavItem) {
		if (item.onActivate) {
			await item.onActivate();
			return;
		}

		if (item.path) {
			await goto(item.path);
		}
	}

	function onItemClick(item: NavItem) {
		void activateItem(item);
	}
</script>

<aside
	id="app-sidebar"
	class={`app-sidebar ${open ? 'is-open' : 'is-closed'}`}
	aria-label="Application sidebar"
>
	<div class="app-sidebar__surface">
		<div class={`app-sidebar__top ${open ? 'is-open' : 'is-closed'}`}>
			{#if open}
				<Button
					unstyled
					type="button"
					class="app-sidebar__control-btn"
					onclick={() => goto('/main')}
					aria-label="Go home"
				>
					<img
						src="/logos/icon/raw/svg/logoDark.svg"
						alt="Psodo logo"
						class="h-6 w-6"
						draggable="false"
					/>
				</Button>

				<Button
					unstyled
					type="button"
					class="app-sidebar__control-btn"
					onclick={() => onToggle?.()}
					aria-label="Close sidebar"
					aria-expanded={open}
					aria-controls="app-sidebar"
				>
					<ChevronLeft
						class="text-darkgrey h-5 w-5"
						strokeWidth={2.2}
						aria-hidden="true"
					/>
				</Button>
			{:else}
				<Button
					unstyled
					type="button"
					class="app-sidebar__control-btn app-sidebar__control-btn--solo"
					onmouseenter={() => (closedToggleHover = true)}
					onmouseleave={() => (closedToggleHover = false)}
					onfocus={() => (closedToggleHover = true)}
					onblur={() => (closedToggleHover = false)}
					onclick={() => onToggle?.()}
					aria-label="Open sidebar"
					aria-expanded={open}
					aria-controls="app-sidebar"
				>
					{#if closedToggleHover}
						<ChevronRight
							class="text-darkgrey h-5 w-5"
							strokeWidth={2.2}
							aria-hidden="true"
						/>
					{:else}
						<img
							src="/logos/icon/raw/svg/logoDark.svg"
							alt="Psodo logo"
							class="h-6 w-6"
							draggable="false"
						/>
					{/if}
				</Button>
			{/if}
		</div>

		<div class="app-sidebar__content">
			<nav class="app-sidebar__group" aria-label="Sidebar navigation">
				{#each visibleMainItems as item, i (item.id)}
					{@const Icon = item.icon}
					<div class="app-sidebar__entry">
						<Button
							unstyled
							type="button"
							class="app-sidebar__item app-sidebar__item--with-icon"
							onclick={() => onItemClick(item)}
							onmouseenter={() => !open && (hoveredHintId = item.id)}
							onmouseleave={() =>
								!open && hoveredHintId === item.id && (hoveredHintId = null)}
							onfocus={() => !open && (hoveredHintId = item.id)}
							onblur={() =>
								!open && hoveredHintId === item.id && (hoveredHintId = null)}
							aria-label={item.label}
						>
							<span class="app-sidebar__icon-hitbox" aria-hidden="true">
								<Icon class="h-5 w-5" strokeWidth={1.9} />
							</span>
							{#if open}<span class="app-sidebar__label">{item.label}</span>{/if}
						</Button>

						{#if !open && hoveredHintId === item.id}
							<div class="app-sidebar__peek-pill" aria-hidden="true">
								{item.label}
							</div>
						{/if}
					</div>

					{#if i < visibleMainItems.length - 1}
						<div class="app-sidebar__divider" aria-hidden="true"></div>
					{/if}
				{/each}
			</nav>

			<div class="app-sidebar__group app-sidebar__group--bottom">
				{#each utilityItems as item (item.id)}
					{@const Icon = item.icon}
					<div class="app-sidebar__divider" aria-hidden="true"></div>

					<div class="app-sidebar__entry">
						<Button
							unstyled
							type="button"
							class="app-sidebar__item app-sidebar__item--with-icon"
							onclick={() => onItemClick(item)}
							onmouseenter={() => !open && (hoveredHintId = item.id)}
							onmouseleave={() =>
								!open && hoveredHintId === item.id && (hoveredHintId = null)}
							onfocus={() => !open && (hoveredHintId = item.id)}
							onblur={() =>
								!open && hoveredHintId === item.id && (hoveredHintId = null)}
							disabled={item.id === 'logout' ? isSigningOut : false}
							aria-label={item.label}
						>
							<span class="app-sidebar__icon-hitbox" aria-hidden="true">
								<Icon class="h-5 w-5" strokeWidth={1.9} />
							</span>
							{#if open}
								<span class="app-sidebar__label"
									>{item.id === 'logout' && isSigningOut
										? 'Signing out...'
										: item.label}</span
								>
							{/if}
						</Button>

						{#if !open && hoveredHintId === item.id}
							<div class="app-sidebar__peek-pill" aria-hidden="true">
								{item.id === 'logout' && isSigningOut
									? 'Signing out...'
									: item.label}
							</div>
						{/if}
					</div>
				{/each}
			</div>
		</div>
	</div>
</aside>
