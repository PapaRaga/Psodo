// src/lib/api/deletePatient.ts
import { request } from '$lib/api/client';

export async function deletePatient(
	patient_id: string
)
{
	await request(`/api/users/me/patients/${patient_id}`, {
		method: 'DELETE',
		errorMessage: 'Delete failed'
	});
}
