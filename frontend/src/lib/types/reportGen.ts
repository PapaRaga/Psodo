// src/lib/types/reportGen.ts

// Payload sent to backend to start report generation
export type ReportGenInputs = {
	user_id: string;
	patient_id: string;
	custom_report_format_id: string;
	textinput_ids: string[];
};

// Dependencies the report generation helper needs injected
export type ReportGenDeps = {
	generateReport: (args: ReportGenInputs) => Promise<ReportGenResponse>;
	getGenerationStatus: (userId: string) => Promise<ReportGenStatusResponse>;
	getGenerationTask: (taskId: string) => Promise<GenerationTaskResponse>;
	cancelGeneration: (taskId: string) => Promise<{ status: string }>;
};

// Response from POST /api/generate-report (202 Accepted)
export type ReportGenResponse = {
	task_id: string;
};

// Response from GET /api/generation-status
export type ReportGenStatusResponse = {
	progress_numerator: number;
	progress_denominator: number;
};

// Response from GET /api/generation-task/{task_id}
export type GenerationTaskResponse = {
	generation_task_complete: boolean;
	report_id: string | null;
	error: string | null;
};

// Helper state machine phases
export type ReportPhase = 'idle' | 'fake' | 'real' | 'done' | 'error';
