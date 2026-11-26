// src/lib/api/searchReport.ts

import type { ReportResponse } from '$lib/types/reportMan';
import { requestJson } from '$lib/api/client';

export async function searchReport(
	query: string
): Promise<ReportResponse[]> {
	return requestJson<ReportResponse[]>(`/api/users/me/reports/search?q=${encodeURIComponent(query)}`, {
		method: 'GET',
		errorMessage: 'Search failed'
	});
}
