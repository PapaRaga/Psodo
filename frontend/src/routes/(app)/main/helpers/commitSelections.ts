// src/lib/helpers/commitSelections.ts

// Validates and commits selections into the store

import { selections } from '$lib/stores/selections';
import type { Patient, CustomReportFormat, TextInput } from '$lib/types/userData';

export function commitSelections({
	patients,
	formats,
	inputs,
	selectedPatientId,
	selectedFormatId,
	selectedInputIds
}: {
	patients: Patient[];
	formats: CustomReportFormat[];
	inputs: TextInput[];
	selectedPatientId: string;
	selectedFormatId: string;
	selectedInputIds: string[];
}) {
	// Selection validation error messages
	if (!selectedPatientId && !selectedFormatId && selectedInputIds.length === 0)
		return { ok: false as const, message: 'Please make your selections.' };
	if (!selectedPatientId) return { ok: false as const, message: 'Please select a patient.' };
	if (!selectedFormatId) return { ok: false as const, message: 'Please select a report type.' };
	if (selectedInputIds.length === 0 || selectedInputIds.length > 3)
		return { ok: false as const, message: 'Please select at least 1 file. (max. 3)' };

	const p = patients.find((x) => String(x.patient_id) === String(selectedPatientId));
	const f = formats.find((x) => String(x.custom_format_id) === String(selectedFormatId));
	const i = inputs.filter((x) => selectedInputIds.includes(String(x.input_id)));

	if (!p || !f)
		return { ok: false as const, message: 'Something went wrong: invalid selection.' };
	if (i.length !== selectedInputIds.length)
		return { ok: false as const, message: 'One or more selected files are invalid.' };

	selections.set({
		patient: { id: p.patient_id, name: `${p.fname} ${p.lname}` },
		reportType: { id: f.custom_format_id, title: f.title },
		textInputs: i.map((i) => ({ id: i.input_id, filename: i.filename }))
	});

	return { ok: true as const };
}
