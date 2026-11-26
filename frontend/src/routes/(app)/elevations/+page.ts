import { redirect } from '@sveltejs/kit';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ parent }) => {
	const { currentUser } = await parent();

	if (currentUser.role === 'org_admin' || currentUser.role === 'super_admin') {
		throw redirect(302, '/admin');
	}

	if (currentUser.role !== 'org_owner') {
		throw redirect(302, '/main');
	}

	return {};
};
