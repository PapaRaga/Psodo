// src/routes/(app)/+layout.ts

// Global auth check on page load
import type { LayoutLoad } from './$types';
import { requireAuth } from '$lib/helpers/guards';

export const ssr = false; // Force client side

export const load: LayoutLoad = async ({ fetch }) => {
	// Will redirect to /login if cookie is invalid/expired
	const currentUser = await requireAuth(fetch);
	return { currentUser };
};
