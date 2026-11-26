// src/lib/stores/reportFormatDraft.ts

import { writable } from 'svelte/store';

export type ReportSection = {
	uid: string;
	id: string;
	title: string;
	prompt: string;
};

export type CoverKey = {
	uid: string;
	display: string;
	key: string;
};

export type ReportFormatDraft = {
	title: string;
	description: string;
	cover_page_info: CoverKey[];
	sections: ReportSection[];
};

export const reportFormatDraft = writable<ReportFormatDraft>({
    title: '',
    description: '',
    cover_page_info: [{ uid: '', display: '', key: '' }],
    sections: []
});

export const editingFormatId = writable<string | null>(null);
