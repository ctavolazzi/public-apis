import { json, error } from '@sveltejs/kit';
import type { RequestHandler } from './$types';
import { fetchNasaData } from '$lib/adapters/nasa';
import { env } from '$env/dynamic/private';

function stripOrNone(value: string | null | undefined): string | undefined {
	if (!value) return undefined;
	const stripped = value.trim();
	return stripped || undefined;
}

export const POST: RequestHandler = async ({ request }) => {
	try {
		const formData = await request.formData();

		const params: Record<string, any> = {};
		const apodDate = stripOrNone(formData.get('date')?.toString());
		if (apodDate) {
			params.date = apodDate;
		}
		if (formData.get('hd')) {
			params.hd = true;
		}

		const apiKey = stripOrNone(formData.get('api_key')?.toString()) || env.NASA_API_KEY || 'DEMO_KEY';

		const result = await fetchNasaData({
			endpoint: 'apod',
			params: Object.keys(params).length > 0 ? params : undefined,
			api_key: apiKey
		});

		return json({
			success: true,
			summary: result.summary,
			data: result.data
		});
	} catch (err: any) {
		console.error('NASA APOD API error:', err);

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
