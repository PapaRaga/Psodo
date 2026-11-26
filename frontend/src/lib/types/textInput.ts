// src/lib/types/textInput.ts

export type SessionResponse = {
	session_id: string;
	owner_id: string;
};

export type TextInputResponse = {
	input_id: string;
	filename: string;
	content: string;
	filepath: string;
	timestamp: string;
	owner_id: string;
	session_id: string;
};

export type FileType = 'markdown' | 'pdf' | 'docx';