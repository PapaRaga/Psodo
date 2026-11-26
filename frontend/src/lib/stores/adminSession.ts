// src/lib/stores/adminSession.ts
import { writable } from 'svelte/store';

export type AdminSession = {
	admin_id: string;
	organisation_id: string;
	fname: string;
	lname: string;
	username: string;
	email: string;
};

export const adminSession = writable<AdminSession | null>(null);
export const adminSessionLoading = writable(false);

export function setAdminSession(admin: AdminSession) {
	adminSession.set(admin);
	adminSessionLoading.set(false);
}

export function clearAdminSession() {
	adminSession.set(null);
}