// src/lib/types/userData.ts
export type Patient = {
	patient_id: string;
	fname: string;
	lname: string;
	dob?: string;
	patient_email_address?: string;
	patient_phone_number?: string;
};
export type CustomReportFormat = {
	custom_format_id: string;
	title: string;
	createdby_id?: string;
	description?: string;
	cover_page_info?: string;
	sections?: string;
};
export type TextInput = {
	input_id: string;
	filename: string;
	timestamp: string;
	patient_id?: string | null;
	input_type?: string;
};
