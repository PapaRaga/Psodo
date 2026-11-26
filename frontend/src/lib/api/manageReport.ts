// src/lib/api/manageReport.ts
import type { ReportResponse } from '$lib/types/reportMan';
import { requestJson } from './client';

// Fetch report details
export async function getReport(
		reportId: string,
		fetcher: typeof fetch = fetch
): Promise<ReportResponse> {
		return requestJson<ReportResponse>(`/api/reports/${reportId}`, {
			fetcher,
			errorMessage: 'Failed to fetch report'
		});
}

// Rename a report file
export async function renameFile(
		report_id: string,
		file_type: 'markdown' | 'pdf' | 'docx',
		filepath: string,
		newFilename: string
	): Promise<ReportResponse> {
		const url = `/api/reports/${report_id}/file/${file_type}/rename-file` +
			`?new_filename=${encodeURIComponent(newFilename)}` +
			`&filepath=${encodeURIComponent(filepath)}` +
			`&file_type=${file_type}`;
		return requestJson<ReportResponse>(url, {
		    method: 'PUT',
		    errorMessage: 'Failed to rename report file'
		}); // ReportResponse
}
