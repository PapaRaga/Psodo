// src/lib/api/download.ts
import type { FileType } from '$lib/types/textInput';
import { request } from './client';

// Request server to transform markdown report to desired format
export async function transformReportTo(reportId: string, fileType: 'pdf' | 'docx'): Promise<void> {
	await request(`/api/reports/transform-markdown/${reportId}/file/${fileType}`, {
		method: 'POST',
		errorMessage: 'Failed to transform report'
	});
}

// Build the GET URL that streams a report file
export function reportFileUrl(reportId: string, fileType: FileType) {
	return `/api/reports/${reportId}/file/${fileType}`;
}
