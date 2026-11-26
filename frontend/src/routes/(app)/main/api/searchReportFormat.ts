// src/lib/api/searchReportFormat.ts

import type { ReportFormat } from '$lib/types/reportFormat';
import { requestJson } from '$lib/api/client';

export async function searchReportFormat(
	query: string
): Promise<ReportFormat[]> {
	return requestJson<ReportFormat[]>(`/api/users/me/report_formats/search?q=${encodeURIComponent(query)}`, {
		method: 'GET',
		errorMessage: 'Search failed'
	});
}
