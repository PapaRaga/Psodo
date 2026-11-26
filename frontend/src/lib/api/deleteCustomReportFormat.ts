// src/lib/api/deleteCustomReportFormat.ts
import { request } from './client';

export async function deleteCustomReportFormat(
	patient_id: string
)
{
	await request(`/api/patients/${patient_id}`, {
		method: 'DELETE',
		errorMessage: 'Delete failed'
	});
}
