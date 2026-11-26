// src/lib/helpers/reportDownload.ts
import type { ReportResponse } from '$lib/types/reportMan';
import type { FileType } from '$lib/types/textInput';

// Fetch URL and download as specified filename
export async function download(url: string, filename: string) {
	const res = await fetch(url, { credentials: 'include' });
	if (!res.ok) throw new Error(await res.text());
	const blob = await res.blob();
	const objectUrl = URL.createObjectURL(blob);
	const a = document.createElement('a');
	a.href = objectUrl;
	a.download = filename; // Force the name
	document.body.appendChild(a);
	a.click();
	a.remove();
	URL.revokeObjectURL(objectUrl);
}

// Match filepath for the chosen type
export function filepathForType(r: ReportResponse, type: FileType): string | null {
	return type === 'markdown' ? r.markdown_filepath ?? null
		: type === 'pdf'      ? r.pdf_filepath ?? null
		:                       r.docx_filepath ?? null;
}

// Ensure filename has correct extension
export function ensureExt(name: string, type: 'markdown' | 'pdf' | 'docx') {
	const ext = type === 'markdown' ? '.md' : `.${type}`;
	return name.toLowerCase().endsWith(ext) ? name : `${name}${ext}`;
}

// Remove file extension from filename
export function stripExt(n: string) { return n.replace(/\.[^.]+$/, ''); }
