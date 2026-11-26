// src/hooks.client.ts
import { goto } from '$app/navigation';
import type { HandleClientError, HandleFetch } from '@sveltejs/kit';
import { clearSession } from '$lib/stores/session';
import { adminSession } from '$lib/stores/adminSession';

let redirectingForExpiry = false;

function isAuthFlowPath(pathname: string): boolean {
	const normalizedPath = pathname.endsWith('/') ? pathname.slice(0, -1) : pathname;
	return (
		normalizedPath === '/api/auth/token' ||
		normalizedPath === '/api/auth/authenticate' ||
		normalizedPath === '/api/auth/logout'
	);
}

function shouldHandle401(url: URL): boolean {
	// Skip static/dev assets and non-API requests.
	if (url.pathname.startsWith('/@') || url.pathname.startsWith('/_app')) return false;
	if (!url.pathname.startsWith('/api/')) return false;

	// Skip the login page and explicit auth-flow endpoints.
	if (url.pathname === '/login') return false;
	if (isAuthFlowPath(url.pathname)) return false;

	return true;
}

function redirectToExpiredLogin() {
	if (redirectingForExpiry || window.location.pathname === '/login') return;

	redirectingForExpiry = true;
	clearSession();
	adminSession.set(null);

	void goto('/login?reason=expired', { replaceState: true }).finally(() => {
		redirectingForExpiry = false;
	});
}

export const handleFetch: HandleFetch = async ({ request, fetch }) => {
	const response = await fetch(request);
	const requestUrl = new URL(request.url, window.location.origin);

	if (response.status === 401 && shouldHandle401(requestUrl)) {
		redirectToExpiredLogin();
	}

	return response;
};

export const handleError: HandleClientError = ({ error }) => {
	const status = (error as { status?: number } | undefined)?.status;
	if (status === 401) {
		redirectToExpiredLogin();
		return { message: 'Session expired. Please log in again.' };
	}
	return { message: 'Something went wrong' };
};
