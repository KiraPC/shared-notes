/**
 * Authentication API Client
 */

import type { 
	ApiResponse, 
	LoginData, 
	RegisterData, 
	AuthTokens, 
	User,
	RefreshRequest,
	ApiError,
	LoginResponse,
	CookieInterface
} from './types';
import { env } from '$env/dynamic/public';
import { logApiCall, logError, logSecurityEvent } from '$lib/utils/logger';

// Constants
const AUTH_API_URL = env.PUBLIC_AUTH_API_URL || 'http://localhost:8001/api/v1';

/**
 * Helper function to handle API responses with proper typing
 */
export async function handleApiResponse<T>(
	response: Response, 
	endpoint?: string, 
	method?: string,
	startTime?: number
): Promise<ApiResponse<T>> {
	const status = response.status;
	const responseTime = startTime ? Date.now() - startTime : undefined;
	
	// Log API response timing
	if (endpoint && method) {
		logApiCall(endpoint, method, responseTime, status);
	}
	
	try {
		const responseData = await response.json();
		
		if (!response.ok) {
			const error = responseData as ApiError;
			const errorMessage = error.detail || error.message || 'Request failed';
			
			// Log API errors
			if (endpoint) {
				logError(new Error(`API Error: ${errorMessage}`), {
					endpoint,
					method,
					status,
					response_time_ms: responseTime
				});
			}
			
			return { 
				error: errorMessage, 
				status 
			};
		}
		
		return { data: responseData as T, status };
	} catch (parseError) {
		const errorMessage = 'Invalid response format';
		
		// Log parsing errors
		if (endpoint) {
			logError(parseError as Error, {
				endpoint,
				method,
				status,
				response_time_ms: responseTime,
				error_type: 'parse_error'
			});
		}
		
		return { 
			error: errorMessage, 
			status 
		};
	}
}

/**
 * Auth API functions
 */
export class AuthAPI {
	static async login(
		loginData: LoginData, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<LoginResponse>> {
		const fetchFn = fetch || globalThis.fetch;
		const startTime = Date.now();
		const endpoint = `${AUTH_API_URL}/sessions/`;
		
		try {
			const response = await fetchFn(endpoint, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(loginData),
			});

			const result = await handleApiResponse<LoginResponse>(response, endpoint, 'POST', startTime);
			
			// Log security events
			if (result.error) {
				logSecurityEvent('login_failed', undefined, {
					username: loginData.username,
					error: result.error
				});
			} else {
				logSecurityEvent('login_successful', String(result.data?.user.id), {
					username: loginData.username
				});
			}
			
			return result;
		} catch (error) {
			logError(error as Error, {
				endpoint,
				method: 'POST',
				username: loginData.username
			});
			throw error;
		}
	}

	static async register(
		userData: RegisterData, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<User>> {
		const fetchFn = fetch || globalThis.fetch;
		const startTime = Date.now();
		const endpoint = `${AUTH_API_URL}/users/`;
		
		try {
			const response = await fetchFn(endpoint, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify(userData),
			});

			const result = await handleApiResponse<User>(response, endpoint, 'POST', startTime);
			
			// Log security events
			if (result.error) {
				logSecurityEvent('registration_failed', undefined, {
					username: userData.username,
					email: userData.email,
					error: result.error
				});
			} else {
				logSecurityEvent('registration_successful', String(result.data?.id), {
					username: userData.username,
					email: userData.email
				});
			}
			
			return result;
		} catch (error) {
			logError(error as Error, {
				endpoint,
				method: 'POST',
				username: userData.username,
				email: userData.email
			});
			throw error;
		}
	}

	static async refreshToken(
		refreshToken: string, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<AuthTokens>> {
		const fetchFn = fetch || globalThis.fetch;
		
		const refreshData: RefreshRequest = { refresh_token: refreshToken };
		
		const response = await fetchFn(`${AUTH_API_URL}/tokens/`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify(refreshData),
		});

		return handleApiResponse<AuthTokens>(response);
	}

	static async logout(
		cookiesOrToken: CookieInterface | string, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<{ message: string }>> {
		const fetchFn = fetch || globalThis.fetch;
		
		// If it's a cookies object, extract the token
		let accessToken: string;
		if (typeof cookiesOrToken === 'string') {
			accessToken = cookiesOrToken;
		} else {
			// cookiesOrToken is a Cookies object
			accessToken = cookiesOrToken.get('accessToken') || '';
		}
		
		const response = await fetchFn(`${AUTH_API_URL}/sessions/`, {
			method: 'DELETE',
			headers: { 
				'Authorization': `Bearer ${accessToken}`,
				'Content-Type': 'application/json' 
			},
		});

		return handleApiResponse<{ message: string }>(response);
	}

	static async logoutSession(
		sessionId: string,
		cookiesOrToken: CookieInterface | string, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<{ message: string }>> {
		const fetchFn = fetch || globalThis.fetch;
		
		// If it's a cookies object, extract the token
		let accessToken: string;
		if (typeof cookiesOrToken === 'string') {
			accessToken = cookiesOrToken;
		} else {
			// cookiesOrToken is a Cookies object
			accessToken = cookiesOrToken.get('accessToken') || '';
		}
		
		const response = await fetchFn(`${AUTH_API_URL}/sessions/${sessionId}`, {
			method: 'DELETE',
			headers: { 
				'Authorization': `Bearer ${accessToken}`,
				'Content-Type': 'application/json' 
			},
		});

		return handleApiResponse<{ message: string }>(response);
	}

	static async getCurrentUser(
		accessToken: string, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<User>> {
		const fetchFn = fetch || globalThis.fetch;
		
		const response = await fetchFn(`${AUTH_API_URL}/users/me`, {
			method: 'GET',
			headers: { 
				'Authorization': `Bearer ${accessToken}`,
				'Content-Type': 'application/json' 
			},
		});

		return handleApiResponse<User>(response);
	}
}
