// src/routes/(app)/main/+page.ts

// Data load for main page
import type { PageLoad } from './$types';
import { redirect } from '@sveltejs/kit';
import { getUserData } from '$lib/api/getUserData';

export const load: PageLoad = async ({ fetch, parent }) => {
	const { currentUser } = await parent();
	const userId = currentUser.user_id;

	if (currentUser.role === 'org_admin' || currentUser.role === 'super_admin') {
		throw redirect(302, '/admin');
	}

	const { patients, formats, textinputs } = await getUserData(fetch); // removed userId!

	return {
		userId,
		patients,
		formats,
		inputs: textinputs
	};
};
