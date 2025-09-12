/**
 * Notes API Client with Guard Pattern and Full Typing
 */

import { AuthAPI } from './auth';
import type { 
	ApiResponse, 
	NoteData, 
	Note, 
	ShareData, 
	Share, 
	Tag,
	TagCreate,
	TagUpdate,
	CookieInterface,
	AuthTokens,
	ApiError,
	SearchResponse
} from './types';
import { env } from '$env/dynamic/public';

// Constants
const NOTES_API_URL = env.PUBLIC_NOTES_API_URL || 'http://localhost:8002/api/v1';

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
 * Authenticated fetch with automatic token refresh
 */
export async function authenticatedFetch(
	url: string,
	options: RequestInit = {},
	cookies?: CookieInterface,
	fetch?: typeof globalThis.fetch
): Promise<Response> {
	const fetchFn = fetch || globalThis.fetch;

	const accessToken = cookies?.get('accessToken');

	// Prepare headers
	const headers = {
		'Content-Type': 'application/json',
		'Authorization': `Bearer ${accessToken}`,
		...options.headers,
	};

	// First attempt with current access token
	const response = await fetchFn(url, {
		...options,
		headers,
	});

	// If not unauthorized, return response
	if (response.status !== 401) {
		return response;
	}

	// Check for refresh token
	const refreshToken = cookies?.get('refreshToken');
	if (!refreshToken) {
		throw new Error('No refresh token available');
	}

	// Attempt token refresh
	const refreshResult = await AuthAPI.refreshToken(refreshToken, fetchFn);
	
	// Check if refresh failed
	if (refreshResult.error) {
		// Clear tokens on refresh failure
		cookies?.delete('accessToken', { path: '/' });
		cookies?.delete('refreshToken', { path: '/' });
		throw new Error('Authentication failed');
	}

	// Check if refresh data is available
	if (!refreshResult.data) {
		throw new Error('Invalid refresh response');
	}

	// Update cookies with new tokens
	const tokens = refreshResult.data as AuthTokens;
	
	cookies?.set('accessToken', tokens.access_token, {
		path: '/',
		maxAge: 60 * 30, // 30 minutes
		httpOnly: true,
		secure: false, // Set to true in production
		sameSite: 'strict'
	});
	
	if (tokens.refresh_token) {
		cookies?.set('refreshToken', tokens.refresh_token, {
			path: '/',
			maxAge: 60 * 60 * 24 * 7, // 7 days
			httpOnly: true,
			secure: false, // Set to true in production
			sameSite: 'strict'
		});
	}

	// Retry original request with new token
	const newHeaders = {
		...headers,
		'Authorization': `Bearer ${tokens.access_token}`,
	};

	return fetchFn(url, {
		...options,
		headers: newHeaders,
	});
}

/**
 * Notes API functions
 */
export class NotesAPI {
	static async getMyNotes(
		tagNames?: string[],
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Note[]>> {
		try {
			// Build URL with optional tag filter
			let url = `${NOTES_API_URL}/notes/`;
			if (tagNames && tagNames.length > 0) {
				const params = new URLSearchParams();
				tagNames.forEach(tag => params.append('tag_names', tag));
				url += `?${params.toString()}`;
			}

			const response = await authenticatedFetch(
				url,
				{ method: 'GET' },
				cookies,
				fetch
			);

			return handleApiResponse<Note[]>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async getSharedNotes(
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Note[]>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/shared`,
				{ method: 'GET' },
				cookies,
				fetch
			);
			
			return handleApiResponse<Note[]>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async getNote(
		noteId: string, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Note>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/${noteId}`,
				{ method: 'GET' },
				cookies,
				fetch
			);
			
			return handleApiResponse<Note>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async createNote(
		noteData: NoteData, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Note>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/`,
				{
					method: 'POST',
					body: JSON.stringify(noteData),
				},
				cookies,
				fetch
			);
			
			return handleApiResponse<Note>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async updateNote(
		noteId: string, 
		noteData: NoteData, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Note>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/${noteId}`,
				{
					method: 'PUT',
					body: JSON.stringify(noteData),
				},
				cookies,
				fetch
			);
			
			return handleApiResponse<Note>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async deleteNote(
		noteId: string, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<{ message: string }>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/${noteId}`,
				{ method: 'DELETE' },
				cookies,
				fetch
			);
			
			return handleApiResponse<{ message: string }>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	/**
	 * Search notes using OpenSearch
	 */
	static async searchNotes(
		query: string,
		limit: number = 5,
		cookies?: CookieInterface,
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<SearchResponse>> {
		try {
			const searchParams = new URLSearchParams({
				q: query,
				limit: limit.toString()
			});

			const response = await authenticatedFetch(
				`${NOTES_API_URL}/search/?${searchParams}`,
				{ method: 'GET' },
				cookies,
				fetch
			);
			
			return handleApiResponse<SearchResponse>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}
}

/**
 * Shares API functions with Guard Pattern and Full Typing
 */
export class SharesAPI {
	static async getNoteShares(
		noteId: string, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Share[]>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/${noteId}/shares`,
				{ method: 'GET' },
				cookies,
				fetch
			);
			
			return handleApiResponse<Share[]>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async shareNote(
		noteId: string, 
		shareData: ShareData, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Share>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/${noteId}/shares`,
				{
					method: 'POST',
					body: JSON.stringify(shareData),
				},
				cookies,
				fetch
			);
			
			return handleApiResponse<Share>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	static async unshareNote(
		noteId: string, 
		shareId: string, 
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<{ message: string }>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/notes/${noteId}/shares/${shareId}`,
				{ method: 'DELETE' },
				cookies,
				fetch
			);
			
			return handleApiResponse<{ message: string }>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}
}

/**
 * Tags API Class
 */
export class TagsAPI {
	/**
	 * Get all user tags
	 */
	static async getTags(
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Tag[]>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/tags/`,
				{ method: 'GET' },
				cookies,
				fetch
			);
			
			return handleApiResponse<Tag[]>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	/**
	 * Create a new tag
	 */
	static async createTag(
		tagData: TagCreate,
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Tag>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/tags/`,
				{
					method: 'POST',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify(tagData),
				},
				cookies,
				fetch
			);
			
			return handleApiResponse<Tag>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	/**
	 * Get tag by name
	 */
	static async getTag(
		name: string,
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Tag>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/tags/${encodeURIComponent(name)}`,
				{ method: 'GET' },
				cookies,
				fetch
			);
			
			return handleApiResponse<Tag>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	/**
	 * Update tag
	 */
	static async updateTag(
		name: string,
		tagData: TagUpdate,
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<Tag>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/tags/${encodeURIComponent(name)}`,
				{
					method: 'PUT',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify(tagData),
				},
				cookies,
				fetch
			);
			
			return handleApiResponse<Tag>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}

	/**
	 * Delete tag
	 */
	static async deleteTag(
		name: string,
		cookies?: CookieInterface, 
		fetch?: typeof globalThis.fetch
	): Promise<ApiResponse<{ message: string }>> {
		try {
			const response = await authenticatedFetch(
				`${NOTES_API_URL}/tags/${encodeURIComponent(name)}`,
				{ method: 'DELETE' },
				cookies,
				fetch
			);
			
			return handleApiResponse<{ message: string }>(response);
		} catch (error) {
			return { error: (error as Error).message, status: 500 };
		}
	}
}
