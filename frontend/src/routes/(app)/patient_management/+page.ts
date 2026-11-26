import type { PageLoad } from './$types';
import { redirect } from '@sveltejs/kit';
import type { Patient, TextInput } from '$lib/types/userData';
import { stripExt } from '$lib/helpers/reportDownload';

type ReportRow = {
	report_id: string;
	patient_id?: string;
	filename?: string | null;
	title: string;
};

export const load: PageLoad = async ({ fetch, parent }) => {
	const { currentUser } = await parent();
	const userId = currentUser.user_id;

	if (currentUser.role === 'org_admin' || currentUser.role === 'super_admin') {
		throw redirect(302, '/admin');
	}

	const [patientsRes, inputsRes, reportsRes] = await Promise.all([
		fetch('/api/users/me/patients'),
		fetch('/api/users/me/inputs'),
		fetch('/api/users/me/reports')
	]);

	const patients: Patient[] = patientsRes.ok ? await patientsRes.json() : [];
	const inputs: TextInput[] = inputsRes.ok ? await inputsRes.json() : [];
	const rawReports: Array<{ report_id: string; patient_id?: string; filename?: string | null }> =
		reportsRes.ok ? await reportsRes.json() : [];
	const reports: ReportRow[] = rawReports.map((row) => ({
		report_id: String(row.report_id),
		patient_id: row.patient_id ? String(row.patient_id) : undefined,
		filename: row.filename ?? null,
		title: row.filename ? stripExt(String(row.filename)) : 'Untitled'
	}));

	return {
		userId,
		patients,
		inputs,
		reports
	};
};
