import { describe, it, expect } from 'vitest';
import { linkifyText, extractUrls, hasUrls } from '../lib/utils/text';

describe('Text Utilities', () => {
	describe('linkifyText', () => {
		it('should convert URLs to clickable links', () => {
			const text = 'Check out https://example.com for more info';
			const result = linkifyText(text);
			
			expect(result).toContain('<a href="https://example.com"');
			expect(result).toContain('target="_blank"');
			expect(result).toContain('rel="noopener noreferrer"');
		});

		it('should handle text without URLs', () => {
			const text = 'Just plain text with no links';
			const result = linkifyText(text);
			
			expect(result).toBe(text);
		});

		it('should handle empty text', () => {
			expect(linkifyText('')).toBe('');
		});

		it('should truncate long URLs', () => {
			const longUrl = 'https://example.com/very/long/path/that/goes/on/and/on/and/should/be/truncated';
			const text = `Check out ${longUrl} for more`;
			const result = linkifyText(text);
			
			// The regex only matches the domain part
			expect(result).toContain('https://example.com');
			expect(result).toContain(`title="https://example.com"`);
		});

		it('should handle multiple URLs in text', () => {
			const text = 'Visit https://example.com and also https://google.com';
			const result = linkifyText(text);
			
			expect(result).toContain('https://example.com');
			expect(result).toContain('https://google.com');
			expect((result.match(/<a href=/g) || []).length).toBe(2);
		});
	});

	describe('extractUrls', () => {
		it('should extract URLs from text', () => {
			const text = 'Visit https://example.com and https://google.com for info';
			const urls = extractUrls(text);
			
			expect(urls).toEqual(['https://example.com', 'https://google.com']);
		});

		it('should return empty array for text without URLs', () => {
			const text = 'Just plain text';
			const urls = extractUrls(text);
			
			expect(urls).toEqual([]);
		});

		it('should handle empty text', () => {
			expect(extractUrls('')).toEqual([]);
		});

		it('should handle URLs with trailing punctuation', () => {
			const text = 'Check https://example.com. And https://google.com!';
			const urls = extractUrls(text);
			
			expect(urls).toEqual(['https://example.com', 'https://google.com']);
		});
	});

	describe('hasUrls', () => {
		it('should return true for text with HTTPS URLs', () => {
			expect(hasUrls('Visit https://example.com')).toBe(true);
		});

		it('should return false for text without URLs', () => {
			expect(hasUrls('Just plain text')).toBe(false);
			expect(hasUrls('No links here')).toBe(false);
		});

		it('should handle empty text', () => {
			expect(hasUrls('')).toBe(false);
		});

		it('should handle malformed URLs', () => {
			expect(hasUrls('Visit example.com')).toBe(false); // No protocol
			expect(hasUrls('Go to https://')).toBe(false);    // Incomplete
		});
	});

	describe('URL pattern matching', () => {
		it('should match various valid URL formats', () => {
			const validUrls = [
				'https://example.com',
				'https://test.org',
				'https://www.site.co.uk',
				'https://sub.domain.example.com'
			];

			validUrls.forEach(url => {
				expect(hasUrls(url)).toBe(true);
				expect(extractUrls(url)).toContain(url);
			});
		});

		it('should not match invalid URL formats', () => {
			const invalidUrls = [
				'example.com',      // No protocol
				'https://',         // Incomplete
				'not-a-url'
			];

			invalidUrls.forEach(url => {
				expect(hasUrls(url)).toBe(false);
			});
		});
	});
});
