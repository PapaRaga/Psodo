// src/lib/stores/session.ts
import { writable } from 'svelte/store';
import { clearCurrentUserCache, getCurrentUser, primeCurrentUserCache } from '$lib/api/auth';
import type { User } from '$lib/types/user';

const session = writable<User | null>(null);

async function initSession() {
	try {
		const user = await getCurrentUser();
		setSession(user);
	} catch {
		clearSession(); // probably unauthenticated
	}
}

// On login, set the session with user data
function setSession(user: User) {
	primeCurrentUserCache(user);
	session.set(user);
}

// On logout, clear the session
function clearSession() {
	clearCurrentUserCache();
	session.set(null);
}

export { session, initSession, setSession, clearSession };
