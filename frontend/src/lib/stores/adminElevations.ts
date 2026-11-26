// src/lib/stores/adminElevations.ts
import { writable, get } from 'svelte/store';

export type ElevationScope =
	| 'PASSWORD_RESET'
	| 'USER_DEACTIVATION'
	| 'USER_ACTIVATION'
	| 'USER_MANAGEMENT'
	| 'ORG_MANAGEMENT';

export type ElevationStatus =
	| 'none'
	| 'pending'
	| 'active';

export type ElevationInfo = {
	status: ElevationStatus;
	id?: string;
};

export type ElevationState = Record<ElevationScope, ElevationInfo>;

const STORAGE_KEY = 'admin_elevations_state_v1';
const POLL_INTERVAL_MS = 5000;

const ALL_SCOPES: ElevationScope[] = [
	'PASSWORD_RESET',
	'USER_DEACTIVATION',
	'USER_ACTIVATION',
	'USER_MANAGEMENT',
	'ORG_MANAGEMENT'
];

const DEFAULT_STATE: ElevationState = {
	PASSWORD_RESET: { status: 'none' },
	USER_DEACTIVATION: { status: 'none' },
	USER_ACTIVATION: { status: 'none' },
	USER_MANAGEMENT: { status: 'none' },
	ORG_MANAGEMENT: { status: 'none' }
};

function isElevationScope(value: unknown): value is ElevationScope {
	return typeof value === 'string' && ALL_SCOPES.includes(value as ElevationScope);
}

function isElevationStatus(value: unknown): value is ElevationStatus {
	return value === 'none' || value === 'pending' || value === 'active';
}

function loadPersistedState(): ElevationState {
	if (typeof window === 'undefined') return { ...DEFAULT_STATE };

	try {
		const raw = window.localStorage.getItem(STORAGE_KEY);
		if (!raw) return { ...DEFAULT_STATE };
		const parsed = JSON.parse(raw) as Record<string, unknown>;

		const state: ElevationState = { ...DEFAULT_STATE };
		for (const scope of ALL_SCOPES) {
			const item = parsed?.[scope] as { status?: unknown; id?: unknown } | undefined;
			if (item && isElevationStatus(item.status)) {
				state[scope] = {
					status: item.status,
					id: typeof item.id === 'string' ? item.id : undefined
				};
			}
		}
		return state;
	} catch {
		return { ...DEFAULT_STATE };
	}
}

function persistState(state: ElevationState): void {
	if (typeof window === 'undefined') return;
	try {
		window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
	} catch {
		// ignore storage failures
	}
}

function withCacheBust(url: string): string {
	const separator = url.includes('?') ? '&' : '?';
	return `${url}${separator}_ts=${Date.now()}`;
}

export const adminElevations = writable<ElevationState>(loadPersistedState());

if (typeof window !== 'undefined') {
	adminElevations.subscribe((state) => {
		persistState(state);
	});
}

let pollInterval: ReturnType<typeof setInterval> | null = null;
let refCount = 0;

export async function fetchElevations(): Promise<void> {
	try {
		const activeRes = await fetch(withCacheBust('/api/admins/active-elevation-requests/'), {
			credentials: 'include'
		});
		if (!activeRes.ok) throw new Error('Failed to fetch active elevations');
		const active: { scopes: ElevationScope[]; elevation_id: string }[] = await activeRes.json();

		const currentState = get(adminElevations);

		const updatedState: ElevationState = {
			PASSWORD_RESET: { status: 'none' },
			USER_DEACTIVATION: { status: 'none' },
			USER_ACTIVATION: { status: 'none' },
			USER_MANAGEMENT: { status: 'none' },
			ORG_MANAGEMENT: { status: 'none' }
		};

		// Preserve locally-set pending states (set by request() when admin submits an elevation request)
		for (const s of ALL_SCOPES) {
			if (currentState[s]?.status === 'pending') {
				updatedState[s] = { ...currentState[s] };
			}
		}

		// Active elevations override pending (elevation was approved)
		active.forEach((e) => {

			e.scopes.forEach((s) => {

				if (!isElevationScope(s)) return;

				updatedState[s] = {
					status: 'active',
					id: e.elevation_id
				};
			});
		});

		adminElevations.set(updatedState);
	} catch {
		// Keep previous state if request fails
	}
}

export function startPolling(): void {
	refCount++;
	void fetchElevations();
	if (pollInterval === null) {
		pollInterval = setInterval(() => {
			if (typeof document !== 'undefined' && document.visibilityState !== 'visible') return;
			void fetchElevations();
		}, POLL_INTERVAL_MS);
	}
}

export function stopPolling(): void {
	refCount = Math.max(0, refCount - 1);
	if (refCount === 0 && pollInterval !== null) {
		clearInterval(pollInterval);
		pollInterval = null;
	}
}
