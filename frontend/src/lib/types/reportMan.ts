// src/lib/types/reportManagement.ts
export type ReportResponse = {
	report_id: string;
	user_id: string;
	reportformat_id?: string; // Deprecated?
	custom_reportformat_id?: string;
	patient_id: string;
	filename?: string | null;
	markdown_filepath?: string | null;
	pdf_filepath?: string | null;
	docx_filepath?: string | null;
  };
  
export type ReportListItem = {
	report_id: string;
	title?: string;
	patient?: { patient_id: string; fname: string; lname: string } | null;
};

// Displays reports info
export function getReportDisplay(item: ReportListItem) {
	const title = item.title ?? 'Untitled';
	const patientLabel = item.patient
		? `${item.patient.fname} ${item.patient.lname}`.trim()
		: 'Unassigned patient';
	return { title, patientLabel };
}
