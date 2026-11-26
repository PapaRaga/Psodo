// src/lib/types/patient.ts

export type NewPatient = {
	fname: string;
	lname: string;
	dob: string;
	patient_email_address?: string;
	patient_phone_number?: string;
	diagnosis?: string;
	insurance?: string;
	employer_name?: string;
	employer_phone_number?: string;
	employer_company_name?: string;
	prior_occupation_to_incident?: string;
};

export const EMPTY_PATIENT: NewPatient = {
	fname: '',
	lname: '',
	dob: '',
	patient_email_address: '',
	patient_phone_number: '',
	diagnosis: '',
	insurance: '',
	employer_name: '',
	employer_phone_number: '',
	employer_company_name: '',
	prior_occupation_to_incident: ''
};

export type EditablePatient = {
	patient_id: string;
	fname: string;
	lname: string;
	dob: string;
	patient_email_address?: string;
	patient_phone_number?: string;
};

// Function to create a new empty patient
export function createEmptyPatient(): NewPatient {
	return { ...EMPTY_PATIENT };
}

// Lite format for listing patients
export type PatientLite = { patient_id: string; fname: string; lname: string };
