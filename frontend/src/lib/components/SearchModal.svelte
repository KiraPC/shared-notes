<!--
Search Modal Component
Provides full-text search functionality with debounced input
-->

<script lang="ts">
	import { createEventDispatcher } from 'svelte';
	import { enhance } from '$app/forms';
	import type { SearchResult } from '$lib/api/types';

	interface Props {
		isOpen?: boolean;
		form?: any; // Form data from page
	}

	let { isOpen = $bindable(false), form }: Props = $props();

	let searchInput = $state<HTMLInputElement>();
	let searchQuery = $state('');
	let searchResults = $state<SearchResult[]>([]);
	let isSubmitting = $state(false);

	const dispatch = createEventDispatcher<{
		close: void;
		selectNote: { noteId: string };
	}>();

	// Update results when form data changes
	$effect(() => {
		if (form?.success && form?.results) {
			searchResults = form.results;
			searchQuery = form.query || '';
		} else if (form?.error) {
			searchResults = [];
		}
	});

	// Handle note selection
	function selectNote(noteId: string) {
		dispatch('selectNote', { noteId });
		closeModal();
	}

	// Close modal
	function closeModal() {
		isOpen = false;
		searchQuery = '';
		searchResults = [];
		dispatch('close');
	}

	// Handle ESC key
	function handleKeydown(event: KeyboardEvent) {
		if (event.key === 'Escape') {
			closeModal();
		}
	}

	// Focus input when modal opens
	$effect(() => {
		if (isOpen && searchInput) {
			setTimeout(() => searchInput?.focus(), 100);
		}
	});

	// Format highlights
	function formatHighlight(text: string, highlights?: string[]): string {
		if (!highlights || highlights.length === 0) {
			return text.substring(0, 100) + (text.length > 100 ? '...' : '');
		}
		return highlights[0] || text;
	}

	// Truncate content
	function truncateContent(content: string, maxLength: number = 150): string {
		return content.length > maxLength ? content.substring(0, maxLength) + '...' : content;
	}
</script>

<!-- Modal backdrop -->
{#if isOpen}
	<div 
		class="modal-backdrop"
		onclick={closeModal}
		onkeydown={handleKeydown}
		role="button"
		tabindex="0"
	>
		<!-- Modal content -->
		<!-- svelte-ignore a11y_click_events_have_key_events -->
		<div 
			class="modal-content"
			onclick={(e) => e.stopPropagation()}
			role="dialog"
			aria-labelledby="search-title"
			aria-modal="true"
			tabindex="-1"
		>
			<!-- Header -->
			<div class="modal-header">
				<h2 id="search-title" class="modal-title">
					<span class="search-icon">🔍</span>
					Search Notes
				</h2>
				<button 
					class="close-button"
					onclick={closeModal}
					aria-label="Close search"
				>
					✕
				</button>
			</div>

			<!-- Search Form -->
			<form 
				class="search-container"
				method="POST"
				action="?/search"
				use:enhance={({formData, cancel}) => {
					const query = formData.get('query')?.toString() || '';
					if (!query.trim()) {
						cancel();
						return;
					}
					
					isSubmitting = true;
					
					return async ({ result, update }) => {
						isSubmitting = false;
						await update();
					};
				}}
			>
				<input
					bind:this={searchInput}
					bind:value={searchQuery}
					name="query"
					type="text"
					placeholder="Search in your notes..."
					class="search-input"
					autocomplete="off"
					onkeydown={(e) => {
						if (e.key === 'Enter') {
							e.currentTarget.form?.requestSubmit();
						}
					}}
				/>
				{#if isSubmitting}
					<div class="loading-indicator">
						<div class="spinner"></div>
					</div>
				{/if}
			</form>

			<!-- Results -->
			<div class="results-container">
				{#if form?.error}
					<div class="error-message">
						<span class="error-icon">⚠️</span>
						{form.error}
					</div>
				{:else if searchQuery.trim() && searchResults.length === 0 && !isSubmitting}
					<div class="no-results">
						<span class="no-results-icon">📝</span>
						No notes found for "{searchQuery}"
					</div>
				{:else if searchResults.length > 0}
					<div class="results-list">
						{#each searchResults as result}
							<button
								class="result-item"
								onclick={() => selectNote(result.id)}
							>
								<div class="result-header">
									<h3 class="result-title">
										{@html formatHighlight(result.title, result.highlights.title)}
									</h3>
									<span class="result-score">
										{Math.round(result.score * 100) / 100}
									</span>
								</div>
								<p class="result-content">
									{@html formatHighlight(
										truncateContent(result.content), 
										result.highlights.content
									)}
								</p>
								<div class="result-meta">
									<span class="result-date">
										{new Date(result.updated_at).toLocaleDateString()}
									</span>
								</div>
							</button>
						{/each}
					</div>
				{:else if !searchQuery.trim()}
					<div class="search-prompt">
						<span class="prompt-icon">💡</span>
						Type to search your notes and shared content
					</div>
				{/if}
			</div>
		</div>
	</div>
{/if}

<style>
	.modal-backdrop {
		position: fixed;
		top: 0;
		left: 0;
		width: 100%;
		height: 100%;
		background: rgba(0, 0, 0, 0.5);
		display: flex;
		justify-content: center;
		align-items: flex-start;
		padding-top: 10vh;
		z-index: 1000;
	}

	.modal-content {
		background: white;
		border-radius: 12px;
		width: 90%;
		max-width: 600px;
		max-height: 80vh;
		overflow: hidden;
		box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
		display: flex;
		flex-direction: column;
	}

	.modal-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 1.5rem;
		border-bottom: 1px solid #e5e7eb;
	}

	.modal-title {
		margin: 0;
		font-size: 1.25rem;
		font-weight: 600;
		color: #1f2937;
		display: flex;
		align-items: center;
		gap: 0.5rem;
	}

	.search-icon {
		font-size: 1.5rem;
	}

	.close-button {
		background: none;
		border: none;
		font-size: 1.5rem;
		cursor: pointer;
		color: #6b7280;
		padding: 0.25rem;
		border-radius: 4px;
		transition: all 0.2s;
	}

	.close-button:hover {
		background: #f3f4f6;
		color: #374151;
	}

	.search-container {
		padding: 1.5rem;
		border-bottom: 1px solid #e5e7eb;
		position: relative;
		margin: 0; /* Reset form default margin */
	}

	.search-input {
		width: 100%;
		padding: 0.75rem 1rem;
		border: 2px solid #e5e7eb;
		border-radius: 8px;
		font-size: 1rem;
		transition: border-color 0.2s;
	}

	.search-input:focus {
		outline: none;
		border-color: #3b82f6;
		box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
	}

	.loading-indicator {
		position: absolute;
		right: 2rem;
		top: 50%;
		transform: translateY(-50%);
	}

	.spinner {
		width: 20px;
		height: 20px;
		border: 2px solid #e5e7eb;
		border-top: 2px solid #3b82f6;
		border-radius: 50%;
		animation: spin 1s linear infinite;
	}

	@keyframes spin {
		to { transform: rotate(360deg); }
	}

	.results-container {
		flex: 1;
		overflow-y: auto;
		max-height: 400px;
	}

	.results-list {
		padding: 0.5rem;
	}

	.result-item {
		width: 100%;
		text-align: left;
		background: none;
		border: none;
		padding: 1rem;
		border-radius: 8px;
		cursor: pointer;
		transition: background-color 0.2s;
		display: block;
	}

	.result-item:hover {
		background: #f8fafc;
	}

	.result-header {
		display: flex;
		justify-content: space-between;
		align-items: flex-start;
		gap: 1rem;
		margin-bottom: 0.5rem;
	}

	.result-title {
		margin: 0;
		font-size: 1rem;
		font-weight: 600;
		color: #1f2937;
		line-height: 1.4;
		flex: 1;
	}

	.result-score {
		font-size: 0.75rem;
		color: #6b7280;
		background: #f3f4f6;
		padding: 0.25rem 0.5rem;
		border-radius: 4px;
		flex-shrink: 0;
	}

	.result-content {
		margin: 0 0 0.75rem 0;
		color: #4b5563;
		line-height: 1.5;
		font-size: 0.875rem;
	}

	.result-meta {
		display: flex;
		justify-content: space-between;
		align-items: center;
	}

	.result-date {
		font-size: 0.75rem;
		color: #9ca3af;
	}

	.error-message,
	.no-results,
	.search-prompt {
		text-align: center;
		padding: 3rem 2rem;
		color: #6b7280;
	}

	.error-message {
		color: #dc2626;
	}

	.error-icon,
	.no-results-icon,
	.prompt-icon {
		display: block;
		font-size: 2rem;
		margin-bottom: 1rem;
	}

	/* Responsive */
	@media (max-width: 640px) {
		.modal-content {
			width: 95%;
			margin: 5vh auto;
		}
		
		.modal-header,
		.search-container {
			padding: 1rem;
		}
	}

	/* Dark mode support */
	@media (prefers-color-scheme: dark) {
		.modal-content {
			background: #1f2937;
			color: #f9fafb;
		}

		.modal-header {
			border-bottom-color: #374151;
		}

		.search-container {
			border-bottom-color: #374151;
		}

		.search-input {
			background: #374151;
			border-color: #4b5563;
			color: #f9fafb;
		}

		.search-input:focus {
			border-color: #60a5fa;
		}

		.result-item:hover {
			background: #374151;
		}

		.result-title {
			color: #f9fafb;
		}

		.result-content {
			color: #d1d5db;
		}
	}
</style>
