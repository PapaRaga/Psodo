// src/lib/api/searchInputFile.ts

import type { TextInput } from '$lib/types/userData';
import { requestJson } from '$lib/api/client';

export async function searchInputFile(
	query: string
): Promise<TextInput[]> {
	return requestJson<TextInput[]>(`/api/users/me/inputs/search?q=${encodeURIComponent(query)}`, {
		method: 'GET',
		errorMessage: 'Search failed'
	});
}
