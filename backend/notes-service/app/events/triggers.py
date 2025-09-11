"""
Database trigger management service
"""

import asyncpg
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class TriggerService:
    """Service to manage database triggers"""
    
    @staticmethod
    async def create_notes_trigger():
        """Create the notes change trigger and notification function"""
        
        # SQL to create the trigger function
        trigger_function_sql = """
        CREATE OR REPLACE FUNCTION notify_notes_change()
        RETURNS trigger AS $$
        DECLARE
            payload JSON;
        BEGIN
            -- Build the payload with operation type and data
            IF TG_OP = 'DELETE' THEN
                payload = json_build_object(
                    'operation', TG_OP,
                    'table', TG_TABLE_NAME,
                    'timestamp', EXTRACT(EPOCH FROM NOW()),
                    'old_data', row_to_json(OLD)
                );
                PERFORM pg_notify('notes_changes', payload::text);
                RETURN OLD;
            ELSIF TG_OP = 'UPDATE' THEN
                payload = json_build_object(
                    'operation', TG_OP,
                    'table', TG_TABLE_NAME,
                    'timestamp', EXTRACT(EPOCH FROM NOW()),
                    'old_data', row_to_json(OLD),
                    'new_data', row_to_json(NEW)
                );
                PERFORM pg_notify('notes_changes', payload::text);
                RETURN NEW;
            ELSIF TG_OP = 'INSERT' THEN
                payload = json_build_object(
                    'operation', TG_OP,
                    'table', TG_TABLE_NAME,
                    'timestamp', EXTRACT(EPOCH FROM NOW()),
                    'new_data', row_to_json(NEW)
                );
                PERFORM pg_notify('notes_changes', payload::text);
                RETURN NEW;
            END IF;
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
        """
        
        # SQL to create the trigger
        trigger_sql = """
        DROP TRIGGER IF EXISTS notes_change_trigger ON notes;
        CREATE TRIGGER notes_change_trigger
            AFTER INSERT OR UPDATE OR DELETE ON notes
            FOR EACH ROW EXECUTE FUNCTION notify_notes_change();
        """
        
        try:
            # Parse DATABASE_URL to get connection parameters
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            
            # Connect to database using the URL
            conn = await asyncpg.connect(database_url)
            
            # Create trigger function
            await conn.execute(trigger_function_sql)
            logger.info("✅ Created notes trigger function")
            
            # Create trigger
            await conn.execute(trigger_sql)
            logger.info("✅ Created notes trigger")
            
            await conn.close()
            
        except Exception as e:
            logger.error(f"❌ Failed to create trigger: {e}")
            raise
    
    @staticmethod
    async def drop_notes_trigger():
        """Drop the notes trigger (cleanup)"""
        
        drop_sql = """
        DROP TRIGGER IF EXISTS notes_change_trigger ON notes;
        DROP FUNCTION IF EXISTS notify_notes_change();
        """
        
        try:
            # Parse DATABASE_URL to get connection parameters
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            
            conn = await asyncpg.connect(database_url)
            
            await conn.execute(drop_sql)
            logger.info("✅ Dropped notes trigger and function")
            await conn.close()
            
        except Exception as e:
            logger.error(f"❌ Failed to drop trigger: {e}")
            raise

    @staticmethod
    async def create_note_shares_trigger():
        """Create the note_shares change trigger and notification function"""
        
        # SQL to create the trigger function for shares
        trigger_function_sql = """
        CREATE OR REPLACE FUNCTION notify_note_shares_change()
        RETURNS trigger AS $$
        DECLARE
            payload JSON;
        BEGIN
            -- Build the payload with operation type and data
            IF TG_OP = 'DELETE' THEN
                payload = json_build_object(
                    'operation', TG_OP,
                    'table', TG_TABLE_NAME,
                    'timestamp', EXTRACT(EPOCH FROM NOW()),
                    'old_data', row_to_json(OLD)
                );
                PERFORM pg_notify('note_shares_changes', payload::text);
                RETURN OLD;
            ELSIF TG_OP = 'UPDATE' THEN
                payload = json_build_object(
                    'operation', TG_OP,
                    'table', TG_TABLE_NAME,
                    'timestamp', EXTRACT(EPOCH FROM NOW()),
                    'old_data', row_to_json(OLD),
                    'new_data', row_to_json(NEW)
                );
                PERFORM pg_notify('note_shares_changes', payload::text);
                RETURN NEW;
            ELSIF TG_OP = 'INSERT' THEN
                payload = json_build_object(
                    'operation', TG_OP,
                    'table', TG_TABLE_NAME,
                    'timestamp', EXTRACT(EPOCH FROM NOW()),
                    'new_data', row_to_json(NEW)
                );
                PERFORM pg_notify('note_shares_changes', payload::text);
                RETURN NEW;
            END IF;
            RETURN NULL;
        END;
        $$ LANGUAGE plpgsql;
        """
        
        # SQL to create the trigger
        trigger_sql = """
        DROP TRIGGER IF EXISTS note_shares_change_trigger ON note_shares;
        CREATE TRIGGER note_shares_change_trigger
            AFTER INSERT OR UPDATE OR DELETE ON note_shares
            FOR EACH ROW EXECUTE FUNCTION notify_note_shares_change();
        """
        
        try:
            # Parse DATABASE_URL to get connection parameters
            database_url = settings.DATABASE_URL.replace('postgresql+psycopg://', 'postgresql://')
            
            # Connect to database
            connection = await asyncpg.connect(database_url)
            
            # Execute the trigger function creation
            await connection.execute(trigger_function_sql)
            logger.info("✅ Note shares trigger function created")
            
            # Execute the trigger creation
            await connection.execute(trigger_sql)
            logger.info("✅ Note shares trigger created")
            
            # Close connection
            await connection.close()
            
        except Exception as e:
            logger.error(f"❌ Error creating note shares trigger: {e}")
            raise

    @staticmethod
    async def create_all_triggers():
        """Create all database triggers"""
        try:
            await TriggerService.create_notes_trigger()
            await TriggerService.create_note_shares_trigger()
            logger.info("✅ All triggers created successfully")
        except Exception as e:
            logger.error(f"❌ Error creating triggers: {e}")
            raise
