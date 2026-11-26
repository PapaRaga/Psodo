// src/lib/api/adminElevations.ts
import { requestJson } from '$lib/api/client';

export async function requestElevation(
	scopes: string[],
	durationMinutes: number
) {
	return requestJson('/api/admins/request-elevation', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({
			scopes,
			duration_minutes: durationMinutes
		}),
		errorMessage: 'Failed to request elevation'
	});
}
