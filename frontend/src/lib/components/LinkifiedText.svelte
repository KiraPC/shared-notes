<script lang="ts">
	import { linkifyText } from '$lib/utils/text.js';

	interface Props {
		text: string;
		class?: string;
	}

	let { text, class: className = '' }: Props = $props();

	let htmlContent = $derived(linkifyText(text || ''));
</script>

<div class={className}>
	{@html htmlContent}
</div>

<style>
	:global(.link-url) {
		color: #2563eb;
		text-decoration: underline;
		word-break: break-all;
		transition: color 0.2s ease;
	}
	
	:global(.link-url:hover) {
		color: #1d4ed8;
		text-decoration: underline;
	}
	
	:global(.dark .link-url) {
		color: #60a5fa;
	}
	
	:global(.dark .link-url:hover) {
		color: #93c5fd;
	}
	
	:global(.link-url) {
		display: inline-block;
		max-width: 100%;
		overflow: hidden;
		text-overflow: ellipsis;
	}
</style>
