"""
OpenSearch Service
Handles note indexing and search operations
"""

import logging
from typing import Dict, Any, Optional, List
import asyncio
import asyncpg
from opensearchpy import OpenSearch
from opensearchpy.exceptions import OpenSearchException, TransportError
from concurrent.futures import ThreadPoolExecutor

from app.core.config import settings

logger = logging.getLogger(__name__)

class OpenSearchService:
    """Service for managing notes in OpenSearch"""
    
    def __init__(self):
        self.client = None
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.index_name = "notes"
        self.host = getattr(settings, 'OPENSEARCH_HOST', 'localhost')
        self.port = getattr(settings, 'OPENSEARCH_PORT', 9200)
        
    async def connect(self) -> bool:
        """Connect to OpenSearch"""
        try:
            self.client = OpenSearch(
                hosts=[{
                    'host': self.host,
                    'port': self.port
                }],
                http_compress=True,
                use_ssl=False,
                verify_certs=False
            )
            
            # Test connection
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(self.executor, self.client.ping)
            logger.info(f"✅ Connected to OpenSearch at {self.host}:{self.port}")
            
            # Create index if it doesn't exist
            await self._create_index_if_not_exists()
            
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to OpenSearch: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from OpenSearch"""
        if self.client:
            # OpenSearch client doesn't need explicit close
            self.client = None
            logger.info("🔌 Disconnected from OpenSearch")
        
        if self.executor:
            self.executor.shutdown(wait=True)
    
    async def _create_index_if_not_exists(self):
        """Create notes index with proper mapping"""
        try:
            loop = asyncio.get_event_loop()
            exists = await loop.run_in_executor(
                self.executor, 
                lambda: self.client.indices.exists(index=self.index_name)
            )
            
            if not exists:
                mapping = {
                    "mappings": {
                        "properties": {
                            "id": {"type": "keyword"},
                            "title": {
                                "type": "text",
                                "analyzer": "standard",
                                "fields": {
                                    "keyword": {"type": "keyword", "ignore_above": 256}
                                }
                            },
                            "content": {
                                "type": "text", 
                                "analyzer": "standard"
                            },
                            "owner_id": {"type": "keyword"},
                            "tags": {"type": "keyword"},
                            "shared_with": {"type": "keyword"},
                            "is_deleted": {"type": "boolean"},
                            "created_at": {"type": "date"},
                            "updated_at": {"type": "date"}
                        }
                    }
                }
                
                await loop.run_in_executor(
                    self.executor,
                    lambda: self.client.indices.create(index=self.index_name, body=mapping)
                )
                logger.info(f"📝 Created OpenSearch index: {self.index_name}")
        except OpenSearchException as e:
            logger.error(f"❌ Error creating index: {e}")
    
    async def _get_note_shares(self, note_id: int) -> List[str]:
        """Get list of user IDs that have access to this note"""
        try:
            # Connect to database to fetch shares
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            connection = await asyncpg.connect(database_url)
            
            # Query to get all active shares for this note
            query = """
            SELECT shared_with_user_id 
            FROM note_shares 
            WHERE note_id = $1 AND is_active = true
            """
            
            rows = await connection.fetch(query, note_id)
            await connection.close()
            
            # Return list of user IDs as strings
            return [f"user-{row['shared_with_user_id']}" for row in rows]
            
        except Exception as e:
            logger.error(f"❌ Error fetching note shares: {e}")
            return []
    
    async def _format_note_document(self, note_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format note data for OpenSearch indexing"""
        
        # Helper function to handle datetime conversion
        def format_datetime(dt_value):
            if dt_value is None:
                return None
            if hasattr(dt_value, 'isoformat'):
                return dt_value.isoformat()
            return str(dt_value)  # Assume it's already a string
        
        # Get the shared_with users
        note_id = note_data.get('id')
        shared_with = []
        if note_id:
            shared_with = await self._get_note_shares(note_id)
        
        return {
            "id": f"note-{note_data.get('id')}",
            "title": note_data.get('title', ''),
            "content": note_data.get('content', ''),
            "owner_id": f"user-{note_data.get('owner_id')}",
            "tags": note_data.get('tags', []) if note_data.get('tags') else [],
            "shared_with": shared_with,
            "is_deleted": note_data.get('is_deleted', False),
            "created_at": format_datetime(note_data.get('created_at')),
            "updated_at": format_datetime(note_data.get('updated_at'))
        }
    
    async def index_note(self, note_data: Dict[str, Any]) -> bool:
        """Index a note in OpenSearch (idempotent)"""
        if not self.client:
            logger.warning("⚠️ OpenSearch client not connected")
            return False
        
        try:
            document = await self._format_note_document(note_data)
            note_id = document["id"]
            
            # Use index with id for idempotency
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                lambda: self.client.index(
                    index=self.index_name,
                    id=note_id,
                    body=document,
                    refresh=True  # Make immediately searchable
                )
            )
            
            action = result.get('result', 'unknown')
            logger.info(f"📝 OpenSearch {action}: {note_id}")
            logger.info(f"   Title: '{document['title'][:50]}...'")
            
            return True
        except OpenSearchException as e:
            logger.error(f"❌ Error indexing note: {e}")
            return False
    
    async def delete_note(self, note_id: int) -> bool:
        """Delete a note from OpenSearch"""
        if not self.client:
            logger.warning("⚠️ OpenSearch client not connected")
            return False
        
        try:
            document_id = f"note-{note_id}"
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                lambda: self.client.delete(
                    index=self.index_name,
                    id=document_id,
                    refresh=True
                )
            )
            
            logger.info(f"🗑️ OpenSearch deleted: {document_id}")
            return True
            
        except TransportError as e:
            if e.status_code == 404:
                logger.info(f"📝 Note {document_id} not found in OpenSearch (already deleted)")
                return True
        except OpenSearchException as e:
                logger.error(f"❌ Error deleting note: {e}")
                return False
    
    async def search_notes(self, query: str, owner_id: Optional[int] = None, limit: int = 10) -> Dict[str, Any]:
        """Search notes in OpenSearch (excludes deleted notes)"""
        if not self.client:
            logger.warning("⚠️ OpenSearch client not connected")
            return {"hits": []}
        
        try:
            search_body = {
                "query": {
                    "bool": {
                        "must": [
                            {
                                "multi_match": {
                                    "query": query,
                                    "fields": ["title^2", "content"],
                                    "type": "best_fields"
                                }
                            }
                        ],
                        "filter": [
                            # Always filter out deleted notes
                            {"term": {"is_deleted": False}}
                        ]
                    }
                },
                "size": limit,
                "highlight": {
                    "fields": {
                        "title": {},
                        "content": {"fragment_size": 200}
                    }
                }
            }
            
            # Filter by owner if specified (include owned OR shared notes)
            if owner_id:
                user_filter = {
                    "bool": {
                        "should": [
                            {"term": {"owner_id": f"user-{owner_id}"}},  # Notes owned by user
                            {"term": {"shared_with": f"user-{owner_id}"}}  # Notes shared with user
                        ],
                        "minimum_should_match": 1
                    }
                }
                search_body["query"]["bool"]["filter"].append(user_filter)
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                lambda: self.client.search(
                    index=self.index_name,
                    body=search_body
                )
            )
            
            return result
        except OpenSearchException as e:
            logger.error(f"❌ Error searching notes: {e}")
            return {"hits": []}

# Global instance
opensearch_service = OpenSearchService()
