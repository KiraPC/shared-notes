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

// Constants
const AUTH_API_URL = env.PUBLIC_AUTH_API_URL || 'http://localhost:8001/api/v1';

/**
 * Helper function to handle API responses with proper typing
 */
export async function handleApiResponse<T>(response: Response): Promise<ApiResponse<T>> {
	const status = response.status;
	
	try {
		const responseData = await response.json();
		
		if (!response.ok) {
			const error = responseData as ApiError;
			return { 
				error: error.detail || error.message || 'Request failed', 
				status 
			};
		}
		
		return { data: responseData as T, status };
	} catch {
		return { 
			error: 'Invalid response format', 
			status 
		};
	}
}

/**
 * Auth API functions with full typing
 */
export class AuthAPI {
	static async login(
		loginData: LoginData, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<LoginResponse>> {
		const fetchFn = fetch || globalThis.fetch;
		
		const response = await fetchFn(`${AUTH_API_URL}/sessions/`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify(loginData),
		});

		return handleApiResponse<LoginResponse>(response);
	}

	static async register(
		userData: RegisterData, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<User>> {
		const fetchFn = fetch || globalThis.fetch;
		
		const response = await fetchFn(`${AUTH_API_URL}/users/`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify(userData),
		});

		return handleApiResponse<User>(response);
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
