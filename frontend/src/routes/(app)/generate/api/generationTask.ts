// src/routes/(app)/generate/api/generationTask.ts
import type { GenerationTaskResponse } from '$lib/types/reportGen';
import { requestJson } from '$lib/api/client';

export async function getGenerationTask(taskId: string): Promise<GenerationTaskResponse> {
	return requestJson<GenerationTaskResponse>(`/api/generation-task/${taskId}`, {
		method: 'GET',
		headers: { 'Content-Type': 'application/json' },
		errorMessage: 'Failed to get generation task status'
	});
}
