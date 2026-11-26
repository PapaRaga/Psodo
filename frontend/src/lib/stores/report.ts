// src/lib/stores/report.ts
import { writable } from 'svelte/store';
import type { ReportPhase } from '$lib/types/reportGen';

export const reportId = writable<string | null>(null);
export const reportPhase = writable<ReportPhase>('idle');
export const reportProgress = writable(0);
