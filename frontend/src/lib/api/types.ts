/**
 * Shared API Types
 */

// Base API Response
export interface ApiResponse<T = unknown> {
	data?: T;
	error?: string;
	status: number;
}

// Base Error Response
export interface ApiError {
	detail: string;
	message?: string;
	code?: string;
}

// Cookie Interface compatible with SvelteKit
export interface CookieInterface {
	get(name: string): string | undefined;
	set(name: string, value: string, options?: CookieSerializeOptions & { path: string }): void;
	delete(name: string, options?: CookieSerializeOptions & { path: string }): void;
}

export interface CookieSerializeOptions {
	domain?: string;
	encode?: (value: string) => string;
	expires?: Date;
	httpOnly?: boolean;
	maxAge?: number;
	partitioned?: boolean;
	path?: string;
	priority?: 'low' | 'medium' | 'high';
	sameSite?: true | false | 'lax' | 'strict' | 'none';
	secure?: boolean;
}

// Auth Types
export interface LoginData {
	username: string;
	password: string;
}

export interface RegisterData {
	username: string;
	email: string;
	password: string;
	full_name?: string;
}

export interface AuthTokens {
	access_token: string;
	refresh_token: string;
	token_type: string;
	expires_in?: number;
	session_id: string;
}

export interface LoginResponse {
	user: User;
	tokens: AuthTokens;
	message: string;
}

export interface RefreshRequest {
	refresh_token: string;
}

export interface User {
	id: number;
	username: string;
	email: string;
	full_name: string | null;
	is_active: boolean;
	created_at: string;
	updated_at: string;
}

// Note Types
export interface NoteData {
	title: string;
	content: string;
	tag_names?: string[];
}

export interface Note {
	id: number;
	title: string;
	content: string;
	owner_id: number;
	created_at: string;
	updated_at: string;
	is_shared?: boolean;
	can_edit?: boolean;
	owner_username?: string;
	share_count?: number;
	tags?: Tag[];
}

// Tag Types
export interface Tag {
	id: number;
	name: string;
	color: string;
	user_id: number;
	created_at: string;
	updated_at: string;
}

export interface TagCreate {
	name: string;
	color: string;
}

export interface TagUpdate {
	name?: string;
	color?: string;
}

export interface NoteListResponse {
	my_notes: Note[];
	shared_notes: Note[];
}

// Share Types
export interface ShareData {
	shared_with_username: string;
}

export interface Share {
	id: number;
	note_id: number;
	shared_with_user_id: number;
	shared_with_username: string;
	shared_at: string;
	note?: Note;
	shared_with_user?: User;
}

// Form Response Types (SvelteKit)
export interface FormResponse {
	success?: boolean;
	error?: string;
	message?: string;
	[key: string]: unknown;
}

// Pagination (for future use)
export interface PaginationMeta {
	page: number;
	limit: number;
	total: number;
	total_pages: number;
}

export interface PaginatedResponse<T> {
	data: T[];
	meta: PaginationMeta;
}

// API Error codes (for better error handling)
export enum ApiErrorCode {
	UNAUTHORIZED = 'UNAUTHORIZED',
	FORBIDDEN = 'FORBIDDEN',
	NOT_FOUND = 'NOT_FOUND',
	VALIDATION_ERROR = 'VALIDATION_ERROR',
	INTERNAL_ERROR = 'INTERNAL_ERROR',
	TOKEN_EXPIRED = 'TOKEN_EXPIRED',
	USER_NOT_FOUND = 'USER_NOT_FOUND',
	NOTE_NOT_FOUND = 'NOTE_NOT_FOUND',
	SHARE_NOT_FOUND = 'SHARE_NOT_FOUND'
}

// HTTP Status codes
export enum HttpStatus {
	OK = 200,
	CREATED = 201,
	NO_CONTENT = 204,
	BAD_REQUEST = 400,
	UNAUTHORIZED = 401,
	FORBIDDEN = 403,
	NOT_FOUND = 404,
	CONFLICT = 409,
	UNPROCESSABLE_ENTITY = 422,
	INTERNAL_SERVER_ERROR = 500
}

// Search Types
export interface SearchResult {
	id: string;
	title: string;
	content: string;
	owner_id: string;
	created_at: string;
	updated_at: string;
	score: number;
	highlights: {
		title?: string[];
		content?: string[];
	};
}

export interface SearchResponse {
	query: string;
	total: number;
	limit: number;
	results: SearchResult[];
}
