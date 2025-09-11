"""
Search Router
Provides search functionality using OpenSearch
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Dict, Any
from app.schemas.user import CurrentUser
import logging

from app.core.opensearch import opensearch_service
from app.core.security import get_current_user

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/", response_model=Dict[str, Any])
async def search_notes(
    q: str = Query(..., description="Search query", min_length=1),
    limit: int = Query(default=10, description="Maximum number of results", ge=1, le=100),
    current_user: CurrentUser = Depends(get_current_user)
):
    """
    Search notes using OpenSearch
    
    - **q**: Search query (searches title and content)
    - **limit**: Maximum number of results (1-100)
    - Automatically filters by user if authenticated
    - Only returns non-deleted notes
    """
    try:
        # Get user ID for filtering (if authenticated)
        owner_id = None
        if current_user:
            owner_id = current_user.id
        
        # Perform search
        results = await opensearch_service.search_notes(
            query=q,
            owner_id=owner_id,
            limit=limit
        )
        
        # Extract hits and format response
        hits = results.get('hits', {}).get('hits', [])
        total = results.get('hits', {}).get('total', {})
        
        # Handle different total formats (OpenSearch versions)
        if isinstance(total, dict):
            total_count = total.get('value', 0)
        else:
            total_count = total
        
        formatted_results = []
        for hit in hits:
            source = hit['_source']
            result = {
                'id': source.get('id', '').replace('note-', ''),
                'title': source.get('title', ''),
                'content': source.get('content', ''),
                'owner_id': source.get('owner_id', '').replace('user-', ''),
                'created_at': source.get('created_at'),
                'updated_at': source.get('updated_at'),
                'score': hit.get('_score', 0),
                'highlights': hit.get('highlight', {})
            }
            formatted_results.append(result)
        
        return {
            'query': q,
            'total': total_count,
            'limit': limit,
            'results': formatted_results
        }
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Search service temporarily unavailable"
        )
