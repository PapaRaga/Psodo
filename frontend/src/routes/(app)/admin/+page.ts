// src/routes/(app)/admin/+page.ts
import type { PageLoad } from './$types';
import { redirect } from '@sveltejs/kit';

export const load: PageLoad = async ({ parent }) => {
	const { currentUser } = await parent();

	if (currentUser.role !== 'org_admin' && currentUser.role !== 'super_admin') {
		throw redirect(302, '/main');
	}

	return {};
};
