// src/lib/stores/selections.ts
import { writable } from 'svelte/store';

// Define the structure of the selection store
export interface Selection {
	patient: { id: string; name: string } | null;
	reportType: { id: string; title: string } | null;
	textInputs: { id: string; filename: string }[];
}

// Initial state of the selection store is empty
const setNull: Selection = {
	patient: null,
	reportType: null,
	textInputs: []
};

function createSelectionStore() {
	const { subscribe, set, update } = writable<Selection>(setNull);

	return {
		subscribe,
		set,
		update,
		reset: () => set(setNull)
	};
}

export const selections = createSelectionStore();
