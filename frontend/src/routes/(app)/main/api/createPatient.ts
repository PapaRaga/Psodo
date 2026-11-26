// src/lib/api/createPatient.ts

import type { NewPatient, PatientLite } from '$lib/types/patient';
import { requestJson } from '$lib/api/client';

export async function createPatient(
	ownerId: string,
	form: NewPatient,
	fetcher: typeof fetch = fetch
): Promise<PatientLite> {
	// Make sure required fields are present & correct types
	if (!form.fname || !form.lname || !form.dob) {
		throw new Error('Missing required patient fields');
	}

	// Build payload, strip empty optional fields
	const cleanedForm = Object.fromEntries(
		Object.entries(form).filter((entry) => {
			const value = entry[1];
			return value !== '' && value !== undefined && value !== null;
		})
	) as Partial<NewPatient>;

	const payload: Partial<NewPatient> & { owner_id: string } = {
		...cleanedForm,
		owner_id: ownerId
	};

	return requestJson<PatientLite>('/api/patients/', {
		fetcher,
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload),
		errorMessage: 'Failed to create patient'
	});
}
