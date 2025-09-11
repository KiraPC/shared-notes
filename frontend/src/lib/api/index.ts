/**
 * API Client Exports
 */

// Export all types
export type * from './types';

// Export API classes
export { AuthAPI } from './auth';
export { NotesAPI, SharesAPI } from './notes';

// Export utility functions
export { handleApiResponse } from './auth';
export { authenticatedFetch } from './notes';
