// src/lib/guards.ts

// Guards to protect routes and ensure required data is available

import { get } from 'svelte/store';
import { redirect } from '@sveltejs/kit';
import { reportId } from '$lib/stores/report';
import { session } from '$lib/stores/session';
import { adminSession } from '$lib/stores/adminSession';
import { getCurrentUser } from '$lib/api/auth';
import type { User } from '$lib/types/user';

function isAuthError(error: unknown): boolean {
	const status = (error as { status?: number } | undefined)?.status;
	return status === 401 || status === 403;
}

// Auth guard redirects to login on token expiration
export async function requireAuth(fetch: typeof window.fetch): Promise<User> {
	try {
		const user = await getCurrentUser(fetch);

		// Fetch admin session details only for roles that can access admin scopes.
		if (user.role === 'org_admin' || user.role === 'org_owner' || user.role === 'super_admin') {
			const adminRes = await fetch('/api/admins/me', {
				credentials: 'include'
			});

			if (adminRes.ok) {
				const admin = await adminRes.json();
				adminSession.set(admin);
			} else {
				adminSession.set(null);
			}
		} else {
			adminSession.set(null);
		}

		return user;
	} catch (error) {
		if (isAuthError(error)) throw redirect(302, '/login?reason=expired');
		throw error;
	}
}

//Ensure valid user id
export async function requireUserId(fetch: typeof window.fetch): Promise<string> {
	const user = get(session);
	if (user?.user_id) return user.user_id;

	try {
		const me = await getCurrentUser(fetch);
		return me.user_id;
	} catch (error) {
		if (isAuthError(error)) throw redirect(302, '/login?reason=expired');
		throw error;
	}
}

export const requireReport = () => !!get(reportId);
