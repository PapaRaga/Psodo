// src/lib/api/createTextInput.ts

import type { TextInputResponse } from '$lib/types/textInput';
import { requestJson } from '$lib/api/client';

// Upload a text input file
export async function uploadTextInput(
	ownerId: string,
	file: File,
	patientId?: string | null,
	fetcher: typeof fetch = fetch
): Promise<TextInputResponse> {
	// Create session if not already provided
	const fd = new FormData();
	fd.append('file', file);
	fd.append('user_id', ownerId);
	fd.append('filename', file.name);
	if (patientId) fd.append('patient_id', patientId);

	return requestJson<TextInputResponse>('/api/inputs/text', {
		fetcher,
		 method: 'POST',
		 body: fd,
		 errorMessage: 'Upload failed. Please try again.'
	});
}
