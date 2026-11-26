// src/lib/api/auth.ts
import type { User } from '$lib/types/user';
import { request, requestJson } from './client';

const CURRENT_USER_CACHE_TTL_MS = 15_000;

let cachedCurrentUser: { user: User; expiresAt: number } | null = null;
let inFlightCurrentUser: Promise<User> | null = null;

export async function authenticate(username: string, password: string): Promise<User> {
	const form = new URLSearchParams();
	form.append('username', username);
	form.append('password', password);

	await request('/api/auth/token', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/x-www-form-urlencoded'
		},
		body: form,
		errorMessage: 'Authentication failed.'
	});

	return await getCurrentUser(fetch); // Fetch user info after successful authentication
}

export function primeCurrentUserCache(user: User): void {
	cachedCurrentUser = {
		user,
		expiresAt: Date.now() + CURRENT_USER_CACHE_TTL_MS
	};
}

export function clearCurrentUserCache(): void {
	cachedCurrentUser = null;
	inFlightCurrentUser = null;
}

// Fetch current user info for session
export async function getCurrentUser(
	fetcher: typeof fetch = fetch,
	{ force = false }: { force?: boolean } = {}
): Promise<User> {
	if (!force && cachedCurrentUser && cachedCurrentUser.expiresAt > Date.now()) {
		return cachedCurrentUser.user;
	}

	if (!force && inFlightCurrentUser) {
		return inFlightCurrentUser;
	}

	const requestPromise = requestJson<User>('/api/auth/me/', {
		fetcher,
		errorMessage: 'Failed to fetch user.'
	}).then((user) => {
		primeCurrentUserCache(user);
		return user;
	});

	if (!force) {
		inFlightCurrentUser = requestPromise.finally(() => {
			inFlightCurrentUser = null;
		});
		return inFlightCurrentUser;
	}

	return requestPromise;
}

export async function logout(): Promise<void> {
	clearCurrentUserCache();
	await request('/api/auth/logout', {
		method: 'POST',
		errorMessage: 'Failed to log out.'
	});
}
