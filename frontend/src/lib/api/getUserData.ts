// src/lib/api/getUserData.ts
import type { CustomReportFormat, Patient, TextInput } from '$lib/types/userData';
import { requestJson } from './client';

export async function getUserData(
	fetcher: typeof fetch = fetch
): Promise<{
	patients: Patient[];
	formats: CustomReportFormat[];
	textinputs: TextInput[];
}> {
	const [patients, formats, textinputs] = await Promise.all([
		requestJson<Patient[]>(`/api/users/me/patients`, {
			fetcher,
			errorMessage: 'Failed to fetch patients'
		}),
		requestJson<CustomReportFormat[]>(`/api/users/me/custom_report_formats`, {
			fetcher,
			errorMessage: 'Failed to fetch report formats'
		}),
		requestJson<TextInput[]>(`/api/users/me/inputs`, {
			fetcher,
			errorMessage: 'Failed to fetch text inputs'
		})
	]);

	return {
		patients,
		formats,
		textinputs
	};
}
