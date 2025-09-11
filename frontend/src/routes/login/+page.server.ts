import type { Actions } from './$types';
import { redirect, fail, isRedirect } from '@sveltejs/kit';
import { AuthAPI } from '$lib/api/auth';
import { logFormAction, logBusinessEvent, logSecurityEvent } from '$lib/utils/logger';

export const actions = {
	default: async ({ request, cookies, fetch }) => {
		const data = await request.formData();
		const username = data.get('username') as string;
		const password = data.get('password') as string;

		// Log form submission
		logFormAction('login', { username });

		if (!username || !password) {
			logSecurityEvent('login_validation_failed', undefined, {
				username,
				error: 'Missing credentials'
			});
			
			return fail(400, {
				error: 'Username and password are required',
				username
			});
		}

		try {
			const result = await AuthAPI.login({ username, password }, fetch);

			if (result.error) {
				logSecurityEvent('login_failed', undefined, {
					username,
					error: result.error,
					status: result.status
				});
				
				return fail(result.status, {
					error: result.error,
					username
				});
			}

			if (!result.data) {
				logSecurityEvent('login_invalid_response', undefined, {
					username,
					error: 'No data in response'
				});
				
				return fail(500, {
					error: 'Invalid response from server',
					username
				});
			}

			const loginResponse = result.data;
			
			// Log successful login
			logBusinessEvent('user_logged_in_frontend', {
				user_id: loginResponse.user.id,
				username: loginResponse.user.username
			});
			
			// Set HTTP-only cookies for security
			cookies.set('accessToken', loginResponse.tokens.access_token, {
				path: '/',
				maxAge: 60 * 30, // 30 minutes
				httpOnly: true,
				secure: false, // In production: true with HTTPS
				sameSite: 'strict'
			});

			cookies.set('refreshToken', loginResponse.tokens.refresh_token, {
				path: '/',
				maxAge: 60 * 60 * 24 * 7, // 7 days
				httpOnly: true,
				secure: false, // In production: true with HTTPS
				sameSite: 'strict'
			});

			// Save session ID for specific logout
			cookies.set('sessionId', loginResponse.tokens.session_id, {
				path: '/',
				maxAge: 60 * 60 * 24 * 7, // 7 days
				httpOnly: true,
				secure: false, // In production: true with HTTPS
				sameSite: 'strict'
			});

			// Optionally, save user info in client-accessible cookie
			cookies.set('user', JSON.stringify(loginResponse.user), {
				path: '/',
				maxAge: 60 * 60 * 24 * 7, // 7 days
				httpOnly: false, // Client accessible for store
				secure: false, // In production: true with HTTPS
				sameSite: 'strict'
			});

			// Redirect to notes after successful login
			throw redirect(302, '/notes');
		} catch (error) {
			if (error instanceof Response || isRedirect(error)) {
				throw error; // Re-throw redirect
			}
			
			return fail(500, {
				error: error instanceof Error ? error.message : 'Internal server error',
				username
			});
		}
	}
} satisfies Actions;
