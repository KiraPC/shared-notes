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
        """Connect to PostgreSQL database"""
        try:
            # Parse DATABASE_URL to get connection parameters
            # Format: postgresql+psycopg://user:password@host:port/database
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            
            # Connect to database using the URL
            self.connection = await asyncpg.connect(database_url)
            logger.info("✅ Connected to PostgreSQL for event listening")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to database: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from database"""
        if self.connection:
            await self.connection.close()
            self.connection = None
            logger.info("🔌 Disconnected from PostgreSQL")
    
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
            
            # TODO: Add custom logic here
    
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
            
            # TODO: Add custom logic here
    
    async def handle_delete_event(self, data: Dict[str, Any]):
        """Handle DELETE events"""
        if data:
            note_id = data.get('id')
            title = data.get('title', 'N/A')
            owner = data.get('owner_username', 'N/A')
            
            logger.info(f"🗑️  DELETE EVENT: Note #{note_id} deleted")
            logger.info(f"   Title: '{title}'")
            logger.info(f"   Owner: {owner}")
            
            # TODO: Add custom logic here
    
    async def start_listening(self):
        """Start listening for database events"""
        if not self.connection:
            if not await self.connect():
                return False
        
        try:
            # Listen to the notes_changes channel
            await self.connection.add_listener('notes_changes', self.handle_notification)
            self.running = True
            
            logger.info("🎧 Started listening for notes events...")
            logger.info("   Channel: notes_changes")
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

# Standalone runner
async def main():
    """Run the event listener as a standalone service"""
    listener = NotesEventListener()
    await listener.start_listening()

if __name__ == "__main__":
    asyncio.run(main())
