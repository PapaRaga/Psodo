// src/lib/utils/dates.ts
export function formatTimestamp(input: string | Date) {
	const d = input instanceof Date ? input : new Date(input);

	return {
		time: d.toLocaleTimeString('en-AU', { hour: '2-digit', minute: '2-digit', hour12: false }),
		date: d.toLocaleDateString('en-AU', { day: '2-digit', month: '2-digit', year: '2-digit' })
	};
}
