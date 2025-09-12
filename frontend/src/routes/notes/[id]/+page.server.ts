import { error, fail, isRedirect, redirect } from '@sveltejs/kit';
import { NotesAPI, SharesAPI } from '$lib/api/notes';
import type { Note, Share } from '$lib/api/types';

export const load = async ({ params, cookies, fetch }) => {
	const noteId = params.id;

	try {
		const noteResult = await NotesAPI.getNote(noteId, cookies, fetch);

		if (noteResult.error) {
			if (noteResult.status === 401) {
				throw redirect(302, '/login');
			}
			if (noteResult.status === 404) {
				throw error(404, 'Note not found');
			}
			throw error(noteResult.status, noteResult.error);
		}

		if (!noteResult.data) {
			throw error(500, 'Invalid note data');
		}

		const note = noteResult.data as Note;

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

		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const data = await request.formData();
		const title = data.get('title') as string;
		const content = data.get('content') as string;
		const tagNames = data.get('tag_names') as string;

		if (!title?.trim()) {
			return fail(400, {
				error: 'Title is required',
				title,
				content,
				tag_names: tagNames
			});
		}

		const tags = tagNames?.trim() 
			? tagNames.split(',').map(tag => tag.trim()).filter(tag => tag.length > 0)
			: [];

		const result = await NotesAPI.updateNote(
			noteId,
			{
				title: title.trim(),
				content: content?.trim() || '',
				tag_names: tags
			},
			cookies
		);

		if (result.error) {
			if (result.status === 401) {
				throw redirect(302, '/login');
			}
			
			return fail(result.status, {
				error: result.error,
				title,
				content,
				tag_names: tagNames
			});
		}

		return { success: true, message: 'Note updated successfully' };
	},

	delete: async ({ params, cookies }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const result = await NotesAPI.deleteNote(noteId, cookies);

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

		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const data = await request.formData();
		const username = data.get('username') as string;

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

		const noteId = params.id;
		if (!noteId) {
			return fail(400, { error: 'Note ID is required' });
		}

		const data = await request.formData();
		const shareId = data.get('shareId') as string;

		if (!shareId) {
			return fail(400, { error: 'Share ID is required' });
		}

		const result = await SharesAPI.unshareNote(noteId, shareId, cookies);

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
