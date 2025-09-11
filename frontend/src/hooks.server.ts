/**
 * SvelteKit Hooks for Server-Side Logging
 */

import type { Handle } from '@sveltejs/kit';
import { logRequest, logResponse, logError } from '$lib/utils/logger';

export const handle: Handle = async ({ event, resolve }) => {
	const startTime = Date.now();
	const { request, url } = event;
	
	// Extract request info
	const method = request.method;
	const path = url.pathname;
	const userAgent = request.headers.get('user-agent') || 'unknown';
	const clientIp = request.headers.get('x-forwarded-for') || 
					 request.headers.get('x-real-ip') || 
					 'unknown';
	
	
	// Log incoming request
	logRequest(method, path, {
		user_agent: userAgent.substring(0, 100), // Truncate long user agents
		client_ip: clientIp,
	});
	
	try {
		// Process request
		const response = await resolve(event);
		
		// Calculate response time
		const responseTime = Date.now() - startTime;
		
		// Log successful response
		logResponse(method, path, response.status, responseTime, {
			client_ip: clientIp
		});
		
		return response;
		
	} catch (error) {
		// Calculate response time for errors
		const responseTime = Date.now() - startTime;
		
		// Log error
		logError(error as Error, {
			method,
			path,
			response_time_ms: responseTime,
			client_ip: clientIp
		});
		
		// Log error response
		logResponse(method, path, 500, responseTime, {
			error: 'Internal Server Error',
			client_ip: clientIp
		});
		
		// Re-throw error
		throw error;
	}
};
