import { redirect, type RequestEvent } from '@sveltejs/kit';
import { AuthAPI } from '$lib/api/auth';

export const load = async () => {
	throw redirect(302, '/');
};

export const actions = {
	default: async ({ cookies, fetch }: RequestEvent) => {
		try {
			// Call logout API to invalidate tokens on server
			await AuthAPI.logout(cookies, fetch);
		} catch (error) {
			// If API fails, continue with local cookie cleanup
			console.error('Logout API failed:', error);
		}
		
		// Remove cookies (single source of truth for auth)
		cookies.delete('accessToken', { path: '/' });
		cookies.delete('refreshToken', { path: '/' });
		cookies.delete('user', { path: '/' });
		
		// Redirect to home page
		throw redirect(302, '/');
	}
};
