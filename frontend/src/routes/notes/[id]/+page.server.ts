import { error, fail, isRedirect, redirect } from '@sveltejs/kit';
import { NotesAPI, SharesAPI } from '$lib/api/notes';
import type { Note, Share } from '$lib/api/types';

export const load = async ({ params, cookies, fetch }) => {
	const noteId = params.id;

	try {
		// Fetch the specific note
		const noteResult = await NotesAPI.getNote(noteId, cookies, fetch);

		// Handle note fetch errors
		if (noteResult.error) {
			if (noteResult.status === 401) {
				throw redirect(302, '/login');
			}
			if (noteResult.status === 404) {
				throw error(404, 'Note not found');
			}
			throw error(noteResult.status, noteResult.error);
		}

		// Check note data
		if (!noteResult.data) {
			throw error(500, 'Invalid note data');
		}

		const note = noteResult.data as Note;

		// Fetch shares for this note if user is the owner
		let shares: Share[] = [];
		if (!note.is_shared) {
			const sharesResult = await SharesAPI.getNoteShares(noteId, cookies, fetch);
			if (sharesResult.data) {
				shares = sharesResult.data as Share[];
			}
		}

		return {
			note,
			shares
		};
	} catch (err) {
		if (err instanceof Response || isRedirect(err)) {
			throw err;
		}
		
		console.error('Error in load function:', err);
		throw error(500, 'Internal server error');
	}
};

export const actions = {
	update: async ({ params, request, cookies }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		// Check note ID
		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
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

		const result = await NotesAPI.updateNote(
			noteId,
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

		return { success: true, message: 'Note updated successfully' };
	},

	delete: async ({ params, cookies }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		// Check note ID
		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const result = await NotesAPI.deleteNote(noteId, cookies);

		// Handle API errors
		if (result.error) {
			if (result.status === 401) {
				throw redirect(302, '/login');
			}
			
			return fail(result.status, {
				error: result.error
			});
		}

		throw redirect(302, '/notes');
	},

	share: async ({ params, request, cookies }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		// Check note ID
		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const data = await request.formData();
		const username = data.get('username') as string;

		// Validate username
		if (!username?.trim()) {
			return fail(400, {
				error: 'Username is required',
				username
			});
		}

		const result = await SharesAPI.shareNote(
			noteId,
			{ shared_with_username: username.trim() },
			cookies
		);

		// Handle API errors
		if (result.error) {
			if (result.status === 401) {
				throw redirect(302, '/login');
			}
			
			return fail(result.status, {
				error: result.error,
				username
			});
		}

		return { success: true, message: `Note shared successfully with ${username}` };
	},

	unshare: async ({ params, request, cookies }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		// Check note ID
		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const data = await request.formData();
		const shareId = data.get('shareId') as string;

		// Validate share ID
		if (!shareId) {
			return fail(400, { error: 'Share ID is required' });
		}

		const result = await SharesAPI.unshareNote(noteId, shareId, cookies);

		// Handle API errors
		if (result.error) {
			if (result.status === 401) {
				throw redirect(302, '/login');
			}
			
			return fail(result.status, {
				error: result.error
			});
		}

		return { success: true, message: 'Note unshared successfully' };
	}
};
