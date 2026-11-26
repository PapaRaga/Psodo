// src/lib/api/getPatients.ts
import type { Patient } from '$lib/types/userData';
import { requestJson } from '$lib/api/client';

export async function getPatients(): Promise<Patient[]> {
	return requestJson<Patient[]>(`/api/users/me/patients`, {
		errorMessage: 'Failed to fetch patients'
	});
}
