import type { LayoutServerLoad } from './$types';

export const load: LayoutServerLoad = async ({ cookies }) => {
	const accessToken = cookies.get('accessToken');
	const userCookie = cookies.get('user');
	
	return {
		isAuthenticated: !!accessToken,
		user: userCookie ? JSON.parse(userCookie) : null
	};
};
