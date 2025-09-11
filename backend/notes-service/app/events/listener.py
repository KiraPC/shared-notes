"""
Database Event Listener Service
Listens to PostgreSQL NOTIFY events from notes triggers
"""

import asyncio
import asyncpg
import json
import logging
from datetime import datetime
from typing import Dict, Any
from app.core.config import settings
from app.core.opensearch import opensearch_service

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class NotesEventListener:
    """Listens to database events from notes triggers"""
    
    def __init__(self):
        self.connection = None
        self.running = False
        
    async def connect(self):
        """Connect to PostgreSQL database and OpenSearch"""
        try:
            # Connect to PostgreSQL
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            self.connection = await asyncpg.connect(database_url)
            logger.info("✅ Connected to PostgreSQL for event listening")
            
            # Connect to OpenSearch
            await opensearch_service.connect()
            
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to database: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from database and OpenSearch"""
        if self.connection:
            await self.connection.close()
            self.connection = None
            logger.info("🔌 Disconnected from PostgreSQL")
        
        await opensearch_service.disconnect()
    
    async def handle_notification(self, connection, pid, channel, payload):
        """Handle incoming notifications from database triggers"""
        try:
            # Parse the JSON payload
            event_data = json.loads(payload)
            
            # Extract event information
            operation = event_data.get('operation')
            table = event_data.get('table')
            timestamp = event_data.get('timestamp')
            old_data = event_data.get('old_data')
            new_data = event_data.get('new_data')
            
            # Convert timestamp to readable format
            event_time = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
            
            # Log the event
            logger.info(f"🔔 DATABASE EVENT RECEIVED")
            logger.info(f"   Operation: {operation}")
            logger.info(f"   Table: {table}")
            logger.info(f"   Time: {event_time}")
            
            if operation == 'INSERT':
                await self.handle_insert_event(new_data)
            elif operation == 'UPDATE':
                await self.handle_update_event(old_data, new_data)
            elif operation == 'DELETE':
                await self.handle_delete_event(old_data)
                
        except Exception as e:
            logger.error(f"❌ Error handling notification: {e}")
            logger.error(f"   Raw payload: {payload}")
    
    async def handle_insert_event(self, data: Dict[str, Any]):
        """Handle INSERT events"""
        if data:
            note_id = data.get('id')
            title = data.get('title', 'N/A')
            owner = data.get('owner_username', 'N/A')
            
            logger.info(f"➕ INSERT EVENT: Note #{note_id} created")
            logger.info(f"   Title: '{title}'")
            logger.info(f"   Owner: {owner}")
            
            # Index in OpenSearch
            success = await opensearch_service.index_note(data)
            if success:
                logger.info(f"🔍 Note #{note_id} indexed in OpenSearch")
            else:
                logger.warning(f"⚠️ Failed to index note #{note_id} in OpenSearch")
    
    async def handle_update_event(self, old_data: Dict[str, Any], new_data: Dict[str, Any]):
        """Handle UPDATE events"""
        if old_data and new_data:
            note_id = new_data.get('id')
            old_title = old_data.get('title', 'N/A')
            new_title = new_data.get('title', 'N/A')
            owner = new_data.get('owner_username', 'N/A')
            
            logger.info(f"✏️  UPDATE EVENT: Note #{note_id} modified")
            logger.info(f"   Owner: {owner}")
            
            if old_title != new_title:
                logger.info(f"   Title: '{old_title}' → '{new_title}'")
            
            # Check for content changes
            old_content_len = len(old_data.get('content', ''))
            new_content_len = len(new_data.get('content', ''))
            if old_content_len != new_content_len:
                logger.info(f"   Content: {old_content_len} → {new_content_len} chars")
            
            # Update in OpenSearch (idempotent)
            success = await opensearch_service.index_note(new_data)
            if success:
                logger.info(f"🔍 Note #{note_id} updated in OpenSearch")
            else:
                logger.warning(f"⚠️ Failed to update note #{note_id} in OpenSearch")
    
    async def handle_delete_event(self, data: Dict[str, Any]):
        """Handle DELETE events"""
        if data:
            note_id = data.get('id')
            title = data.get('title', 'N/A')
            owner = data.get('owner_username', 'N/A')
            
            logger.info(f"🗑️  DELETE EVENT: Note #{note_id} deleted")
            logger.info(f"   Title: '{title}'")
            logger.info(f"   Owner: {owner}")
            
            # Delete from OpenSearch
            success = await opensearch_service.delete_note(note_id)
            if success:
                logger.info(f"🔍 Note #{note_id} removed from OpenSearch")
            else:
                logger.warning(f"⚠️ Failed to remove note #{note_id} from OpenSearch")
    
    async def start_listening(self):
        """Start listening for database events"""
        if not self.connection:
            if not await self.connect():
                return False
        
        try:
            # Listen to both notes and shares channels
            await self.connection.add_listener('notes_changes', self.handle_notification)
            await self.connection.add_listener('note_shares_changes', self.handle_shares_notification)
            self.running = True
            
            logger.info("🎧 Started listening for database events...")
            logger.info("   Channels: notes_changes, note_shares_changes")
            logger.info("   Press Ctrl+C to stop")
            
            # Keep the listener running
            while self.running:
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            logger.info("🛑 Stopping event listener...")
            self.running = False
        except Exception as e:
            logger.error(f"❌ Error in event listener: {e}")
            self.running = False
        finally:
            await self.disconnect()
    
    def stop(self):
        """Stop the event listener"""
        self.running = False

    async def handle_shares_notification(self, connection, pid, channel, payload):
        """Handle incoming notifications from note_shares triggers"""
        try:
            # Parse the JSON payload
            event_data = json.loads(payload)
            
            # Extract event information
            operation = event_data.get('operation')
            table = event_data.get('table')
            timestamp = event_data.get('timestamp')
            old_data = event_data.get('old_data')
            new_data = event_data.get('new_data')
            
            # Convert timestamp to readable format
            event_time = datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
            
            # Log the event
            logger.info(f"🔔 SHARE EVENT RECEIVED")
            logger.info(f"   Operation: {operation}")
            logger.info(f"   Table: {table}")
            logger.info(f"   Time: {event_time}")
            
            if operation == 'INSERT':
                await self.handle_share_insert_event(new_data)
            elif operation == 'UPDATE':
                await self.handle_share_update_event(old_data, new_data)
            elif operation == 'DELETE':
                await self.handle_share_delete_event(old_data)
                
        except Exception as e:
            logger.error(f"❌ Error handling share notification: {e}")
            logger.error(f"   Raw payload: {payload}")

    async def handle_share_insert_event(self, data: Dict[str, Any]):
        """Handle share INSERT events - reindex the note with updated shared_with"""
        if data:
            note_id = data.get('note_id')
            shared_with_username = data.get('shared_with_username', 'N/A')
            shared_by_username = data.get('shared_by_username', 'N/A')
            
            logger.info(f"🤝 SHARE INSERT: Note #{note_id} shared")
            logger.info(f"   Shared with: {shared_with_username}")
            logger.info(f"   Shared by: {shared_by_username}")
            
            # Re-index the note to update shared_with field
            await self._reindex_note_after_share_change(note_id)

    async def handle_share_update_event(self, old_data: Dict[str, Any], new_data: Dict[str, Any]):
        """Handle share UPDATE events - reindex the note"""
        if new_data:
            note_id = new_data.get('note_id')
            shared_with_username = new_data.get('shared_with_username', 'N/A')
            is_active = new_data.get('is_active', True)
            
            logger.info(f"🤝 SHARE UPDATE: Note #{note_id} share modified")
            logger.info(f"   Shared with: {shared_with_username}")
            logger.info(f"   Active: {is_active}")
            
            # Re-index the note to update shared_with field
            await self._reindex_note_after_share_change(note_id)

    async def handle_share_delete_event(self, data: Dict[str, Any]):
        """Handle share DELETE events - reindex the note"""
        if data:
            note_id = data.get('note_id')
            shared_with_username = data.get('shared_with_username', 'N/A')
            
            logger.info(f"🤝 SHARE DELETE: Note #{note_id} share removed")
            logger.info(f"   Was shared with: {shared_with_username}")
            
            # Re-index the note to update shared_with field
            await self._reindex_note_after_share_change(note_id)

    async def _reindex_note_after_share_change(self, note_id: int):
        """Re-index a note after share changes to update shared_with field"""
        try:
            # Fetch the current note data from database
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            connection = await asyncpg.connect(database_url)
            
            query = """
            SELECT id, title, content, owner_id, owner_username, 
                   created_at, updated_at, is_deleted
            FROM notes 
            WHERE id = $1
            """
            
            row = await connection.fetchrow(query, note_id)
            await connection.close()
            
            if row:
                # Convert row to dict
                note_data = dict(row)
                
                # Index in OpenSearch with updated shared_with
                success = await opensearch_service.index_note(note_data)
                if success:
                    logger.info(f"🔍 Note #{note_id} re-indexed with updated shares")
                else:
                    logger.warning(f"⚠️ Failed to re-index note #{note_id}")
            else:
                logger.warning(f"⚠️ Note #{note_id} not found for re-indexing")
                
        except Exception as e:
            logger.error(f"❌ Error re-indexing note after share change: {e}")

# Standalone runner
async def main():
    """Run the event listener as a standalone service"""
    listener = NotesEventListener()
    await listener.start_listening()

if __name__ == "__main__":
    asyncio.run(main())
