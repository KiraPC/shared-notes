<script lang="ts">
	import { goto } from '$app/navigation';
	import { enhance } from '$app/forms';
	
	let { data, form } = $props();
	
	// Svelte 5 runes for state
	let activeTab = $state('my-notes');
	let showCreateModal = $state(false);
	let newNoteTitle = $state('');
	let newNoteContent = $state('');
	let isCreating = $state(false);

	function switchTab(tab: string) {
		activeTab = tab;
	}

	function openNote(noteId: number) {
		goto(`/notes/${noteId}`);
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

	function closeModal() {
		showCreateModal = false;
		newNoteTitle = '';
		newNoteContent = '';
	}
</script>

<svelte:head>
	<title>Notes - SharedNotes</title>
</svelte:head>

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
	<!-- Header -->
	<div class="mb-8">
		<h1 class="text-3xl font-bold text-gray-900 dark:text-white">My Notes</h1>
		<p class="mt-2 text-gray-600 dark:text-gray-400">
			Manage your notes and collaborate with others
		</p>
	</div>

	<!-- Tabs -->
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

	<!-- Content -->
	{#if activeTab === 'my-notes'}
		<!-- My Notes Table -->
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
				<table class="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
					<thead class="bg-gray-50 dark:bg-gray-700">
						<tr>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Title
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Content Preview
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Last Updated
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Actions
							</th>
						</tr>
					</thead>
					<tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
                        {#each data.myNotes as note}
                        <tr class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer" onclick={() => openNote(note.id)}>
                            <td class="px-6 py-4 whitespace-nowrap">
                                <div class="text-sm font-medium text-gray-900 dark:text-white">
										{note.title}
									</div>
								</td>
								<td class="px-6 py-4">
									<div class="text-sm text-gray-500 dark:text-gray-400 max-w-xs truncate">
										{note.content || 'No content'}
									</div>
								</td>
								<td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
									{formatDate(note.updated_at)}
								</td>
								<td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
									<button 
										onclick={() => openNote(note.id)}
										class="text-blue-600 hover:text-blue-900 dark:text-blue-400 dark:hover:text-blue-300"
									>
										Edit
									</button>
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			{/if}
		</div>
	{:else}
		<!-- Shared Notes Table -->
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
				<table class="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
					<thead class="bg-gray-50 dark:bg-gray-700">
						<tr>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Title
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Content Preview
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Owner
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Last Updated
							</th>
							<th class="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">
								Actions
							</th>
						</tr>
					</thead>
					<tbody class="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
						{#each data.sharedNotes as note}
							<tr class="hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer" onclick={() => openNote(note.id)}>
								<td class="px-6 py-4 whitespace-nowrap">
									<div class="text-sm font-medium text-gray-900 dark:text-white">
										{note.title}
									</div>
								</td>
								<td class="px-6 py-4">
									<div class="text-sm text-gray-500 dark:text-gray-400 max-w-xs truncate">
										{note.content || 'No content'}
									</div>
								</td>
								<td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
									{note.owner?.username || 'Unknown'}
								</td>
								<td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
									{formatDate(note.updated_at)}
								</td>
								<td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
									<button 
										onclick={() => openNote(note.id)}
										class="text-blue-600 hover:text-blue-900 dark:text-blue-400 dark:hover:text-blue-300"
									>
										View
									</button>
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			{/if}
		</div>
	{/if}
</div>

<!-- Floating Action Button -->
<button
	onclick={() => showCreateModal = true}
	class="fixed bottom-6 right-6 bg-blue-600 hover:bg-blue-700 text-white w-14 h-14 rounded-full shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center group"
	aria-label="Create new note"
>
	<svg class="w-6 h-6 group-hover:scale-110 transition-transform duration-200" fill="none" stroke="currentColor" viewBox="0 0 24 24">
		<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
	</svg>
</button>

<!-- Create Note Modal -->
{#if showCreateModal}
	<div class="fixed inset-0 bg-black bg-opacity-50 dark:bg-black dark:bg-opacity-75 overflow-y-auto h-full w-full z-50 flex items-center justify-center">
		<div class="bg-white dark:bg-gray-800 rounded-xl shadow-2xl max-w-lg w-full mx-4 border border-gray-200 dark:border-gray-700">
			<div class="p-8">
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

				<!-- Error Message -->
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
					use:enhance={() => {
						isCreating = true;
						return async ({ update }) => {
							await update();
							showCreateModal = false;
							newNoteTitle = '';
							newNoteContent = '';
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
