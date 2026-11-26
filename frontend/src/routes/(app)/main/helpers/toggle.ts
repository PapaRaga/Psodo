// src/routes/(app)/main/toggle.ts
export function toggle(currentId: string, clickedId: string) {
	return currentId === clickedId ? '' : clickedId;
}

export function toggleMulti(currentIds: string[], clickedId: string) {
	// Remove if already selected
	if (currentIds.includes(clickedId)) {
		return currentIds.filter((id) => id !== clickedId);
	}

	// Add if not already selected, cap at 3
	if (currentIds.length >= 3) {
		// Add error handling
		return currentIds;
	}

	return [...currentIds, clickedId];
}
