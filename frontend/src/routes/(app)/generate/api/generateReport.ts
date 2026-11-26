// src/lib/api/generateReport.ts
import type { ReportGenInputs, ReportGenResponse } from '$lib/types/reportGen';
import { requestJson } from '$lib/api/client';

export async function generateReport(payload: ReportGenInputs): Promise<ReportGenResponse> {
	return requestJson<ReportGenResponse>('/api/generate-report/', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(payload),
		errorMessage: 'Failed to generate report'
	});
}
