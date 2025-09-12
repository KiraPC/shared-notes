/**
 * Regular expression to match URLs - more comprehensive
 */
const URL_REGEX = /(https?:\/\/(?:www\.)?[-a-zA-Z0-9@:%._+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_+.~#?&=]*))/gi;

/**
 * Convert plain text URLs to clickable HTML links
 * @param text - The text containing potential URLs
 * @returns HTML string with clickable links
 */
export function linkifyText(text: string): string {
	if (!text) return '';
	
	return text.replace(URL_REGEX, (url) => {
		const cleanUrl = url.replace(/[.,;:!?]+$/, '');
		const trailingPunct = url.length > cleanUrl.length ? url.slice(cleanUrl.length) : '';

		const displayUrl = cleanUrl.length > 50 ? cleanUrl.substring(0, 47) + '...' : cleanUrl;
		
		return `<a href="${cleanUrl}" target="_blank" rel="noopener noreferrer" class="link-url" title="${cleanUrl}">${displayUrl}</a>${trailingPunct}`;
	});
}

/**
 * Extract all URLs from text
 * @param text - The text to extract URLs from
 * @returns Array of URLs found in the text
 */
export function extractUrls(text: string): string[] {
	if (!text) return [];
	
	const matches = text.match(URL_REGEX);
	return matches ? matches.map(url => url.replace(/[.,;:!?]$/, '')) : [];
}

/**
 * Check if text contains any URLs
 * @param text - The text to check
 * @returns Boolean indicating if URLs are present
 */
export function hasUrls(text: string): boolean {
	return URL_REGEX.test(text || '');
}
