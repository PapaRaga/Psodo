// src/lib/types/uploadPatientCSV.ts
import { requestJson } from '$lib/api/client';

export async function uploadPatientsCsv(
	ownerId: string,
	file: File
): Promise<unknown> {
	const formData = new FormData();

	formData.append('owner_id', ownerId);
	formData.append('file', file);

	return requestJson<unknown>('/api/patients/upload-csv', {
		method: 'POST',
		body: formData,
		errorMessage: 'Upload failed'
	});
}
