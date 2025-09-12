<script lang="ts">
	import { enhance } from '$app/forms';
	import { goto } from '$app/navigation';
	import LinkifiedText from '$lib/components/LinkifiedText.svelte';

	let { data, form } = $props();

	let isEditing = $state(false);
	let showShareModal = $state(false);
	let showDeleteConfirm = $state(false);
	let title = $state(data.note.title);
	let content = $state(data.note.content);
	let tags = $state((data.note.tags || []).map(tag => tag.name).join(', '));
	let shareUsername = $state('');
	let loading = $state(false);

	let successMessage = $state('');
	let errorMessage = $state('');

	$effect(() => {
		if (form?.success) {
			successMessage = form.message || 'Action completed successfully';
			errorMessage = '';
			if (form.message?.includes('shared')) {
				shareUsername = '';
				showShareModal = false;
			}
		} else if (form?.error) {
			errorMessage = form.error;
			successMessage = '';
		}
	});

	function handleEdit() {
		isEditing = true;
		title = data.note.title;
		content = data.note.content;
		tags = (data.note.tags || []).map(tag => tag.name).join(', ');
	}

	function handleCancelEdit() {
		isEditing = false;
		title = data.note.title;
		content = data.note.content;
		tags = (data.note.tags || []).map(tag => tag.name).join(', ');
	}

	function handleShareNote() {
		showShareModal = true;
		shareUsername = '';
	}

	function handleDeleteNote() {
		showDeleteConfirm = true;
	}

	function formatDate(dateString: string) {
		return new Date(dateString).toLocaleDateString('en-US', {
			year: 'numeric',
			month: 'short',
			day: 'numeric',
			hour: '2-digit',
			minute: '2-digit'
		});
	}
</script>

<svelte:head>
	<title>{data.note.title} - SharedNotes</title>
</svelte:head>

<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
	<div class="bg-white dark:bg-gray-800 shadow-sm border-b border-gray-200 dark:border-gray-700">
		<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
			<div class="flex justify-between items-center py-4">
				<div class="flex items-center space-x-4">
					<!-- svelte-ignore a11y_consider_explicit_label -->
					<button 
						onclick={() => goto('/notes')} 
						class="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
					>
						<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path>
						</svg>
					</button>
					<h1 class="text-xl font-semibold text-gray-900 dark:text-white">
						{data.note.is_shared ? 'Shared Note' : 'My Note'}
					</h1>
				</div>

				{#if !data.note.is_shared}
					<div class="flex space-x-2">
						{#if !isEditing}
							<button onclick={handleEdit} class="btn btn-outline">
								<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
								</svg>
								Edit
							</button>
							<button onclick={handleShareNote} class="btn btn-outline">
								<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.367 2.684 3 3 0 00-5.367-2.684z"></path>
								</svg>
								Share
							</button>
							<button onclick={handleDeleteNote} class="btn btn-outline text-red-600 hover:bg-red-50 border-red-300">
								<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
								</svg>
								Delete
							</button>
						{:else}
							<button onclick={handleCancelEdit} class="btn btn-outline">Cancel</button>
						{/if}
					</div>
				{/if}
			</div>
		</div>
	</div>

	{#if successMessage}
		<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
			<div class="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-md p-4">
				<div class="flex">
					<svg class="flex-shrink-0 h-5 w-5 text-green-400" viewBox="0 0 20 20" fill="currentColor">
						<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
					</svg>
					<div class="ml-3">
						<p class="text-sm text-green-800 dark:text-green-200">{successMessage}</p>
					</div>
				</div>
			</div>
		</div>
	{/if}

	{#if errorMessage}
		<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
			<div class="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-md p-4">
				<div class="flex">
					<svg class="flex-shrink-0 h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
						<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
					</svg>
					<div class="ml-3">
						<p class="text-sm text-red-800 dark:text-red-200">{errorMessage}</p>
					</div>
				</div>
			</div>
		</div>
	{/if}

	<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
		<div class="bg-white dark:bg-gray-800 shadow-sm rounded-lg">
			{#if isEditing}
		
				<form 
					method="POST" 
					action="?/update"
					use:enhance={() => {
						loading = true;
						return async ({ update }) => {
							await update();
							loading = false;
							if (form?.success) {
								isEditing = false;
							}
						};
					}}
					class="p-8 space-y-8"
				>
					<div class="space-y-2">
						<label for="title" class="block text-base font-semibold text-gray-900 dark:text-white">
							Note Title *
						</label>
						<input
							type="text"
							id="title"
							name="title"
							bind:value={title}
							required
							class="input-field text-lg font-medium"
							placeholder="Enter a descriptive title for your note..."
						/>
					</div>

					<div class="space-y-2">
						<label for="content" class="block text-base font-semibold text-gray-900 dark:text-white">
							Note Content
						</label>
						<textarea
							id="content"
							name="content"
							bind:value={content}
							rows="20"
							class="input-field font-mono text-base leading-relaxed resize-y min-h-96"
							placeholder="Start writing your note content here...

You can add:
• Lists and bullet points
• Code snippets
• Long form text
• Technical documentation
• Meeting notes
• And much more..."
						></textarea>
						<p class="text-sm text-gray-500 dark:text-gray-400">
							Tip: Use markdown-style formatting if needed. The text will preserve your formatting.
						</p>
					</div>

					<div class="space-y-2">
						<label for="tags" class="block text-base font-semibold text-gray-900 dark:text-white">
							Tags
						</label>
						<input
							type="text"
							id="tags"
							name="tag_names"
							bind:value={tags}
							class="input-field"
							placeholder="Enter tags separated by commas (e.g., work, project, important)"
						/>
						<p class="text-sm text-gray-500 dark:text-gray-400">
							Separate multiple tags with commas. Tags help organize and filter your notes.
						</p>
					</div>

					<div class="flex items-center justify-between pt-6 border-t border-gray-200 dark:border-gray-600">
						<div class="flex items-center space-x-4 text-sm text-gray-500 dark:text-gray-400">
							<span>Auto-save: Off</span>
							<span>•</span>
							<span>Last saved: {formatDate(data.note.updated_at || data.note.created_at)}</span>
						</div>
						<div class="flex space-x-3">
							<button 
								type="button" 
								onclick={handleCancelEdit} 
								class="btn btn-outline px-6 py-3"
								disabled={loading}
							>
								Cancel
							</button>
							<button 
								type="submit" 
								disabled={loading || !title.trim()} 
								class="btn btn-primary px-8 py-3 shadow-lg"
							>
								{#if loading}
									<svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
										<circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
										<path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
									</svg>
									Saving Changes...
								{:else}
									<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
									</svg>
									Save Changes
								{/if}
							</button>
						</div>
					</div>
				</form>
			{:else}
		
				<div class="p-8">
					<div class="mb-8">
						<h1 class="text-4xl font-bold text-gray-900 dark:text-white mb-4 leading-tight">
							{data.note.title}
						</h1>
						<div class="flex items-center space-x-6 text-sm text-gray-500 dark:text-gray-400 border-l-4 border-blue-500 pl-4 bg-gray-50 dark:bg-gray-700/50 py-3 rounded-r-lg">
							<div class="flex items-center space-x-2">
								<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
								</svg>
								<span>Created: {formatDate(data.note.created_at)}</span>
							</div>
							{#if data.note.updated_at && data.note.updated_at !== data.note.created_at}
								<span class="text-gray-300 dark:text-gray-500">•</span>
								<div class="flex items-center space-x-2">
									<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
									</svg>
									<span>Updated: {formatDate(data.note.updated_at)}</span>
								</div>
							{/if}
							{#if data.note.is_shared}
								<span class="text-gray-300 dark:text-gray-500">•</span>
								<div class="flex items-center space-x-2 text-blue-600 dark:text-blue-400">
									<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.367 2.684 3 3 0 00-5.367-2.684z"></path>
									</svg>
									<span class="font-medium">Shared with you</span>
								</div>
							{/if}
						</div>
					</div>

			
					{#if data.note.tags && data.note.tags.length > 0}
						<div class="mb-6">
							<div class="flex flex-wrap gap-2">
								{#each data.note.tags as tag}
									<span 
										class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium"
										style="background-color: {tag.color}20; color: {tag.color}; border: 1px solid {tag.color}40;"
									>
										<svg class="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
											<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"></path>
										</svg>
										{tag.name}
									</span>
								{/each}
							</div>
						</div>
					{/if}

					<div class="prose prose-lg prose-gray dark:prose-invert max-w-none">
						{#if data.note.content}
							<div class="bg-gray-50 dark:bg-gray-800/50 rounded-xl p-6 border border-gray-200 dark:border-gray-700">
								<LinkifiedText 
									text={data.note.content} 
									class="whitespace-pre-wrap text-gray-800 dark:text-gray-200 leading-relaxed font-mono text-base"
								/>
							</div>
						{:else}
							<div class="text-center py-12">
								<svg class="mx-auto h-12 w-12 text-gray-400 dark:text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
								</svg>
								<h3 class="mt-4 text-lg font-medium text-gray-900 dark:text-white">No content yet</h3>
								<p class="mt-2 text-gray-500 dark:text-gray-400">
									Click the "Edit" button to add content to this note.
								</p>
							</div>
						{/if}
					</div>
				</div>
			{/if}
		</div>


		{#if !data.note.is_shared && data.shares && data.shares.length > 0}
			<div class="mt-8 bg-white dark:bg-gray-800 shadow-sm rounded-lg p-6">
				<h2 class="text-lg font-medium text-gray-900 dark:text-white mb-4">
					Shared with
				</h2>
				<div class="space-y-3">
					{#each data.shares as share}
						<div class="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-700 rounded-lg">
							<div>
								<p class="font-medium text-gray-900 dark:text-white">
									{share.shared_with_username}
								</p>
								<p class="text-sm text-gray-500 dark:text-gray-400">
									Shared on {formatDate(share.shared_at)}
								</p>
							</div>
							<form method="POST" action="?/unshare" use:enhance class="ml-4">
								<input type="hidden" name="shareId" value={share.id} />
						
								<!-- svelte-ignore a11y_consider_explicit_label -->
								<button type="submit" class="text-red-600 hover:text-red-800 dark:text-red-400 dark:hover:text-red-300">
									<svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
										<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
									</svg>
								</button>
							</form>
						</div>
					{/each}
				</div>
			</div>
		{/if}
	</div>
</div>
{#if showShareModal}
	<div class="fixed inset-0 bg-black bg-opacity-50 dark:bg-black dark:bg-opacity-75 flex items-center justify-center p-4 z-50">
		<div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-md w-full border border-gray-200 dark:border-gray-700">
			<div class="p-8">
				<div class="flex items-center mb-6">
					<div class="flex-shrink-0">
						<svg class="w-8 h-8 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8.684 13.342C8.886 12.938 9 12.482 9 12c0-.482-.114-.938-.316-1.342m0 2.684a3 3 0 110-2.684m0 2.684l6.632 3.316m-6.632-6l6.632-3.316m0 0a3 3 0 105.367-2.684 3 3 0 00-5.367 2.684zm0 9.316a3 3 0 105.367 2.684 3 3 0 00-5.367-2.684z"></path>
						</svg>
					</div>
					<div class="ml-4">
						<h3 class="text-xl font-semibold text-gray-900 dark:text-white">
							Share Note
						</h3>
						<p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
							Give someone else access to view this note
						</p>
					</div>
				</div>
				
				<form 
					method="POST" 
					action="?/share"
					use:enhance={() => {
						loading = true;
						return async ({ update }) => {
							await update();
							loading = false;
						};
					}}
				>
					<div class="mb-6">
						<label for="shareUsername" class="block text-sm font-semibold text-gray-900 dark:text-white mb-3">
							Username to share with *
						</label>
						<input
							type="text"
							id="shareUsername"
							name="username"
							bind:value={shareUsername}
							required
							class="input-field"
							placeholder="e.g. john_doe or jane.smith"
						/>
						<p class="text-xs text-gray-500 dark:text-gray-400 mt-2">
							Enter the exact username of the person you want to share with.
						</p>
					</div>
					
					<div class="flex justify-end space-x-3">
						<button 
							type="button" 
							onclick={() => showShareModal = false} 
							class="btn btn-outline px-6 py-3"
							disabled={loading}
						>
							Cancel
						</button>
						<button 
							type="submit" 
							disabled={loading || !shareUsername.trim()} 
							class="btn btn-primary px-6 py-3"
						>
							{#if loading}
								<svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
									<circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
									<path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
								</svg>
								Sharing...
							{:else}
								Share Note
							{/if}
						</button>
					</div>
				</form>
			</div>
		</div>
	</div>
{/if}
{#if showDeleteConfirm}
	<div class="fixed inset-0 bg-black bg-opacity-50 dark:bg-black dark:bg-opacity-75 flex items-center justify-center p-4 z-50">
		<div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-md w-full border border-gray-200 dark:border-gray-700">
			<div class="p-8">
				<div class="flex items-center mb-6">
					<div class="flex-shrink-0">
						<svg class="w-8 h-8 text-red-600 dark:text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16c-.77.833.192 2.5 1.732 2.5z"></path>
						</svg>
					</div>
					<div class="ml-4">
						<h3 class="text-xl font-semibold text-gray-900 dark:text-white">
							Delete Note
						</h3>
						<p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
							This action cannot be undone
						</p>
					</div>
				</div>
				
				<div class="mb-6">
					<p class="text-gray-700 dark:text-gray-300 leading-relaxed">
						Are you sure you want to permanently delete "<strong class="text-gray-900 dark:text-white">{data.note.title}</strong>"?
					</p>
					<p class="text-sm text-gray-500 dark:text-gray-400 mt-2">
						This will also remove all shares and cannot be recovered.
					</p>
				</div>
				
				<div class="flex justify-end space-x-3">
					<button 
						onclick={() => showDeleteConfirm = false} 
						class="btn btn-outline px-6 py-3"
					>
						Cancel
					</button>
					<form method="POST" action="?/delete" use:enhance class="inline">
						<button 
							type="submit" 
							class="btn bg-red-600 hover:bg-red-700 text-white px-6 py-3 shadow-lg"
						>
							<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path>
							</svg>
							Delete Permanently
						</button>
					</form>
				</div>
			</div>
		</div>
	</div>
{/if}
