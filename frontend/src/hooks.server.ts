import type { Handle } from '@sveltejs/kit';
import { logRequest, logResponse, logError } from '$lib/utils/logger';

export const handle: Handle = async ({ event, resolve }) => {
	const startTime = Date.now();
	const { request, url } = event;

	const method = request.method;
	const path = url.pathname;
	const userAgent = request.headers.get('user-agent') || 'unknown';
	const clientIp = request.headers.get('x-forwarded-for') || 
					 request.headers.get('x-real-ip') || 
					 'unknown';
	

	logRequest(method, path, {
		user_agent: userAgent.substring(0, 100),
		client_ip: clientIp,
	});
	
	try {
		const response = await resolve(event);
		
		const responseTime = Date.now() - startTime;
		
		logResponse(method, path, response.status, responseTime, {
			client_ip: clientIp
		});
		
		return response;
		
	} catch (error) {
		const responseTime = Date.now() - startTime;
		
		logError(error as Error, {
			method,
			path,
			response_time_ms: responseTime,
			client_ip: clientIp
		});
		
		logResponse(method, path, 500, responseTime, {
			error: 'Internal Server Error',
			client_ip: clientIp
		});
		
		throw error;
	}
};
