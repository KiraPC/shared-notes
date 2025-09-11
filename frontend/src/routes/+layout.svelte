<script lang="ts">
	import '../app.css';
	
	let { children } = $props();
</script>

<svelte:head>
	<title>SharedNotes</title>
	<meta name="description" content="A modern note-taking app with real-time collaboration" />
</svelte:head>

<div class="min-h-screen bg-gray-50 dark:bg-gray-900 flex flex-col">
	{@render children?.()}
</div>
