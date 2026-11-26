// src/lib/stores/reportFormatValidation.ts

import type { ReportFormatDraft } from '$lib/stores/customReportFormatDraft';

export function validateTitleStep(payload: ReportFormatDraft): string | null {
    if (!payload.title?.trim()) {
        return 'Report title is required.';
    }

    if (!payload.description?.trim()) {
        return 'Report description is required.';
    }

    return null;
}

export function validateCoverPageStep(payload: ReportFormatDraft): string | null {

    if (!payload.cover_page_info || payload.cover_page_info.length === 0) {
        return 'At least one cover page field is required.';
    }

    const hasEmptyField = payload.cover_page_info.some(
        (f) => !f.display?.trim()
    );

    if (hasEmptyField) {
        return 'Cover page fields must be filled in.';
    }

    return null;
}

export function validateSectionsStep(payload: ReportFormatDraft): string | null {
    if (!payload.sections || payload.sections.length === 0) {
        return 'At least one section is required.';
    }

    const invalidSection = payload.sections.find(
        (s) => !s.title?.trim() || !s.prompt?.trim()
    );

    if (invalidSection) {
        return 'All sections must have a title and a prompt.';
    }

    return null;
}
