// src/lib/api/searchUsers.ts
import type { User } from '$lib/types/user';
import { requestJson } from '$lib/api/client';

export async function searchUsers(query: string): Promise<User[]> {
	return requestJson<User[]>(`/api/admins/users/search?q=${encodeURIComponent(query)}`, {
		method: 'GET',
		errorMessage: 'Search failed'
	});
}
