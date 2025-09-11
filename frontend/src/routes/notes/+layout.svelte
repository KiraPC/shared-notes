<script lang="ts">
	import { enhance } from '$app/forms';
	import { goto } from '$app/navigation';
	import type { LayoutData } from './$types';
	
	let { children, data }: { children: any; data: LayoutData } = $props();
</script>

<svelte:head>
	<title>My Notes - SharedNotes</title>
</svelte:head>

<nav class="bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-700">
	<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
		<div class="flex justify-between h-16">
			<div class="flex items-center">
				<a href="/notes" class="flex items-center space-x-3">
					<span class="text-xl font-semibold text-gray-900 dark:text-white">
						📝 SharedNotes
					</span>
				</a>
			</div>
			
			<div class="flex items-center space-x-4">
				{#if data.user}
					<span class="text-sm text-gray-700 dark:text-gray-300">
						Welcome, {data.user.username || data.user.full_name || 'User'}
					</span>
				{/if}
				<a href="/" class="text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200">
					Home
				</a>
				<form method="POST" action="/logout" use:enhance>
					<button type="submit" class="btn btn-outline text-sm">
						Logout
					</button>
				</form>
			</div>
		</div>
	</div>
</nav>

<main class="flex-1 bg-gray-50 dark:bg-gray-900">
	{@render children?.()}
</main>
