<script lang="ts">
	import { goto } from '$app/navigation';
	import { enhance } from '$app/forms';
	import SearchModal from '$lib/components/SearchModal.svelte';
	import LinkifiedText from '$lib/components/LinkifiedText.svelte';
	
	let { data, form } = $props();
	
	let activeTab = $state('my-notes');
	let showCreateModal = $state(false);
	let showSearchModal = $state(false);
	let newNoteTitle = $state('');
	let newNoteContent = $state('');
	let shareWithUsername = $state('');
	let isCreating = $state(false);

	let selectedTags = $state<string[]>(data.selectedTags || []);
	let showTagFilter = $state(false);
	
	let newNoteTags = $state<string[]>([]);
	let newTagName = $state('');

	function switchTab(tab: string) {
		activeTab = tab;
	}

	function openNote(noteId: number) {
		goto(`/notes/${noteId}`);
	}

	function openSearch() {
		showSearchModal = true;
	}

	function handleSearchSelect(event: CustomEvent<{ noteId: string }>) {
		const noteId = parseInt(event.detail.noteId);
		if (!isNaN(noteId)) {
			openNote(noteId);
		}
		showSearchModal = false;
	}

	function toggleTag(tagName: string) {
		if (selectedTags.includes(tagName)) {
			selectedTags = selectedTags.filter(t => t !== tagName);
		} else {
			selectedTags = [...selectedTags, tagName];
		}
		applyTagFilter();
	}

	function clearTagFilter() {
		selectedTags = [];
		applyTagFilter();
	}

	function applyTagFilter() {
		const url = new URL(window.location.href);
		url.searchParams.delete('tag_names');
		
		selectedTags.forEach(tag => {
			url.searchParams.append('tag_names', tag);
		});
		
		goto(url.pathname + url.search);
	}

	function addTagToNote(tagName: string) {
		if (tagName.trim() && !newNoteTags.includes(tagName.trim())) {
			newNoteTags = [...newNoteTags, tagName.trim()];
		}
	}

	function removeTagFromNote(tagName: string) {
		newNoteTags = newNoteTags.filter(tag => tag !== tagName);
	}

	function addNewTag() {
		if (newTagName.trim()) {
			addTagToNote(newTagName.trim());
			newTagName = '';
		}
	}	function formatDate(dateString: string) {
		return new Date(dateString).toLocaleDateString('en-US', {
			year: 'numeric',
			month: 'short',
			day: 'numeric',
			hour: '2-digit',
			minute: '2-digit'
		});
	}

	function closeModal() {
		showCreateModal = false;
		newNoteTitle = '';
		newNoteContent = '';
		shareWithUsername = '';
	}
</script>

<svelte:head>
	<title>Notes - SharedNotes</title>
</svelte:head>


{#if form?.warning}
	<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
		<div class="bg-yellow-50 dark:bg-yellow-900/20 border border-yellow-200 dark:border-yellow-800 rounded-md p-4">
			<div class="flex">
				<svg class="flex-shrink-0 h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
					<path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
				</svg>
				<div class="ml-3">
					<p class="text-sm text-yellow-800 dark:text-yellow-200">{form.warning}</p>
				</div>
			</div>
		</div>
	</div>
{/if}

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
	
	<div class="mb-8 flex justify-between items-start">
		<div>
			<h1 class="text-3xl font-bold text-gray-900 dark:text-white">My Notes</h1>
			<p class="mt-2 text-gray-600 dark:text-gray-400">
				Manage your notes and collaborate with others
			</p>
		</div>
		
		
		<div class="relative">
			<button
				onclick={() => showTagFilter = !showTagFilter}
				class="inline-flex items-center px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm bg-white dark:bg-gray-800 text-sm font-medium text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
			>
				<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"></path>
				</svg>
				Filter by Tags
				{#if selectedTags.length > 0}
					<span class="ml-2 inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200">
						{selectedTags.length}
					</span>
				{/if}
			</button>
			
			{#if showTagFilter}
				<div class="absolute right-0 mt-2 w-64 bg-white dark:bg-gray-800 rounded-md shadow-lg border border-gray-200 dark:border-gray-700 z-10">
					<div class="p-4">
						<div class="flex justify-between items-center mb-3">
							<h3 class="text-sm font-medium text-gray-900 dark:text-white">Filter by Tags</h3>
							{#if selectedTags.length > 0}
								<button
									onclick={clearTagFilter}
									class="text-xs text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-200"
								>
									Clear all
								</button>
							{/if}
						</div>
						
						{#if data.tags && data.tags.length > 0}
							<div class="space-y-2 max-h-48 overflow-y-auto">
								{#each data.tags as tag}
									<label class="flex items-center">
										<input
											type="checkbox"
											checked={selectedTags.includes(tag.name)}
											onchange={() => toggleTag(tag.name)}
											class="rounded border-gray-300 dark:border-gray-600 text-blue-600 shadow-sm focus:border-blue-300 focus:ring focus:ring-blue-200 focus:ring-opacity-50 dark:bg-gray-700 dark:checked:bg-blue-600"
										>
										<span class="ml-2 text-sm text-gray-700 dark:text-gray-300 flex items-center">
											<span
												class="inline-block w-3 h-3 rounded-full mr-2"
												style="background-color: {tag.color}"
											></span>
											{tag.name}
										</span>
									</label>
								{/each}
							</div>
						{:else}
							<p class="text-sm text-gray-500 dark:text-gray-400">No tags available</p>
						{/if}
					</div>
				</div>
			{/if}
		</div>
	</div>

	
	<div class="border-b border-gray-200 dark:border-gray-700 mb-6">
		<nav class="-mb-px flex space-x-8">
			<button
				onclick={() => switchTab('my-notes')}
				class="py-2 px-1 border-b-2 font-medium text-sm transition-colors duration-200 {activeTab === 'my-notes' 
					? 'border-blue-500 text-blue-600 dark:text-blue-400' 
					: 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'}"
			>
				My Notes ({data.myNotes.length})
			</button>
			<button
				onclick={() => switchTab('shared-notes')}
				class="py-2 px-1 border-b-2 font-medium text-sm transition-colors duration-200 {activeTab === 'shared-notes' 
					? 'border-blue-500 text-blue-600 dark:text-blue-400' 
					: 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300 dark:text-gray-400 dark:hover:text-gray-300'}"
			>
				Shared with Me ({data.sharedNotes.length})
			</button>
		</nav>
	</div>

	
	{#if activeTab === 'my-notes'}
		
		<div class="bg-white dark:bg-gray-800 shadow-sm rounded-lg overflow-hidden">
			{#if data.myNotes.length === 0}
				<div class="text-center py-12">
					<svg class="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
					</svg>
					<h3 class="mt-2 text-sm font-medium text-gray-900 dark:text-white">No notes</h3>
					<p class="mt-1 text-sm text-gray-500 dark:text-gray-400">Get started by creating your first note.</p>
				</div>
			{:else}
				
				<div class="grid gap-4 p-4">
					{#each data.myNotes as note}
						<button
							class="note-card"
							onclick={() => openNote(note.id)}
						>
							<div class="note-header">
								<h3 class="note-title">
									{note.title}
								</h3>
								<div class="note-meta">
									<span class="note-date">
										{formatDate(note.updated_at || note.created_at)}
									</span>
								</div>
							</div>
							<p class="note-content">
								<LinkifiedText 
									text={note.content || 'No content'} 
									class="whitespace-pre-wrap text-gray-600 dark:text-gray-300 leading-relaxed"
								/>
							</p>
							<div class="note-footer">
								<div class="note-footer-left">
									<span class="note-type">My Note</span>
									{#if note.share_count && note.share_count > 0}
										<span class="shared-indicator" title="Shared with {note.share_count} user{note.share_count > 1 ? 's' : ''}">
											<svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
												<path d="M15 8a3 3 0 10-2.977-2.63l-4.94 2.47a3 3 0 100 4.319l4.94 2.47a3 3 0 10.895-1.789l-4.94-2.47a3.027 3.027 0 000-.74l4.94-2.47C13.456 7.68 14.19 8 15 8z"/>
											</svg>
											{note.share_count}
										</span>
									{/if}
								</div>
								<svg class="note-arrow" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
								</svg>
							</div>
						</button>
					{/each}
				</div>
			{/if}
		</div>
	{:else}
		
		<div class="bg-white dark:bg-gray-800 shadow-sm rounded-lg overflow-hidden">
			{#if data.sharedNotes.length === 0}
				<div class="text-center py-12">
					<svg class="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z" />
					</svg>
					<h3 class="mt-2 text-sm font-medium text-gray-900 dark:text-white">No shared notes</h3>
					<p class="mt-1 text-sm text-gray-500 dark:text-gray-400">Notes shared with you will appear here.</p>
				</div>
			{:else}
				
				<div class="grid gap-4 p-4">
					{#each data.sharedNotes as note}
						<button
							class="note-card"
							onclick={() => openNote(note.id)}
						>
							<div class="note-header">
								<h3 class="note-title">
									{note.title}
								</h3>
								<div class="note-meta">
									<span class="note-owner">
										by {note.owner_username || 'Unknown'}
									</span>
									<span class="note-date">
										{formatDate(note.updated_at || note.created_at)}
									</span>
								</div>
							</div>
							<p class="note-content">
								<LinkifiedText 
									text={note.content || 'No content'} 
									class="whitespace-pre-wrap text-gray-600 dark:text-gray-300 leading-relaxed"
								/>
							</p>
							<div class="note-footer">
								<span class="note-type shared">Shared with me</span>
								<svg class="note-arrow" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
								</svg>
							</div>
						</button>
					{/each}
				</div>
			{/if}
		</div>
	{/if}
</div>


<div class="fixed bottom-6 right-6 flex flex-col gap-4">
	
	<button
		onclick={openSearch}
		class="bg-gray-600 hover:bg-gray-700 text-white w-12 h-12 rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center group"
		aria-label="Search notes"
		title="Search notes"
	>
		<svg class="w-5 h-5 group-hover:scale-110 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
			<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
		</svg>
	</button>

	
	<button
		onclick={() => showCreateModal = true}
		class="bg-blue-600 hover:bg-blue-700 text-white w-14 h-14 rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center group"
		aria-label="Create new note"
		title="Create new note"
	>
		<svg class="w-6 h-6 group-hover:scale-110 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
			<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
		</svg>
	</button>
</div>


{#if showCreateModal}
	<div class="fixed inset-0 bg-black bg-opacity-50 dark:bg-black dark:bg-opacity-75 overflow-y-auto h-full w-full z-50 flex items-center justify-center p-4">
		<div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-lg w-full max-h-[90vh] border border-gray-200 dark:border-gray-700 flex flex-col">
			<div class="p-8 overflow-y-auto flex-1">
				<div class="flex items-center mb-6">
					<div class="flex-shrink-0">
						<svg class="w-8 h-8 text-blue-600 dark:text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
						</svg>
					</div>
					<div class="ml-4 flex-1">
						<h3 class="text-xl font-semibold text-gray-900 dark:text-white">Create New Note</h3>
						<p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
							Start writing your thoughts and ideas
						</p>
					</div>
					<!-- svelte-ignore a11y_consider_explicit_label -->
					<button 
						onclick={closeModal} 
						class="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 transition-colors"
						disabled={isCreating}
					>
						<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
						</svg>
					</button>
				</div>

				
				{#if form?.error}
					<div class="mb-6 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-md p-4">
						<div class="flex">
							<svg class="flex-shrink-0 h-5 w-5 text-red-400" viewBox="0 0 20 20" fill="currentColor">
								<path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd" />
							</svg>
							<div class="ml-3">
								<p class="text-sm text-red-800 dark:text-red-200">{form.error}</p>
							</div>
						</div>
					</div>
				{/if}
				
				<form 
					method="POST"
					action="?/create"
					use:enhance={() => {
						isCreating = true;
						return async ({ update }) => {
							await update();
							showCreateModal = false;
							newNoteTitle = '';
							newNoteContent = '';
							shareWithUsername = '';
							newNoteTags = [];
							newTagName = '';
							isCreating = false;
						};
					}}
					class="space-y-6"
				>
					<div class="space-y-2">
						<label for="title" class="block text-sm font-semibold text-gray-900 dark:text-white">
							Note Title *
						</label>
						<input
							type="text"
							id="title"
							name="title"
							bind:value={newNoteTitle}
							placeholder="Enter a descriptive title..."
							class="input-field"
							required
						/>
					</div>
					
					<div class="space-y-2">
						<label for="content" class="block text-sm font-semibold text-gray-900 dark:text-white">
							Content (Optional)
						</label>
						<textarea
							id="content"
							name="content"
							bind:value={newNoteContent}
							placeholder="Start writing your note content here..."
							rows="6"
							class="input-field resize-y"
						></textarea>
						<p class="text-xs text-gray-500 dark:text-gray-400">
							You can always add or edit content later
						</p>
					</div>
					
					
					<div class="space-y-2">
						<label for="shareWith" class="block text-sm font-semibold text-gray-900 dark:text-white">
							Share with User (Optional)
						</label>
						<input
							type="text"
							id="shareWith"
							name="shareWith"
							bind:value={shareWithUsername}
							placeholder="Enter username to share with..."
							class="input-field"
						/>
						<p class="text-xs text-gray-500 dark:text-gray-400">
							The note will be shared immediately after creation
						</p>
					</div>

					
					<div class="space-y-2">
						
						<!-- svelte-ignore a11y_label_has_associated_control -->
						<label class="block text-sm font-semibold text-gray-900 dark:text-white">
							Tags (Optional)
						</label>
						
						
						{#if newNoteTags.length > 0}
							<div class="flex flex-wrap gap-2 mb-2">
								{#each newNoteTags as tag}
									<span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200">
										{tag}
										<button
											type="button"
											onclick={() => removeTagFromNote(tag)}
											class="ml-1 text-blue-600 dark:text-blue-400 hover:text-blue-800 dark:hover:text-blue-200"
										>
											×
										</button>
									</span>
								{/each}
							</div>
						{/if}

						
						{#if data.tags && data.tags.length > 0}
							<div class="mb-2">
								<p class="text-xs text-gray-500 dark:text-gray-400 mb-1">Select from existing tags:</p>
								<div class="flex flex-wrap gap-1">
									{#each data.tags as tag}
										{#if !newNoteTags.includes(tag.name)}
											<button
												type="button"
												onclick={() => addTagToNote(tag.name)}
												class="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-700 dark:bg-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600"
											>
												<span
													class="inline-block w-2 h-2 rounded-full mr-1"
													style="background-color: {tag.color}"
												></span>
												{tag.name}
											</button>
										{/if}
									{/each}
								</div>
							</div>
						{/if}

						
						<div class="flex gap-2">
							<input
								type="text"
								bind:value={newTagName}
								placeholder="Add new tag..."
								class="flex-1 input-field text-sm"
								onkeydown={(e) => {
									if (e.key === 'Enter') {
										e.preventDefault();
										addNewTag();
									}
								}}
							/>
							<button
								type="button"
								onclick={addNewTag}
								class="px-3 py-1.5 bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-md hover:bg-gray-300 dark:hover:bg-gray-600 text-sm"
							>
								Add
							</button>
						</div>

						
						{#each newNoteTags as tag}
							<input type="hidden" name="tag_names" value={tag} />
						{/each}
					</div>
					
					<div class="flex justify-end space-x-3 pt-6 border-t border-gray-200 dark:border-gray-600">
						<button
							type="button"
							onclick={closeModal}
							class="btn btn-outline px-6 py-3"
							disabled={isCreating}
						>
							Cancel
						</button>
						<button
							type="submit"
							disabled={isCreating || !newNoteTitle.trim()}
							class="btn btn-primary px-8 py-3 shadow-lg"
						>
							{#if isCreating}
								<svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
									<circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
									<path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
								</svg>
								Creating Note...
							{:else}
								<svg class="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
									<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"></path>
								</svg>
								Create Note
							{/if}
						</button>
					</div>
				</form>
			</div>
		</div>
	</div>
{/if}


<SearchModal 
	bind:isOpen={showSearchModal}
	{form}
	on:selectNote={handleSearchSelect}
	on:close={() => showSearchModal = false}
/>

<style>
	.note-card {
		width: 100%;
		text-align: left;
		background: white;
		border: 1px solid #e5e7eb;
		border-radius: 12px;
		padding: 1.5rem;
		cursor: pointer;
		transition: all 0.2s ease;
		display: block;
		box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
	}

	.note-card:hover {
		transform: translateY(-2px);
		box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
		border-color: #d1d5db;
	}

	.note-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 1rem;
		margin-bottom: 0.75rem;
	}

	.note-title {
		margin: 0;
		font-size: 1.125rem;
		font-weight: 600;
		color: #1f2937;
		line-height: 1.4;
		flex: 1;
		display: flex;
		align-items: center;
		justify-content: space-between;
	}

	.note-meta {
		display: flex;
		flex-direction: column;
		align-items: flex-end;
		gap: 0.25rem;
		flex-shrink: 0;
	}

	.note-owner {
		font-size: 0.75rem;
		color: #8b5cf6;
		background: #f3f4f6;
		padding: 0.25rem 0.5rem;
		border-radius: 4px;
		font-weight: 500;
	}

	.note-date {
		font-size: 0.75rem;
		color: #9ca3af;
	}

	.note-content {
		margin: 0 0 1rem 0;
		color: #4b5563;
		line-height: 1.5;
		font-size: 0.875rem;
		display: -webkit-box;
		-webkit-line-clamp: 3;
		line-clamp: 3;
		-webkit-box-orient: vertical;
		overflow: hidden;
	}

	.note-footer {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding-top: 0.75rem;
		border-top: 1px solid #f3f4f6;
	}

	.note-type {
		font-size: 0.75rem;
		padding: 0.25rem 0.75rem;
		border-radius: 999px;
		font-weight: 500;
		background: #dbeafe;
		color: #1d4ed8;
	}

	.note-type.shared {
		background: #ecfdf5;
		color: #059669;
	}

	.note-footer-left {
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}

	.shared-indicator {
		display: inline-flex;
		align-items: center;
		gap: 0.25rem;
		background: #3b82f6;
		color: white;
		font-size: 0.75rem;
		font-weight: 500;
		padding: 0.25rem 0.5rem;
		border-radius: 9999px;
		flex-shrink: 0;
	}

	.note-arrow {
		width: 1.25rem;
		height: 1.25rem;
		color: #9ca3af;
		transition: all 0.2s ease;
	}

	.note-card:hover .note-arrow {
		color: #6b7280;
		transform: translateX(4px);
	}

	/* Responsive grid */
	.grid {
		display: grid;
		grid-template-columns: 1fr;
		gap: 1rem;
	}

	@media (min-width: 640px) {
		.grid {
			grid-template-columns: repeat(2, 1fr);
		}
	}

	@media (min-width: 1024px) {
		.grid {
			grid-template-columns: repeat(3, 1fr);
		}
	}

	@media (min-width: 1280px) {
		.grid {
			grid-template-columns: repeat(4, 1fr);
		}
	}

	/* Dark mode */
	@media (prefers-color-scheme: dark) {
		.note-card {
			background: #1f2937;
			border-color: #374151;
			color: #f9fafb;
		}

		.note-card:hover {
			border-color: #4b5563;
			box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
		}

		.note-title {
			color: #f9fafb;
		}

		.shared-indicator {
			background: #2563eb;
		}

		.note-content {
			color: #d1d5db;
		}

		.note-footer {
			border-top-color: #374151;
		}

		.note-owner {
			background: #374151;
			color: #a78bfa;
		}
	}
</style>
