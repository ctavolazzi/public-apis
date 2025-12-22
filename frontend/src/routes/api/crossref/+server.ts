import { json, error } from '@sveltejs/kit';
import type { RequestHandler } from './$types';
import { fetchCrossrefWorks } from '$lib/adapters/crossref';

function stripOrNone(value: string | null | undefined): string | undefined {
	if (!value) return undefined;
	const stripped = value.trim();
	return stripped || undefined;
}

function safeInt(
	value: string | null | undefined,
	defaultValue: number,
	options?: { min?: number; max?: number }
): number {
	let parsed = defaultValue;
	try {
		if (value !== null && value !== undefined) {
			parsed = parseInt(value, 10);
		}
	} catch {
		parsed = defaultValue;
	}

	if (options?.min !== undefined) {
		parsed = Math.max(parsed, options.min);
	}
	if (options?.max !== undefined) {
		parsed = Math.min(parsed, options.max);
	}
	return parsed;
}

function parseCsvPairs(raw: string | null | undefined): Record<string, string> | undefined {
	const pairs: Record<string, string> = {};
	if (!raw) return undefined;

	for (const token of raw.split(',')) {
		if (!token.includes(':')) continue;
		const [key, value] = token.split(':', 2);
		const trimmedKey = key.trim();
		const trimmedValue = value.trim();
		if (trimmedKey && trimmedValue) {
			pairs[trimmedKey] = trimmedValue;
		}
	}

	return Object.keys(pairs).length > 0 ? pairs : undefined;
}

function parseCsvList(raw: string | null | undefined): string[] | undefined {
	if (!raw) return undefined;
	const values = raw
		.split(',')
		.map((v) => v.trim())
		.filter(Boolean);
	return values.length > 0 ? values : undefined;
}

export const POST: RequestHandler = async ({ request }) => {
	try {
		const formData = await request.formData();

		const query = stripOrNone(formData.get('query')?.toString());
		const rows = safeInt(formData.get('rows')?.toString(), 5, { min: 1, max: 100 });
		const filters = parseCsvPairs(formData.get('filters')?.toString());
		const select = parseCsvList(formData.get('select')?.toString());
		const mailto = stripOrNone(formData.get('mailto')?.toString());

		const result = await fetchCrossrefWorks({
			query,
			filters,
			rows,
			select,
			mailto
		});

		return json({
			success: true,
			summary: result.summary,
			data: result.data
		});
	} catch (err: any) {
		console.error('Crossref API error:', err);

		if (err.name === 'AbortError') {
			throw error(504, 'Request timeout');
		}

		const message = err.message || 'Unknown error';
		if (message.includes('API error')) {
			const statusMatch = message.match(/(\d{3})/);
			const status = statusMatch ? parseInt(statusMatch[1], 10) : 502;
			throw error(status, `Upstream API error: ${message}`);
		}

		throw error(500, `Internal error: ${message}`);
	}
};
