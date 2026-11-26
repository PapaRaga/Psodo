// src/lib/api/searchPatients.ts

import type { PatientLite } from '$lib/types/patient';
import { requestJson } from '$lib/api/client';

export async function searchPatient(
	query: string
): Promise<PatientLite[]> {
	return requestJson<PatientLite[]>(`/api/users/me/patients/search?q=${encodeURIComponent(query)}`, {
		method: 'GET',
		errorMessage: 'Search failed'
	});
}
