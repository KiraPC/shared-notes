import { redirect } from '@sveltejs/kit';
import type { LayoutServerLoad } from './$types';

export const load: LayoutServerLoad = async ({ cookies }) => {
	const accessToken = cookies.get('accessToken');
	const refreshToken = cookies.get('refreshToken');

	// If there are no tokens, redirect to login
	if (!accessToken && !refreshToken) {
		throw redirect(302, '/login');
	}

	// TODO: Here we could verify token validity with backend
	// For now assume if it exists it's valid

	return {
		user: cookies.get('user') ? JSON.parse(cookies.get('user') || '{}') : null
	};
};
