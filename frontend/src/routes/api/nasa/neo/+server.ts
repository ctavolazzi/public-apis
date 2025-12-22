import { json, error } from '@sveltejs/kit';
import type { RequestHandler } from './$types';
import { fetchNasaData } from '$lib/adapters/nasa';
import { env } from '$env/dynamic/private';

function stripOrNone(value: string | null | undefined): string | undefined {
	if (!value) return undefined;
	const stripped = value.trim();
	return stripped || undefined;
}

function defaultNeoRange(): { start_date: string; end_date: string } {
	const end = new Date();
	const start = new Date(end);
	start.setDate(start.getDate() - 2);

	return {
		start_date: start.toISOString().split('T')[0],
		end_date: end.toISOString().split('T')[0]
	};
}

export const POST: RequestHandler = async ({ request }) => {
	try {
		const formData = await request.formData();

		const params = defaultNeoRange();
		const startDate = stripOrNone(formData.get('start_date')?.toString());
		const endDate = stripOrNone(formData.get('end_date')?.toString());

		if (startDate) {
			params.start_date = startDate;
		}
		if (endDate) {
			params.end_date = endDate;
		}

		const apiKey = stripOrNone(formData.get('api_key')?.toString()) || env.NASA_API_KEY || 'DEMO_KEY';

		const result = await fetchNasaData({
			endpoint: 'neo_feed',
			params,
			api_key: apiKey
		});

		return json({
			success: true,
			summary: result.summary,
			data: result.data
		});
	} catch (err: any) {
		console.error('NASA NEO API error:', err);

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
