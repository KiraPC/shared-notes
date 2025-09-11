<script lang="ts">
	import { goto } from '$app/navigation';
	import { enhance } from '$app/forms';
	
	let { data } = $props();

	function handleGetStarted() {
		if (data.isAuthenticated) {
			goto('/notes');
		} else {
			goto('/login');
		}
	}
</script>

<svelte:head>
	<title>SharedNotes - Collaborate on Notes</title>
	<meta name="description" content="A modern note-taking app with real-time collaboration" />
</svelte:head>

<!-- Navigation -->
<nav class="navbar">
	<div class="max-w-screen-xl flex flex-wrap items-center justify-between mx-auto p-4">
		<a href="/" class="flex items-center space-x-3">
			<span class="self-center text-2xl font-semibold whitespace-nowrap dark:text-white">
				📝 SharedNotes
			</span>
		</a>
		
		<div class="flex md:order-2 space-x-3 md:space-x-0">
			{#if data.isAuthenticated}
				<a href="/notes" class="btn btn-primary">My Notes</a>
				<form method="POST" action="/logout" use:enhance>
					<button type="submit" class="btn btn-secondary ml-2">Logout</button>
				</form>
			{:else}
				<a href="/login" class="btn btn-outline">Login</a>
				<a href="/sign-up" class="btn btn-primary ml-2">Sign Up</a>
			{/if}
		</div>
	</div>
</nav>

<!-- Hero Section -->
<section class="bg-white dark:bg-gray-900 flex-1 flex items-center justify-center min-h-[calc(100vh-80px)]">
	<div class="py-8 px-4 mx-auto max-w-screen-xl text-center">
		<h1 class="mb-4 text-4xl font-extrabold tracking-tight leading-none text-gray-900 md:text-5xl lg:text-6xl dark:text-white">
			Collaborate on Notes
		</h1>
		<p class="mb-8 text-lg font-normal text-gray-500 lg:text-xl sm:px-16 xl:px-48 dark:text-gray-400">
			SharedNotes is a modern note-taking application that lets you create, edit, and share notes with others in real-time.
		</p>
		<div class="flex flex-col space-y-4 sm:flex-row sm:justify-center sm:space-y-0 sm:space-x-4">
			<button onclick={handleGetStarted} class="btn btn-primary text-lg px-6 py-3">
				{data.isAuthenticated ? 'Go to Notes' : 'Get Started'}
				<svg class="ml-2 -mr-1 w-5 h-5" fill="currentColor" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
					<path fill-rule="evenodd" d="M10.293 3.293a1 1 0 011.414 0l6 6a1 1 0 010 1.414l-6 6a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-4.293-4.293a1 1 0 010-1.414z" clip-rule="evenodd"></path>
				</svg>
			</button>
			{#if !data.isAuthenticated}
				<a href="/sign-up" class="btn btn-outline text-lg px-6 py-3">
					<svg class="mr-2 -ml-1 w-5 h-5" fill="currentColor" viewBox="0 0 20 20" xmlns="http://www.w3.org/2000/svg">
						<path d="M2 6a2 2 0 012-2h6a2 2 0 012 2v6a2 2 0 01-2 2H4a2 2 0 01-2-2V6zM14.553 7.106A1 1 0 0014 8v4a1 1 0 00.553.894l2 1A1 1 0 0018 13V7a1 1 0 00-1.447-.894l-2 1z"></path>
					</svg>
					Sign Up Free
				</a>
			{/if}
		</div>
	</div>
</section>
