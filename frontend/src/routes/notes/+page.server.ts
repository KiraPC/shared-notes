import { fail, isRedirect, redirect } from '@sveltejs/kit';
import { NotesAPI, SharesAPI, TagsAPI } from '$lib/api/notes';
import type { Note, Tag } from '$lib/api/types';

export const load = async ({ cookies, fetch, url }) => {
	try {
		const tagNames = url.searchParams.getAll('tag_names');
		
		// Fetch user's own notes
		const myNotesResult = await NotesAPI.getMyNotes(
			tagNames.length > 0 ? tagNames : undefined, 
			cookies, 
			fetch
		);

		const sharedNotesResult = await NotesAPI.getSharedNotes(cookies, fetch);
		
		const tagsResult = await TagsAPI.getTags(cookies, fetch);

		if (myNotesResult.status === 401 || sharedNotesResult.status === 401 || tagsResult.status === 401) {
			throw redirect(302, '/login');
		}

		return {
			myNotes: (myNotesResult.data as Note[]) || [],
			sharedNotes: (sharedNotesResult.data as Note[]) || [],
			tags: (tagsResult.data as Tag[]) || [],
			selectedTags: tagNames,
			myNotesError: myNotesResult.error,
			sharedNotesError: sharedNotesResult.error,
			tagsError: tagsResult.error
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
	create: async ({ request, cookies, fetch }) => {
		const refreshToken = cookies.get('refreshToken');
		if (!refreshToken) {
			throw redirect(302, '/login');
		}

		const data = await request.formData();
		const title = data.get('title') as string;
		const content = data.get('content') as string;
		const shareWith = data.get('shareWith') as string;
		const tagNames = data.getAll('tag_names') as string[];

		if (!title?.trim()) {
			return fail(400, {
				error: 'Title is required',
				title,
				content,
				shareWith,
				tagNames
			});
		}

		const result = await NotesAPI.createNote(
			{
				title: title.trim(),
				content: content?.trim() || '',
				tag_names: tagNames.filter(tag => tag.trim().length > 0)
			},
			cookies,
			fetch
		);

		if (result.error) {
			if (result.status === 401) {
				throw redirect(302, '/login');
			}
			
			return fail(result.status, {
				error: result.error,
				title,
				content,
				shareWith,
				tagNames
			});
		}

		const newNote = result.data as Note;
		if (!newNote?.id) {
			return fail(500, {
				error: 'Invalid response from server',
				title,
				content,
				shareWith,
				tagNames
			});
		}

		// If shareWith is provided, share the note
		if (shareWith?.trim()) {
			const shareResult = await SharesAPI.shareNote(
				newNote.id.toString(),
				{
					shared_with_username: shareWith.trim()
				},
				cookies,
				fetch
			);

			// If sharing fails, we still created the note successfully
			// but we should notify the user
			if (shareResult.error) {
				return {
					success: true,
					note: newNote,
					warning: `Note created but sharing failed: ${shareResult.error}`
				};
			}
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
