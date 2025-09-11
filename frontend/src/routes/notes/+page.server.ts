import { fail, isRedirect, redirect } from '@sveltejs/kit';
import { NotesAPI } from '$lib/api/notes';
import type { Note } from '$lib/api/types';

export const load = async ({ cookies, fetch }) => {
	try {
		// Fetch user's own notes
		const myNotesResult = await NotesAPI.getMyNotes(cookies, fetch);
		
		// Fetch shared notes
		const sharedNotesResult = await NotesAPI.getSharedNotes(cookies, fetch);

		// Handle authentication errors
		if (myNotesResult.status === 401 || sharedNotesResult.status === 401) {
			throw redirect(302, '/login');
		}

		return {
			myNotes: (myNotesResult.data as Note[]) || [],
			sharedNotes: (sharedNotesResult.data as Note[]) || [],
			myNotesError: myNotesResult.error,
			sharedNotesError: sharedNotesResult.error
		};
	} catch (err) {
		if (err instanceof Response || isRedirect(err)) {
			throw err;
		}
		
		console.error('Error fetching notes:', err);
		return {
			myNotes: [],
			sharedNotes: [],
			myNotesError: 'Failed to load notes',
			sharedNotesError: 'Failed to load shared notes'
		};
	}
};

export const actions = {
	create: async ({ request, cookies }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		const data = await request.formData();
		const title = data.get('title') as string;
		const content = data.get('content') as string;

		// Validate title
		if (!title?.trim()) {
			return fail(400, {
				error: 'Title is required',
				title,
				content
			});
		}

		const result = await NotesAPI.createNote(
			{
				title: title.trim(),
				content: content?.trim() || ''
			},
			cookies
		);

		// Handle API errors
		if (result.error) {
			if (result.status === 401) {
				throw redirect(302, '/login');
			}
			
			return fail(result.status, {
				error: result.error,
				title,
				content
			});
		}

		// Check result data
		const newNote = result.data as Note;
		if (!newNote?.id) {
			return fail(500, {
				error: 'Invalid response from server',
				title,
				content
			});
		}

		throw redirect(302, `/notes/${newNote.id}`);
	},

	search: async ({ request, cookies, fetch }) => {
		const data = await request.formData();
		const query = data.get('query') as string;

		if (!query || query.trim().length === 0) {
			return fail(400, {
				error: 'Search query is required',
				query: ''
			});
		}

		try {
			const result = await NotesAPI.searchNotes(query.trim(), 5, cookies, fetch);

			if (result.error) {
				if (result.status === 401) {
					throw redirect(302, '/login');
				}
				
				return fail(result.status, {
					error: result.error,
					query
				});
			}

			return {
				success: true,
				query,
				results: result.data?.results || [],
				total: result.data?.total || 0
			};

		} catch (err) {
			console.error('Search error:', err);
			return fail(500, {
				error: 'Search service temporarily unavailable',
				query
			});
		}
	}
};
