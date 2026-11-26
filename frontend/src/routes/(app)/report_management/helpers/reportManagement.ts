// src/lib/helpers/reportManagement.ts
import { marked } from 'marked';

// Get html preview of markdown
export async function fetchMarkdownPreview(reportId: string): Promise<string> {
	try {
		const res = await fetch(`/api/reports/${reportId}/file/markdown`, { credentials: 'include' });
		if (!res.ok) throw new Error('No markdown available');
		const md = await res.text();
		return String(marked.parse(md));
	} catch {
		return '<p class="opacity-70 text-center">No preview available.</p>';
	}
}