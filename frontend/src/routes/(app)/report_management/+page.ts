import type { PageLoad } from './$types';
import { requireUserId } from '$lib/helpers/guards';
import type { ReportListItem } from '$lib/types/reportMan';
import { stripExt } from '$lib/helpers/reportDownload';

// Load each report with format and patient info
export const load: PageLoad = async ({ fetch }) => {
	// Get user lists
	const [reportsRes, patientsRes] = await Promise.all([
		fetch(`/api/users/me/reports`),
		fetch(`/api/users/me/patients`)
	]);

	// Shapes
	type R = { report_id: string; patient_id?: string; filename?: string};
	type P = { patient_id: string; fname: string; lname: string };

	// Responses
	const baseReports: R[] = reportsRes.ok ? await reportsRes.json() : [];
	const patients: P[] = patientsRes.ok ? await patientsRes.json() : [];

	// Index patients by ID for quick lookup
	const patientById = new Map<string, { patient_id: string; fname: string; lname: string }>();
	for (const p of patients)
		patientById.set(String(p.patient_id), {
			patient_id: String(p.patient_id),
			fname: p.fname,
			lname: p.lname
		});

	// Build full report list with linked title and patient info
	const reports: ReportListItem[] = baseReports.map((row) => {
		const report_id = String(row.report_id);
		const pid = row.patient_id ? String(row.patient_id) : undefined;

		const title = row.filename ? stripExt(String(row.filename)) : 'Untitled';
		const patient = pid ? (patientById.get(pid) ?? null) : null;

		return { report_id, title, patient };
	});

	return { reports }; //removed userId
};
