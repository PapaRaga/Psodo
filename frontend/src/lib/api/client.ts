export type ApiFetcher = typeof fetch;

export class ApiError extends Error {
	status: number;
	response: Response;

	constructor(message: string, status: number, response: Response) {
		super(message);
		this.name = 'ApiError';
		this.status = status;
		this.response = response;
	}
}

type ApiRequestInit = RequestInit & {
	fetcher?: ApiFetcher;
	errorMessage?: string;
};

async function extractErrorMessage(response: Response, fallback: string): Promise<string> {
	try {
		const data = await response.clone().json();
		if (typeof data?.detail === 'string' && data.detail.trim()) return data.detail;
		if (typeof data?.message === 'string' && data.message.trim()) return data.message;
		if (typeof data?.error === 'string' && data.error.trim()) return data.error;
	} catch {
		// Fall through to text parsing.
	}

	try {
		const text = (await response.clone().text()).trim();
		if (text) return text;
	} catch {
		// Ignore and use fallback below.
	}

	return fallback;
}

export async function request(
	input: RequestInfo | URL,
	{ fetcher = fetch, errorMessage = 'Request failed', ...init }: ApiRequestInit = {}
): Promise<Response> {
	const response = await fetcher(input, {
		credentials: 'include',
		...init
	});

	if (!response.ok) {
		const message = await extractErrorMessage(response, errorMessage);
		throw new ApiError(message, response.status, response);
	}

	return response;
}

export async function requestJson<T>(
	input: RequestInfo | URL,
	options: ApiRequestInit = {}
): Promise<T> {
	const response = await request(input, options);
	return (await response.json()) as T;
}
