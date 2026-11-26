// src/lib/api/generationStatus.ts
import type { ReportGenStatusResponse } from '$lib/types/reportGen';
import { requestJson } from '$lib/api/client';

export async function getGenerationStatus(userId: string): Promise<ReportGenStatusResponse> {
	return requestJson<ReportGenStatusResponse>(`/api/generation-status/`, {
		errorMessage: 'Failed to get generation status'
	});
}
