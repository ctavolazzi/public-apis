import { json, error } from '@sveltejs/kit';
import type { RequestHandler } from './$types';
import { fetchArxivFeed } from '$lib/adapters/arxiv';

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

export const POST: RequestHandler = async ({ request }) => {
	try {
		const formData = await request.formData();

		const search_query = stripOrNone(formData.get('search_query')?.toString()) || 'all:electron';
		const start = safeInt(formData.get('start')?.toString(), 0, { min: 0 });
		const max_results = safeInt(formData.get('max_results')?.toString(), 10, { min: 1, max: 100 });
		const sort_by = stripOrNone(formData.get('sort_by')?.toString()) || 'submittedDate';
		const sort_order = stripOrNone(formData.get('sort_order')?.toString()) || 'descending';

		const result = await fetchArxivFeed({
			search_query,
			start,
			max_results,
			sort_by,
			sort_order
		});

		return json({
			success: true,
			summary: result.summary,
			data: result.data
		});
	} catch (err: any) {
		console.error('arXiv API error:', err);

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
