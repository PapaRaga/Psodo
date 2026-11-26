// src/lib/api/cancelGen.ts
import { requestJson } from '$lib/api/client';

export async function cancelGeneration(taskId: string): Promise<{ status: string }> {
	return requestJson<{ status: string }>(`/api/generate-report/cancel/${taskId}`, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		errorMessage: 'Failed to cancel report'
	});
}
