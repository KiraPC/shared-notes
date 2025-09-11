import { json } from '@sveltejs/kit';

export async function GET() {
	return json({
		status: 'healthy',
		service: 'SharedNotes Frontend',
		timestamp: new Date().toISOString(),
		version: '1.0.0'
	});
}
