import pino from 'pino';
import { dev } from '$app/environment';

// Type for log metadata
type LogMetadata = Record<string, string | number | boolean | null | undefined>;

// Configuration for different environments
const pinoConfig = {
	level: dev ? 'debug' : 'info',
	base: {
		'ms-name': 'frontend-sveltekit',
		pid: undefined // Remove PID from logs
	},
	timestamp: pino.stdTimeFunctions.isoTime,
	formatters: {
		level: (label: string) => {
			return { level: label.toUpperCase() };
		}
	}
};

// Create logger instance
export const logger = pino(pinoConfig);

// Utility functions for structured logging
export function logRequest(method: string, path: string, metadata: LogMetadata = {}) {
	logger.info({
		event_type: 'http_request',
		http_method: method,
		path,
		...metadata
	}, 'HTTP request');
}

export function logResponse(
	method: string, 
	path: string, 
	status: number, 
	responseTime?: number, 
	metadata: LogMetadata = {}
) {
	logger.info({
		event_type: 'http_response',
		http_method: method,
		path,
		status_code: status,
		response_time_ms: responseTime,
		...metadata
	}, 'HTTP response');
}

export function logError(error: Error, context: LogMetadata = {}) {
	logger.error({
		event_type: 'error',
		error_message: error.message,
		error_name: error.name,
		error_stack: error.stack,
		...context
	}, 'Application error');
}

export function logFormAction(action: string, formData: LogMetadata = {}) {
	logger.debug({
		event_type: 'form_action',
		action,
		form_data: formData
	}, 'Form action executed');
}

export function logNavigation(from: string, to: string, userId?: string) {
	logger.debug({
		event_type: 'navigation',
		from_path: from,
		to_path: to,
		user_id: userId
	}, 'Page navigation');
}

export function logApiCall(endpoint: string, method: string, responseTime?: number, status?: number) {
	logger.debug({
		event_type: 'api_call',
		api_endpoint: endpoint,
		http_method: method,
		response_time_ms: responseTime,
		status_code: status
	}, 'External API call');
}

export function logBusinessEvent(event: string, metadata: LogMetadata = {}) {
	logger.info({
		event_type: 'business_event',
		business_event: event,
		...metadata
	}, `Business event: ${event}`);
}

export function logSecurityEvent(event: string, userId?: string, metadata: LogMetadata = {}) {
	logger.warn({
		event_type: 'security_event',
		security_event: event,
		user_id: userId,
		...metadata
	}, `Security event: ${event}`);
}

// Export different log levels for convenience
export const log = {
	debug: (message: string, metadata?: LogMetadata) => logger.debug(metadata, message),
	info: (message: string, metadata?: LogMetadata) => logger.info(metadata, message),
	warn: (message: string, metadata?: LogMetadata) => logger.warn(metadata, message),
	error: (message: string, metadata?: LogMetadata) => logger.error(metadata, message)
};
