import type { Actions } from './$types';
import { fail, isRedirect, redirect } from '@sveltejs/kit';
import { AuthAPI } from '$lib/api/auth';

export const actions = {
	default: async ({ request, fetch }) => {
		const data = await request.formData();
		const username = data.get('username') as string;
		const email = data.get('email') as string;
		const password = data.get('password') as string;
		const confirmPassword = data.get('confirmPassword') as string;
		const fullName = data.get('fullName') as string;

		// Server-side validation
		if (!username || !email || !password) {
			return fail(400, {
				error: 'Username, email and password are required',
				username,
				email,
				fullName
			});
		}

		if (password !== confirmPassword) {
			return fail(400, {
				error: 'Passwords do not match',
				username,
				email,
				fullName
			});
		}

		if (password.length < 6) {
			return fail(400, {
				error: 'Password must be at least 6 characters long',
				username,
				email,
				fullName
			});
		}

		// Basic email validation
		const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
		if (!emailRegex.test(email)) {
			return fail(400, {
				error: 'Please enter a valid email address',
				username,
				email,
				fullName
			});
		}

		try {
			// Usa AuthAPI invece di fetch diretto
			const result = await AuthAPI.register({
				username,
				email,
				password,
				full_name: fullName || undefined
			}, fetch);

			if (result.error) {
				return fail(result.status, {
					error: result.error,
					username,
					email,
					fullName
				});
			}

			// Registration successful, redirect to login
			throw redirect(302, '/login?message=Registration successful! Please log in.');

		} catch (error) {
			// If it's a redirect, re-throw it
			if (error instanceof Response || isRedirect(error)) {
				throw error;
			}
			
			console.error('Registration error:', error);
			return fail(500, {
				error: 'Server error during registration. Please try again.',
				username,
				email,
				fullName
			});
		}
	}
} satisfies Actions;
